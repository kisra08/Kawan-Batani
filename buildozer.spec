[app]

title = Kawan Batani
package.name = kawanbatani
package.domain = org.kawanbatani
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite,txt,json
version = 0.1

# Seluruh versi paket dibiarkan mengikuti bawaan rilis stabil p4a release-2024.01.21
requirements = python3,kivy==2.3.0,numpy,pillow,pyjnius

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

# Kunci ke rilis stabil p4a yang sudah menyertakan patch NumPy 1.26.2 + Kivy 2.3.0 + NDK r25b
p4a.branch = release-2024.01.21

android.release_artifact = apk
android.debug_artifact = apk

log_level = 2
warn_on_root = 0

[buildozer]
build_dir = ./.buildozer
bin_dir = ./bin