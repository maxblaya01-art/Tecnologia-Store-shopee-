[app]

title = Gerador de Ofertas

package.name = geradordeofertas

package.domain = com.tecnologiastore

source.dir = .

source.include_exts = py,png,jpg,jpeg,kv,atlas,json

version = 1.0

requirements = python3,kivy==2.3.0,requests,beautifulsoup4,pyjnius

orientation = portrait

fullscreen = 0

android.permissions = INTERNET

android.api = 35

android.minapi = 23

android.archs = arm64-v8a

android.accept_sdk_license = True

android.sdk_path = /usr/local/lib/android/sdk

[buildozer]

log_level = 2

warn_on_root = 1
