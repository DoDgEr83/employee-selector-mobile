[app]
title = Employee Selector
package.name = employee_selector
package.domain = org.yourdomain
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = OLD
version = 0.1
orientation = portrait
requirements = python3,kivy,android
android.copy_libs = 1
android.archs = armeabi-v7a, arm64-v8a
p4a.bootstrap = sdl2
icon.filename = icon.png

# Android 13
android.api = 33
# Достъп до /storage/emulated/0/*
android.use_legacy_storage = 1
# EntryPoint (може и без него, но не пречи)
android.entrypoint = org.kivy.android.PythonActivity

# !! само веднъж:
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE

[buildozer]
log_level = 2
warn_on_root = 1
