#!/bin/bash
# Qwen-Image-Edit 2511 ComfyUI API - Installation Script
# Optimiert für 31.8 GB VRAM mit Lightning (4 Steps)

set -e

echo "=============================================="
echo "  Qwen-Image-Edit 2511 ComfyUI API"
echo "  mit Lightning (4 Steps, FP8)"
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

# Lösche alte FLUX2-Modelle falls vorhanden
if [ -d "ComfyUI/models/diffusion_models" ]; then
    log "🗑️  Lösche alte FLUX2-Modelle..."
    rm -f ComfyUI/models/diffusion_models/flux2-*.gguf 2>/dev/null || true
    rm -f ComfyUI/models/text_encoders/mistral_*.safetensors 2>/dev/null || true
    rm -f ComfyUI/models/vae/flux2-*.safetensors 2>/dev/null || true
fi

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

# ComfyUI-GGUF Custom Node (für GGUF Support falls benötigt)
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
mkdir -p ComfyUI/models/loras
mkdir -p ComfyUI/input
mkdir -p ComfyUI/output

# VRAM-Kalkulation für FP8 fusionierte Lightning Version:
# - qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors: ~19 GB
# - qwen_2.5_vl_7b_fp8_scaled.safetensors:  ~9 GB
# - qwen_image_vae.safetensors:             ~0.3 GB
# Total: ~28.3 GB (passt komfortabel in 31.8 GB)

log "📥 Lade Qwen-Image-Edit 2511 Modelle..."
echo ""

# Diffusion Model - FP8 mit bereits fusionierter Lightning LoRA!
# Dies ist optimal: Lightning bereits integriert, kein separater LoRA-Load nötig
if [ ! -f "ComfyUI/models/diffusion_models/qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors" ]; then
    log "📥 Lade qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors (~19 GB)..."
    log "   (Lightning LoRA bereits fusioniert - 4 Steps Inferenz)"
    cd ComfyUI/models/diffusion_models
    hf download lightx2v/Qwen-Image-Edit-2511-Lightning qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors --local-dir .
    cd ../../..
else
    log "✅ Diffusion Model (Lightning FP8) bereits vorhanden"
fi

# Text Encoder (FP8 für VRAM-Optimierung)
if [ ! -f "ComfyUI/models/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors" ]; then
    log "📥 Lade qwen_2.5_vl_7b_fp8_scaled.safetensors (~9 GB)..."
    cd ComfyUI/models/text_encoders
    hf download Comfy-Org/Qwen-Image_ComfyUI split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors --local-dir .
    # Verschiebe aus split_files
    if [ -f "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors" ]; then
        mv split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors .
        rm -rf split_files .cache 2>/dev/null || true
    fi
    cd ../../..
else
    log "✅ Text Encoder bereits vorhanden"
fi

# VAE
if [ ! -f "ComfyUI/models/vae/qwen_image_vae.safetensors" ]; then
    log "📥 Lade qwen_image_vae.safetensors (~250 MB)..."
    cd ComfyUI/models/vae
    hf download Comfy-Org/Qwen-Image_ComfyUI split_files/vae/qwen_image_vae.safetensors --local-dir .
    # Verschiebe aus split_files
    if [ -f "split_files/vae/qwen_image_vae.safetensors" ]; then
        mv split_files/vae/qwen_image_vae.safetensors .
        rm -rf split_files .cache 2>/dev/null || true
    fi
    cd ../../..
else
    log "✅ VAE bereits vorhanden"
fi

# Optional: Separates Lightning LoRA (nicht benötigt wenn fusioniertes Modell genutzt wird)
# Nur für Flexibilität - kann mit nicht-Lightning Modellen verwendet werden
if [ ! -f "ComfyUI/models/loras/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors" ]; then
    log "📥 Lade Lightning LoRA (optional, für Flexibilität)..."
    cd ComfyUI/models/loras
    hf download lightx2v/Qwen-Image-Edit-2511-Lightning Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors --local-dir .
    cd ../../..
else
    log "✅ Lightning LoRA bereits vorhanden"
fi

# Prüfe Installation
echo ""
log "🔍 Prüfe Installation..."
echo ""

echo "Diffusion Model (Lightning FP8):"
ls -lh ComfyUI/models/diffusion_models/qwen_image_edit_2511*.safetensors 2>/dev/null || echo "  ❌ Nicht gefunden!"

echo ""
echo "Text Encoder:"
ls -lh ComfyUI/models/text_encoders/qwen_*.safetensors 2>/dev/null || echo "  ❌ Nicht gefunden!"

echo ""
echo "VAE:"
ls -lh ComfyUI/models/vae/qwen_*.safetensors 2>/dev/null || echo "  ❌ Nicht gefunden!"

echo ""
echo "Lightning LoRA (optional):"
ls -lh ComfyUI/models/loras/Qwen-Image-Edit-2511-Lightning*.safetensors 2>/dev/null || echo "  (nicht installiert)"

# VRAM-Berechnung anzeigen
echo ""
echo "=============================================="
echo "  VRAM-Berechnung:"
echo "=============================================="
echo "  Diffusion Model (FP8+Lightning): ~19 GB"
echo "  Text Encoder (FP8):              ~9 GB"
echo "  VAE:                             ~0.3 GB"
echo "  ─────────────────────────────────────────"
echo "  Total:                           ~28.3 GB"
echo "  Verfügbar:                       31.8 GB ✅"
echo "  Headroom:                        ~3.5 GB"
echo "=============================================="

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
echo "API Verwendung:"
echo "  from qwen_image_edit_api import QwenImageEditAPI"
echo "  api = QwenImageEditAPI()"
echo "  result = api.image_to_image('input.png', 'make it blue')"
echo ""
echo "Features:"
echo "  - 4-Step Lightning Inferenz (schnell!)"
echo "  - Image-to-Image Editing"
echo "  - Text-to-Image Generation"
echo "  - Optimiert für 31.8 GB VRAM"
echo ""
