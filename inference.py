import os
import numpy as np
from PIL import Image, ImageOps

# Impor TFLite Interpreter (mendukung tflite-runtime di Android & tensorflow di PC)
try:
    import tflite_runtime.interpreter as tflite
except ImportError:
    import tensorflow.lite as tflite

# Urutan kelas sesuai label pelatihan model
CLASS_NAMES = [
    "Healthy",
    "Early_Blight",
    "Late_Blight",
    
]

CLASS_LABELS_ID = {
    "Potato___Early_blight": "Hawar Daun Awal (Early Blight)",
    "Potato___Late_blight": "Hawar Daun Akhir (Late Blight)",
    "Potato___healthy": "Daun Kentang Sehat (Healthy)",
}


def segment_leaf_kmeans(rgb_array: np.ndarray, k: int = 2, max_iter: int = 15, tol: float = 1.0) -> np.ndarray:
    """
    Segmentasi daun kentang menggunakan K-Means (k=2) berbasis NumPy murni
    pada ruang warna RGB skala [0..255] tanpa normalisasi [0..1].
    """
    h, w, c = rgb_array.shape
    pixels = rgb_array.reshape((-1, 3)).astype(np.float32)

    # Inisialisasi 2 centroid deterministik dari kuantil gelap & terang agar stabil
    norms = np.mean(pixels, axis=1)
    c0 = pixels[np.argmin(norms)].copy()
    c1 = pixels[np.argmax(norms)].copy()
    centroids = np.vstack([c0, c1])  # Bentuk: (2, 3), rentang [0..255]

    labels = np.zeros(pixels.shape[0], dtype=np.int32)

    for _ in range(max_iter):
        # Hitung jarak kuadrat Euclidean ke masing-masing centroid
        dist_0 = np.sum((pixels - centroids[0]) ** 2, axis=1)
        dist_1 = np.sum((pixels - centroids[1]) ** 2, axis=1)
        new_labels = (dist_1 < dist_0).astype(np.int32)

        new_centroids = np.zeros_like(centroids)
        for cluster_idx in range(k):
            mask = new_labels == cluster_idx
            if np.any(mask):
                new_centroids[cluster_idx] = pixels[mask].mean(axis=0)
            else:
                new_centroids[cluster_idx] = centroids[cluster_idx]

        shift = np.linalg.norm(new_centroids - centroids)
        centroids = new_centroids
        labels = new_labels
        if shift < tol:
            break

    # Identifikasi klaster daun berdasarkan dominasi kanal hijau (G - (R + B)/2)
    greenness = centroids[:, 1] - 0.5 * (centroids[:, 0] + centroids[:, 2])
    leaf_cluster = int(np.argmax(greenness))

    # Buat mask biner dan pertahankan nilai piksel daun asli pada rentang [0..255]
    leaf_mask = (labels == leaf_cluster).reshape((h, w, 1))
    segmented = np.where(leaf_mask, rgb_array, 0).astype(np.float32)
    return segmented


class PotatoLeafClassifier:
    def __init__(self, model_path: str):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"File model tidak ditemukan di: {model_path}")

        self.interpreter = tflite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()

        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

        input_shape = self.input_details[0]["shape"]
        self.img_height = int(input_shape[1])
        self.img_width = int(input_shape[2])
        self.input_dtype = self.input_details[0]["dtype"]

    def preprocess(self, image_path: str) -> tuple[np.ndarray, Image.Image]:
        """
        Membaca gambar dengan Pillow, memperbaiki orientasi EXIF kamera HP,
        mengubah ukuran sesuai input model, lalu menerapkan segmentasi K-Means [0..255].
        """
        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            img_resized = img.resize((self.img_width, self.img_height), Image.Resampling.BILINEAR)
            rgb_array = np.asarray(img_resized, dtype=np.float32)

        segmented_array = segment_leaf_kmeans(rgb_array, k=2)
        segmented_pil = Image.fromarray(np.clip(segmented_array, 0, 255).astype(np.uint8))

        # Susun batch input [1, H, W, 3] tetap pada skala [0..255]
        input_tensor = np.expand_dims(segmented_array, axis=0).astype(self.input_dtype)
        return input_tensor, segmented_pil

    def predict(self, image_path: str) -> dict:
        """
        Menjalankan inferensi TFLite dan mengembalikan kelas, nama Indonesia,
        tingkat kepercayaan (%), probabilitas semua kelas, dan gambar hasil segmentasi.
        """
        input_tensor, segmented_pil = self.preprocess(image_path)

        self.interpreter.set_tensor(self.input_details[0]["index"], input_tensor)
        self.interpreter.invoke()

        raw_output = self.interpreter.get_tensor(self.output_details[0]["index"])[0]

        # Terapkan softmax jika output model berupa logits (belum berjumlah ~1.0)
        if not np.isclose(np.sum(raw_output), 1.0, atol=1e-2) or np.any(raw_output < 0):
            exp_scores = np.exp(raw_output - np.max(raw_output))
            probs = exp_scores / np.sum(exp_scores)
        else:
            probs = raw_output

        pred_idx = int(np.argmax(probs))
        raw_label = CLASS_NAMES[pred_idx]
        confidence = float(probs[pred_idx]) * 100.0

        all_probs = {
            CLASS_LABELS_ID[CLASS_NAMES[i]]: round(float(probs[i]) * 100.0, 2)
            for i in range(len(CLASS_NAMES))
        }

        return {
            "raw_label": raw_label,
            "label": CLASS_LABELS_ID[raw_label],
            "confidence": round(confidence, 2),
            "probabilities": all_probs,
            "segmented_image": segmented_pil,
        }