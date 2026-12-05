[app]

title = Kawan Batani
package.name = kawanbatani
package.domain = org.kawanbatani
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite,txt,json
version = 0.1

# Menggunakan kombinasi Python 3.11.5, Kivy 2.3.1, dan NumPy v1.26.4 yang sudah di-patch di p4a release-2024.01.21
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.1,numpy==v1.26.4,pillow,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

android.api = 33
android.minapi = 24
android.ndk_api = 24
android.ndk = 25b

android.archs = arm64-v8a
android.gradle_dependencies = org.tensorflow:tensorflow-lite:2.14.0
android.add_aapt_options = --no-compress .tflite
android.accept_sdk_license = True
android.enable_androidx = True

# Kunci branch python-for-android ke rilis stabil yang memiliki patch NumPy + NDK r25b
p4a.branch = release-2024.01.21

android.release_artifact = apk
android.debug_artifact = apk

log_level = 2
warn_on_root = 0

[buildozer]
build_dir = ./.buildozer
bin_dir = ./bin