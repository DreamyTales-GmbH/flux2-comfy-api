#!/bin/bash
# Qwen-Image-Edit 2511 ComfyUI API - Server Start Script
# Mit Lightning (4-Step Inferenz, FP8)

set -e

echo "=============================================="
echo "  Qwen-Image-Edit 2511 ComfyUI API"
echo "  Mit Lightning (4 Steps, FP8)"
echo "=============================================="

# Farben
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMFYUI_DIR="$SCRIPT_DIR/ComfyUI"

# Prüfe ob ComfyUI existiert
if [ ! -d "$COMFYUI_DIR" ]; then
    echo -e "${YELLOW}ComfyUI nicht gefunden. Bitte erst ./install.sh ausführen${NC}"
    exit 1
fi

# Prüfe ob Modelle existieren
if [ ! -f "$COMFYUI_DIR/models/diffusion_models/qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors" ]; then
    echo -e "${YELLOW}Qwen-Image-Edit Lightning Model nicht gefunden. Bitte erst ./install.sh ausführen${NC}"
    exit 1
fi

# Prüfe ob bereits läuft
if lsof -Pi :8188 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}Port 8188 bereits belegt. Stoppe bestehenden Prozess...${NC}"
    pkill -f "python3 main.py" 2>/dev/null || true
    sleep 3
fi

# GPU Info
echo ""
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader
echo ""

# VRAM-Warnung
GPU_VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1 | tr -d ' ')
if [ "$GPU_VRAM" -lt 28000 ]; then
    echo -e "${YELLOW}⚠️  WARNUNG: Qwen-Image-Edit benötigt ~28 GB VRAM!${NC}"
    echo -e "${YELLOW}   Deine GPU hat nur ${GPU_VRAM} MB.${NC}"
    echo ""
fi

# VRAM-Kalkulation
echo "  VRAM-Berechnung (fusioniertes Lightning FP8):"
echo "  ─────────────────────────────────────────────"
echo "  Diffusion Model (Lightning+FP8):  ~19 GB"
echo "  Text Encoder (FP8):               ~9 GB"
echo "  VAE:                              ~0.3 GB"
echo "  ─────────────────────────────────────────────"
echo "  Total:                            ~28.3 GB"
echo "  Headroom in 31.8 GB:              ~3.5 GB ✅"
echo ""

# Starte Server
echo -e "${GREEN}🚀 Starte ComfyUI Server...${NC}"
echo ""
echo "  API:     http://localhost:8188"
echo "  GUI:     http://localhost:8188"
echo "  Stats:   http://localhost:8188/system_stats"
echo ""
echo "  Modus:   --highvram (100% GPU, kein CPU Offload)"
echo ""
echo "  STRG+C zum Stoppen"
echo ""

cd "$COMFYUI_DIR"
python3 main.py --listen 0.0.0.0 --port 8188 --highvram --disable-auto-launch
