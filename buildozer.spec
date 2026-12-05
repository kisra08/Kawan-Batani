[app]

# Judul aplikasi yang muncul di HP
title = Kawan Batani

# Nama package unik (huruf kecil semua, tanpa spasi/tanda hubung)
package.name = kawanbatani

# Domain package
package.domain = org.kawanbatani

# Folder tempat file main.py berada
source.dir = .

# Jenis file yang wajib ikut dibungkus ke dalam APK (termasuk model .tflite)
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite,txt,json

# Versi aplikasi
version = 0.1

# Daftar library Python (menggunakan recipe bawaan p4a yang paling stabil untuk Android)
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0,numpy,pillow,pyjnius

# Orientasi layar aplikasi (portrait / landscape / all)
orientation = portrait

# Mode layar penuh (0 = status bar baterai/jam tetap terlihat, 1 = layar penuh penuh)
fullscreen = 0

# Izin akses HP Android (Kamera & Penyimpanan foto galeri)
android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

# Target & batas minimum versi Android
android.api = 33
android.minapi = 24
android.ndk_api = 24

# Arsitektur prosesor target (arm64-v8a adalah standar seluruh HP Android modern)
android.archs = arm64-v8a

# Library TensorFlow Lite Native Android (pengganti tflite-runtime agar ringan & anti gagal build)
android.gradle_dependencies = org.tensorflow:tensorflow-lite:2.14.0

# Wajib agar file model .tflite tidak dikompresi saat dibungkus ke APK sehingga bisa langsung dibaca
android.add_aapt_options = --no-compress .tflite

# Otomatis menyetujui semua lisensi Android SDK di GitHub Actions
android.accept_sdk_license = True

# Mengaktifkan AndroidX untuk kompatibilitas Gradle modern
android.enable_androidx = True

# Format hasil build (apk untuk langsung diinstal di HP)
android.release_artifact = apk
android.debug_artifact = apk

# Menampilkan detail log saat build berjalan
log_level = 2

# Nonaktifkan peringatan saat build dijalankan sebagai root di container/CI
warn_on_root = 0

[buildozer]

# Lokasi folder kerja sementara dan folder output hasil APK
build_dir = ./.buildozer
bin_dir = ./bin