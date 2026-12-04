# recommendation.py
# ==========================================
# BASIS PENGETAHUAN & REKOMENDASI PENANGANAN
# ==========================================

CLASS_NAMES = [
    "Healthy (Daun Sehat)",
    "Early Blight (Bercak Kering)",
    "Late Blight (Hawar Daun)"
]

DISEASE_INFO = {
    "Healthy (Daun Sehat)": {
        "summary": "Permukaan daun hijau merata, segar, dan tidak ditemukan gejala infeksi jamur.",
        "advice": (
            "• Tanaman dalam kondisi sehat dan optimal.\n"
            "• Pertahankan pemupukan berimbang dan drainase lahan.\n"
            "• Lakukan pemantauan rutin terutama saat cuaca lembap."
        )
    },
    "Early Blight (Bercak Kering)": {
        "summary": "Bercak cokelat tua berbentuk cincin melingkar seperti target panah pada daun tua.",
        "advice": (
            "• Pangkas dan musnahkan daun bawah yang terinfeksi.\n"
            "• Hindari penyiraman dari atas yang membasahi daun.\n"
            "• Semprot fungisida berbahan aktif Mancozeb atau Chlorothalonil."
        )
    },
    "Late Blight (Hawar Daun)": {
        "summary": "Bercak basah berwarna hijau gelap hingga kehitaman yang menyebar sangat cepat saat lembap.",
        "advice": (
            "• Segera cabut atau pangkas bagian tanaman yang terinfeksi berat agar tidak menular.\n"
            "• Kurangi kelembapan di sekitar bedengan.\n"
            "• Gunakan fungisida sistemik sesuai dosis anjuran pertanian."
        )
    }
}


def get_recommendation(disease_label):
    """Mengambil teks rekomendasi penanganan berdasarkan label penyakit."""
    info = DISEASE_INFO.get(disease_label)
    if info:
        return info["advice"]
    return "Lakukan pemeriksaan lanjutan pada tanaman dan konsultasikan dengan penyuluh pertanian."