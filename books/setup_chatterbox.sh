#!/bin/bash
# One-time: Chatterbox TTS (Resemble AI, MIT) in its own venv in WSL, GPU torch.
set -e
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv venv -p 3.11 ~/chatterbox-venv
uv pip install -p ~/chatterbox-venv/bin/python chatterbox-tts
~/chatterbox-venv/bin/python -c "import torch, chatterbox; print('cuda', torch.cuda.is_available())"
