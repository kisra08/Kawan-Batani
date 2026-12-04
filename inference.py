# inference.py
import os
import tempfile
import time
import cv2
import numpy as np

from recommendation import CLASS_NAMES

try:
    import tensorflow as tf
    Interpreter = tf.lite.Interpreter
except ImportError:
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        Interpreter = None


class PotatoDiseasePredictor:
    def __init__(self, model_path, k_clusters=2):
        self.model_path = model_path
        self.k_clusters = k_clusters
        self.interpreter = None
        self.input_details = None
        self.output_details = None
        self.img_height = 224
        self.img_width = 224
        self.load_error = None

        if Interpreter is None:
            self.load_error = "Library TensorFlow / tflite-runtime belum terpasang."
            return

        if not os.path.exists(model_path):
            self.load_error = f"File model tidak ditemukan di:\n{model_path}"
            return

        try:
            self.interpreter = Interpreter(model_path=model_path)
            self.interpreter.allocate_tensors()
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()

            shape = self.input_details[0]["shape"]
            self.img_height = int(shape[1])
            self.img_width = int(shape[2])
        except Exception as e:
            self.load_error = f"Gagal memuat model TFLite:\n{str(e)}"

    def preprocess_mode2_kmeans(self, image_path):
        """
        Preprocessing sesuai Mode 2 yang terbukti akurat di Google Colab:
        1. Baca gambar -> konversi ke RGB
        2. Resize sesuai input model TFLite
        3. Pertahankan skala [0..255] (tanpa dibagi 255.0)
        4. Segmentasi K-Means dengan k = 2
        """
        img_bgr = cv2.imread(image_path)
        if img_bgr is None:
            raise ValueError("Gagal membaca file gambar.")

        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        img_resized = cv2.resize(img_rgb, (self.img_width, self.img_height))

        # K-Means (k = 2) pada ruang warna RGB skala [0..255]
        pixels = img_resized.reshape((-1, 3)).astype(np.float32)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        _, labels, centers = cv2.kmeans(
            pixels,
            self.k_clusters,
            None,
            criteria,
            10,
            cv2.KMEANS_PP_CENTERS
        )

        segmented_255 = centers[labels.flatten()].reshape(img_resized.shape)

        # Simpan visualisasi hasil segmentasi K-Means untuk ditampilkan di UI
        seg_uint8 = np.clip(segmented_255, 0, 255).astype(np.uint8)
        seg_path = os.path.join(
            tempfile.gettempdir(), f"kmeans_mode2_{int(time.time())}.png"
        )
        cv2.imwrite(seg_path, cv2.cvtColor(seg_uint8, cv2.COLOR_RGB2BGR))

        return segmented_255, seg_path

    def predict(self, image_path):
        """Menjalankan inferensi TFLite dan mengembalikan dictionary hasil."""
        if self.load_error:
            raise RuntimeError(self.load_error)

        segmented_255, seg_path = self.preprocess_mode2_kmeans(image_path)

        input_dtype = self.input_details[0]["dtype"]
        input_tensor = np.clip(segmented_255, 0, 255).astype(input_dtype)
        input_data = np.expand_dims(input_tensor, axis=0)

        self.interpreter.set_tensor(self.input_details[0]["index"], input_data)
        self.interpreter.invoke()
        output_data = self.interpreter.get_tensor(self.output_details[0]["index"])[0]

        if output_data.dtype == np.uint8:
            scale, zero_point = self.output_details[0]["quantization"]
            probabilities = scale * (output_data.astype(np.float32) - zero_point)
        else:
            probabilities = output_data.astype(np.float32)

        # Terapkan softmax jika output masih berupa logits mentah
        if not np.isclose(np.sum(probabilities), 1.0, atol=0.05) or np.min(probabilities) < 0.0:
            exp_scores = np.exp(probabilities - np.max(probabilities))
            probabilities = exp_scores / np.sum(exp_scores)

        best_idx = int(np.argmax(probabilities))
        confidence = float(probabilities[best_idx]) * 100.0
        label = (
            CLASS_NAMES[best_idx]
            if best_idx < len(CLASS_NAMES)
            else f"Kelas #{best_idx}"
        )

        print("=== HASIL PREDIKSI (MODE 2: RGB [0..255] + K-MEANS K=2) ===")
        for name, score in zip(CLASS_NAMES, probabilities * 100.0):
            print(f"  {name}: {score:.2f}%")

        return {
            "label": label,
            "confidence": confidence,
            "segmented_path": seg_path,
            "all_scores": list(zip(CLASS_NAMES, probabilities * 100.0))
        }