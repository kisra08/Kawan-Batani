[app]

title = Kawan Batani
package.name = kawanbatani
package.domain = org.kawanbatani
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite,txt,json
version = 0.1

# Kunci Python 3.11.5 & Kivy 2.3.1 (memperbaiki bug -INOTNONE/usr/include pada cgl_gl.c)
requirements = python3==3.11.5,hostpython3==3.11.5,kivy==2.3.1,numpy==1.26.4,pillow==10.3.0,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

android.api = 33
android.minapi = 24
android.ndk_api = 24

# Kunci NDK ke r25b (paling stabil untuk Kivy, menghindari error Clang di r28c)
android.ndk = 25b

android.archs = arm64-v8a
android.gradle_dependencies = org.tensorflow:tensorflow-lite:2.14.0
android.add_aapt_options = --no-compress .tflite
android.accept_sdk_license = True
android.enable_androidx = True

android.release_artifact = apk
android.debug_artifact = apk

log_level = 2
warn_on_root = 0

[buildozer]
build_dir = ./.buildozer
bin_dir = ./bin