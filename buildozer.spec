[app]
title = KAWAN BATANI
package.name = potatoleafai
package.domain = org.jayanusa.ai
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,tflite
version = 1.0

requirements = python3,kivy==2.3.0,numpy,opencv,tflite-runtime,pillow
orientation = portrait
fullscreen = 0

android.permissions = CAMERA,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.api = 33
android.minapi = 24
android.ndk = 28c
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 0