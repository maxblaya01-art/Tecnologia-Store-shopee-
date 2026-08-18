[app]

# Nome do aplicativo
title = Gerador de Ofertas

# Nome do pacote
package.name = geradordeofertas
package.domain = com.tecnologiastore

# Pasta onde está o main.py
source.dir = .

# Arquivos que serão incluídos no APK
source.include_exts = py,png,jpg,jpeg,kv,atlas,json

# Versão
version = 1.0

# Dependências Python
requirements = python3,kivy==2.3.0,requests,beautifulsoup4,pyjnius

# Orientação
orientation = portrait

# Tela cheia
fullscreen = 0


# -------------------------
# CONFIGURAÇÕES ANDROID
# -------------------------

# Permissão para acessar a internet
android.permissions = INTERNET

# Versão do Android para compilação
android.api = 35

# Android mínimo suportado
android.minapi = 23

# Arquiteturas
android.archs = arm64-v8a

# Aceitar licença do Android SDK
android.accept_sdk_license = True


# Não informar android.sdk_path.
# O GitHub Actions configura o SDK automaticamente.


# Nome do APK
android.add_src =


# Ícone do aplicativo
# Se você tiver um arquivo icon.png, descomente:
# icon.filename = %(source.dir)s/icon.png


# Preservar nome do aplicativo
android.entrypoint = org.kivy.android.PythonActivity


# -------------------------
# OPÇÕES DO BUILD
# -------------------------

# Não usar SDL2 antigo
p4a.branch = master

# Evita problemas com versões antigas
android.enable_androidx = True

# Não compilar em modo debug
android.release_artifact = apk

# Saída
log_level = 2


[buildozer]

# Diretório de build
build_dir = .buildozer

# Diretório de distribuição
bin_dir = bin

# Verbose
log_level = 2

# Avisar sobre configurações antigas
warn_on_root = 1
