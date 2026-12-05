[app]

# Judul aplikasi
title = Kawan Batani

# Nama package (huruf kecil, tanpa spasi)
package.name = kawanbatani

# Domain package
package.domain = org.kawanbatani

# Direktori sumber kode utama (lokasi main.py)
source.dir = .

# Ekstensi file yang disertakan ke dalam APK (pastikan .tflite ikut terbawa)
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite,txt,json

# Versi aplikasi
version = 0.1

# Daftar library Python (versi dikunci agar stabil & tflite-runtime diganti pyjnius)
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.0,numpy==1.26.4,pillow==10.3.0,pyjnius

# Orientasi layar (portrait / landscape / all)
orientation = portrait

# Mode layar penuh (0 = tidak fullscreen / status bar terlihat, 1 = fullscreen)
fullscreen = 0

# Izin akses Android (Kamera & Penyimpanan untuk baca galeri/foto daun)
android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

# API Level Android
android.api = 33
android.minapi = 24
android.ndk_api = 24

# Arsitektur CPU target (arm64-v8a untuk HP Android modern)
android.archs = arm64-v8a

# Dependensi Gradle Android untuk TensorFlow Lite Native (pengganti tflite-runtime)
android.gradle_dependencies = org.tensorflow:tensorflow-lite:2.14.0

# Mencegah file .tflite dikompresi di dalam APK agar bisa langsung dibaca oleh Interpreter
android.add_aapt_options = --no-compress .tflite

# Menerima lisensi SDK secara otomatis saat build di GitHub Actions
android.accept_sdk_license = True

# Mengaktifkan AndroidX (dibutuhkan oleh library modern & Gradle)
android.enable_androidx = True

# Format output build (apk untuk instalasi langsung, aab untuk Play Store)
android.release_artifact = apk
android.debug_artifact = apk

# Level log saat build (2 = tampilkan detail lengkap)
log_level = 2

# Peringatan jika dijalankan sebagai root (0 = jangan tampilkan peringatan)
warn_on_root = 0

[buildozer]

# Direktori penyimpanan cache build
build_dir = ./.buildozer
bin_dir = ./bin