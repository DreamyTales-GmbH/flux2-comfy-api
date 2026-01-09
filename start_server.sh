#!/bin/bash
# FLUX.2-dev ComfyUI API - Server Start Script

set -e

echo "=============================================="
echo "  FLUX.2-dev ComfyUI API - Server Start"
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

# Prüfe ob bereits läuft
if lsof -Pi :8188 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}Port 8188 bereits belegt. Stoppe bestehenden Prozess...${NC}"
    pkill -f "python3 main.py" 2>/dev/null || true
    sleep 3
fi

if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}Port 8080 bereits belegt. Stoppe bestehenden Prozess...${NC}"
    pkill -f "python3 api_server.py" 2>/dev/null || true
    sleep 3
fi

# GPU Info
echo ""
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader
echo ""

# Starte Server
echo -e "${GREEN}🚀 Starte ComfyUI Server...${NC}"
echo ""
echo "  API:     http://localhost:8188"
echo "  GUI:     http://localhost:8188"
echo "  Stats:   http://localhost:8188/system_stats"
echo ""
echo "  Modus:   Standard (Optimiert für 32GB GPUs)"
echo ""
echo "  STRG+C zum Stoppen"
echo ""

# Starte API Server
echo -e "${GREEN}🚀 Starte API Wrapper Server (Port 8080)...${NC}"
python3 api_server.py > api_server.log 2>&1 &
echo -e "  Internal API: http://localhost:8080"
echo -e "  Public API:   http://$(curl -s ifconfig.me):42227"
echo ""

cd "$COMFYUI_DIR"
python3 main.py --listen 0.0.0.0 --port 8188 --disable-auto-launch

