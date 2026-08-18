name: Build APK

on:
  workflow_dispatch:
  push:
    branches:
      - main

jobs:
  build:
    runs-on: ubuntu-22.04

    steps:
      - name: Baixar projeto
        uses: actions/checkout@v4

      - name: Configurar Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.10"

      - name: Configurar Java
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - name: Instalar dependências do sistema
        run: |
          sudo apt-get update
          sudo apt-get install -y \
            git \
            zip \
            unzip \
            build-essential \
            libffi-dev \
            libssl-dev \
            python3-dev \
            autoconf \
            automake \
            libtool \
            pkg-config

      - name: Instalar Buildozer
        run: |
          python -m pip install --upgrade pip
          pip install "Cython<3"
          pip install buildozer

      - name: Instalar Android SDK
        run: |
          yes | ${ANDROID_HOME}/cmdline-tools/latest/bin/sdkmanager --licenses || true

          ${ANDROID_HOME}/cmdline-tools/latest/bin/sdkmanager \
            "platform-tools" \
            "platforms;android-35" \
            "build-tools;35.0.0"

      - name: Configurar NDK
        run: |
          ${ANDROID_HOME}/cmdline-tools/latest/bin/sdkmanager \
            "ndk;25.2.9519653"

      - name: Limpar Buildozer
        run: |
          rm -rf .buildozer
          rm -rf bin

      - name: Gerar APK
        run: |
          yes | buildozer android debug

      - name: Mostrar arquivos gerados
        run: |
          ls -lah bin || true

      - name: Disponibilizar APK
        uses: actions/upload-artifact@v4
        with:
          name: Gerador-de-Ofertas-APK
          path: bin/*.apk
          if-no-files-found: error
