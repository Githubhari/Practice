#!/usr/bin/env bash
# Install Kokoro TTS and download its model files (Apache-2.0) for tools/narrate.py.
set -euo pipefail
DIR="${KOKORO_MODELS:-$HOME/.cache/kokoro}"
pip install -q kokoro-onnx soundfile
mkdir -p "$DIR"
for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  [ -s "$DIR/$f" ] || curl -sSL --retry 3 -o "$DIR/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
ls -la "$DIR"
