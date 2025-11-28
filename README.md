# FLUX.2-dev ComfyUI API

Eine vollständige API-Lösung für **FLUX.2-dev** Bildgenerierung mit ComfyUI Backend. Unterstützt sowohl **Text-to-Image** als auch **Image-to-Image** Generierung.

## Features

- 🎨 **Text-to-Image**: Generiere Bilder aus Textbeschreibungen
- 🖼️ **Image-to-Image**: Bearbeite bestehende Bilder mit Prompts
- ⚡ **GGUF Quantisierung**: Optimiert für 32GB VRAM GPUs
- 🔥 **HIGH_VRAM Modus**: 100% GPU-Nutzung, kein CPU Offload
- 🐍 **Python API Client**: Einfache Integration in eigene Projekte

## Hardware-Anforderungen

| Komponente | Minimum | Empfohlen |
|------------|---------|-----------|
| **GPU** | NVIDIA RTX 3090 (24GB) | NVIDIA RTX 4090/5090 (24-32GB) |
| **VRAM** | 24 GB | 32 GB |
| **RAM** | 32 GB | 64 GB |
| **Speicher** | 50 GB SSD | 100 GB NVMe SSD |
| **CUDA** | 12.0+ | 12.8+ |

## Modell-Konfigurationen

### Option 1: Q2_K (Empfohlen für 32GB VRAM + Img2Img)
| Komponente | Größe | VRAM |
|------------|-------|------|
| flux2-dev-Q2_K.gguf | 12 GB | ~12 GB |
| mistral_3_small_flux2_fp8.safetensors | 17 GB | ~17 GB |
| flux2-vae.safetensors | 321 MB | ~0.3 GB |
| **Total** | ~30 GB | **~29 GB** ✅ |

### Option 2: Q4_K_M (Bessere Qualität, nur Text-to-Image)
| Komponente | Größe | VRAM |
|------------|-------|------|
| flux2-dev-Q4_K_M.gguf | 19 GB | ~19 GB |
| mistral_3_small_flux2_fp8.safetensors | 17 GB | ~17 GB |
| **Total** | ~36 GB | **~36 GB** ❌ (OOM bei Img2Img) |

## Installation

### 1. Repository klonen

```bash
git clone https://github.com/DreamyTales-GmbH/flux2-comfy-api.git
cd flux2-comfy-api
```

### 2. Installation starten

```bash
chmod +x install.sh
./install.sh
```

Das Installationsskript:
- Installiert ComfyUI und Abhängigkeiten
- Lädt ComfyUI-GGUF Custom Node
- Lädt FLUX.2-dev Modelle (Q2_K + Q4_K_M)
- Lädt Mistral Text Encoder (FP8)
- Lädt VAE

### 3. Server starten

```bash
./start_server.sh
```

Der Server startet auf **Port 8188** mit:
- `--highvram`: Maximale GPU-Nutzung
- `--listen 0.0.0.0`: Erreichbar von außen

## API Verwendung

### Health Check

```bash
curl http://localhost:8188/system_stats
```

### Text-to-Image

```python
from flux2_api import Flux2API

api = Flux2API("http://localhost:8188")

# Text-to-Image
result = api.text_to_image(
    prompt="A majestic red cat wearing a crown, photorealistic, 8k",
    width=1024,
    height=1024,
    steps=10,
    seed=42
)
print(f"Bild gespeichert: {result['filename']}")
```

### Image-to-Image

```python
from flux2_api import Flux2API

api = Flux2API("http://localhost:8188")

# Image-to-Image
result = api.image_to_image(
    input_image="path/to/image.png",  # oder URL
    prompt="Add a colorful parrot on the cat's shoulder",
    denoise=0.65,  # 0.0 = keine Änderung, 1.0 = komplett neu
    steps=10,
    seed=42
)
print(f"Bild gespeichert: {result['filename']}")
```

## API Endpunkte

| Endpunkt | Methode | Beschreibung |
|----------|---------|--------------|
| `/system_stats` | GET | System- und GPU-Status |
| `/prompt` | POST | Workflow zur Queue hinzufügen |
| `/history/{prompt_id}` | GET | Status und Ergebnis abrufen |
| `/view?filename=...` | GET | Generiertes Bild abrufen |

## Ordnerstruktur

```
flux2-comfy-api/
├── install.sh              # Installations-Skript
├── start_server.sh         # Server-Start-Skript
├── flux2_api.py            # Python API Client
├── test_api.py             # Test-Skript
├── README.md               # Diese Datei
└── ComfyUI/                # (wird bei Installation erstellt)
    ├── models/
    │   ├── diffusion_models/
    │   │   ├── flux2-dev-Q2_K.gguf
    │   │   └── flux2-dev-Q4_K_M.gguf
    │   ├── text_encoders/
    │   │   └── mistral_3_small_flux2_fp8.safetensors
    │   └── vae/
    │       └── flux2-vae.safetensors
    ├── input/              # Input-Bilder für Img2Img
    └── output/             # Generierte Bilder
```

## Troubleshooting

### OOM (Out of Memory) Fehler

Wenn du OOM-Fehler bekommst:
1. Verwende `flux2-dev-Q2_K.gguf` statt Q4_K_M
2. Reduziere die Bildgröße (z.B. 768x768)
3. Starte ComfyUI neu um VRAM freizugeben

### Server startet nicht

```bash
# Prüfe ob Port belegt ist
lsof -i :8188

# Beende bestehende Prozesse
pkill -f "python3 main.py"
```

### Modelle werden nicht gefunden

Stelle sicher, dass die Modelle in den richtigen Ordnern liegen:
```bash
ls -la ComfyUI/models/diffusion_models/
ls -la ComfyUI/models/text_encoders/
ls -la ComfyUI/models/vae/
```

## Lizenz

Die FLUX.2-dev Modelle unterliegen der [FLUX.1 [dev] Non-Commercial License](https://huggingface.co/black-forest-labs/FLUX.1-dev/blob/main/LICENSE.md).

## Credits

- [Black Forest Labs](https://blackforestlabs.ai/) - FLUX.2-dev Modell
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - Backend
- [city96](https://huggingface.co/city96) - GGUF Quantisierung
- [Comfy-Org](https://huggingface.co/Comfy-Org) - Text Encoder & VAE

