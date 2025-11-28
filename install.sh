#!/bin/bash
# FLUX.2-dev ComfyUI API - Installation Script
# Für NVIDIA GPUs mit 24-32GB VRAM

set -e

echo "=============================================="
echo "  FLUX.2-dev ComfyUI API - Installation"
echo "=============================================="
echo ""

# Farben
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() { echo -e "${GREEN}[$(date '+%H:%M:%S')] $*${NC}"; }
warn() { echo -e "${YELLOW}[WARN] $*${NC}"; }
error() { echo -e "${RED}[ERROR] $*${NC}"; exit 1; }

# Prüfe GPU
log "🔍 Prüfe GPU..."
if ! command -v nvidia-smi &> /dev/null; then
    error "nvidia-smi nicht gefunden. NVIDIA Treiber installiert?"
fi

GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
GPU_VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader | head -1)
log "✅ GPU gefunden: $GPU_NAME ($GPU_VRAM)"

# Prüfe Python
log "🐍 Prüfe Python..."
if ! command -v python3 &> /dev/null; then
    error "Python3 nicht gefunden"
fi
PYTHON_VERSION=$(python3 --version)
log "✅ $PYTHON_VERSION"

# Arbeitsverzeichnis
INSTALL_DIR="$(pwd)"
log "📁 Installationsverzeichnis: $INSTALL_DIR"

# ComfyUI klonen
if [ ! -d "ComfyUI" ]; then
    log "📦 Klone ComfyUI..."
    git clone https://github.com/comfyanonymous/ComfyUI.git
else
    log "✅ ComfyUI bereits vorhanden"
fi

# ComfyUI Abhängigkeiten
log "📦 Installiere ComfyUI Abhängigkeiten..."
cd ComfyUI
pip install -r requirements.txt -q
pip install gguf -q
cd ..

# ComfyUI-GGUF Custom Node
if [ ! -d "ComfyUI/custom_nodes/ComfyUI-GGUF" ]; then
    log "📦 Installiere ComfyUI-GGUF Node..."
    cd ComfyUI/custom_nodes
    git clone https://github.com/city96/ComfyUI-GGUF.git
    cd ../..
else
    log "✅ ComfyUI-GGUF bereits vorhanden"
fi

# Erstelle Modell-Verzeichnisse
log "📁 Erstelle Modell-Verzeichnisse..."
mkdir -p ComfyUI/models/diffusion_models
mkdir -p ComfyUI/models/text_encoders
mkdir -p ComfyUI/models/vae
mkdir -p ComfyUI/input
mkdir -p ComfyUI/output

# Lade Modelle
log "📥 Lade FLUX.2-dev Modelle..."
echo ""

# Q2_K (für Img2Img)
if [ ! -f "ComfyUI/models/diffusion_models/flux2-dev-Q2_K.gguf" ]; then
    log "📥 Lade flux2-dev-Q2_K.gguf (12 GB)..."
    cd ComfyUI/models/diffusion_models
    huggingface-cli download city96/FLUX.2-dev-gguf flux2-dev-Q2_K.gguf --local-dir .
    cd ../../..
else
    log "✅ flux2-dev-Q2_K.gguf bereits vorhanden"
fi

# Q4_K_M (bessere Qualität)
if [ ! -f "ComfyUI/models/diffusion_models/flux2-dev-Q4_K_M.gguf" ]; then
    log "📥 Lade flux2-dev-Q4_K_M.gguf (19 GB)..."
    cd ComfyUI/models/diffusion_models
    huggingface-cli download city96/FLUX.2-dev-gguf flux2-dev-Q4_K_M.gguf --local-dir .
    cd ../../..
else
    log "✅ flux2-dev-Q4_K_M.gguf bereits vorhanden"
fi

# Text Encoder
if [ ! -f "ComfyUI/models/text_encoders/mistral_3_small_flux2_fp8.safetensors" ]; then
    log "📥 Lade Mistral Text Encoder FP8 (17 GB)..."
    cd ComfyUI/models/text_encoders
    huggingface-cli download Comfy-Org/flux2-dev --include "split_files/text_encoders/mistral_3_small_flux2_fp8.safetensors" --local-dir .
    mv split_files/text_encoders/mistral_3_small_flux2_fp8.safetensors .
    rm -rf split_files .cache
    cd ../../..
else
    log "✅ Mistral Text Encoder bereits vorhanden"
fi

# VAE
if [ ! -f "ComfyUI/models/vae/flux2-vae.safetensors" ]; then
    log "📥 Lade FLUX.2 VAE (321 MB)..."
    cd ComfyUI/models/vae
    huggingface-cli download Comfy-Org/flux2-dev split_files/vae/flux2-vae.safetensors --local-dir .
    mv split_files/vae/flux2-vae.safetensors .
    rm -rf split_files .cache
    cd ../../..
else
    log "✅ VAE bereits vorhanden"
fi

# Prüfe Installation
echo ""
log "🔍 Prüfe Installation..."
echo ""

echo "Diffusion Models:"
ls -lh ComfyUI/models/diffusion_models/*.gguf 2>/dev/null || echo "  Keine gefunden!"

echo ""
echo "Text Encoders:"
ls -lh ComfyUI/models/text_encoders/*.safetensors 2>/dev/null || echo "  Keine gefunden!"

echo ""
echo "VAE:"
ls -lh ComfyUI/models/vae/*.safetensors 2>/dev/null || echo "  Keine gefunden!"

echo ""
echo "=============================================="
echo -e "${GREEN}  ✅ Installation abgeschlossen!${NC}"
echo "=============================================="
echo ""
echo "Starte den Server mit:"
echo "  ./start_server.sh"
echo ""
echo "Oder manuell:"
echo "  cd ComfyUI && python3 main.py --listen 0.0.0.0 --port 8188 --highvram"
echo ""

