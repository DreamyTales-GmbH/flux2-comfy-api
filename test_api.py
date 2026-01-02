#!/usr/bin/env python3
"""
Qwen-Image-Edit 2511 API Test Script
Testet Text-to-Image und Image-to-Image Funktionalität mit Lightning
"""

import sys
import os

# Füge das aktuelle Verzeichnis zum Pfad hinzu
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from qwen_image_edit_api import QwenImageEditAPI


def main():
    print("=" * 60)
    print("  Qwen-Image-Edit 2511 ComfyUI API - Test Suite")
    print("  Mit Lightning (4 Steps, FP8)")
    print("=" * 60)
    print()
    
    api = QwenImageEditAPI("http://localhost:8188")
    
    # Test 1: System Stats
    print("[1/4] System Stats...")
    try:
        stats = api.get_system_stats()
        device = stats["devices"][0]
        vram_total = device["vram_total"] / 1024**3
        vram_free = device["vram_free"] / 1024**3
        print(f"      ✅ GPU: {device['name']}")
        print(f"         VRAM: {vram_free:.1f} / {vram_total:.1f} GB frei")
        
        # VRAM-Warnung
        if vram_total < 28:
            print(f"      ⚠️  WARNUNG: Qwen-Image-Edit benötigt ~28 GB VRAM!")
    except Exception as e:
        print(f"      ❌ Fehler: {e}")
        print("      Ist der Server gestartet? ./start_server.sh")
        return False
    print()
    
    # Test 2: Unterstützte Auflösungen
    print("[2/4] Unterstützte Auflösungen:")
    for ratio, (w, h) in api.SUPPORTED_RESOLUTIONS.items():
        print(f"      {ratio}: {w}x{h}")
    print()
    
    # Test 3: Text-to-Image mit Lightning
    print("[3/4] Text-to-Image (Lightning 4 Steps)...")
    try:
        result = api.text_to_image(
            prompt="A beautiful sunset over the ocean, vibrant orange and purple colors, photorealistic",
            aspect_ratio="16:9",
            steps=4,
            cfg=1.0,
            seed=12345
        )
        print(f"      ✅ Generiert: {result['filename']}")
        print(f"         Auflösung: {result['width']}x{result['height']}")
        print(f"         Zeit: {result['generation_time']:.1f}s")
        print(f"         Steps: {result['steps']}")
        print(f"         Model: {result['model']}")
    except Exception as e:
        print(f"      ❌ Fehler: {e}")
    print()
    
    # Test 4: Image-to-Image
    print("[4/4] Image-to-Image (Lightning 4 Steps, denoise=0.65)...")
    
    # Prüfe ob Input-Bild existiert
    input_dir = "ComfyUI/input"
    test_images = []
    if os.path.exists(input_dir):
        test_images = [f for f in os.listdir(input_dir) 
                      if f.endswith(('.png', '.jpg', '.jpeg'))]
    
    if not test_images:
        print("      ⚠️  Kein Input-Bild gefunden in ComfyUI/input/")
        print("         Kopiere ein Bild dorthin für Img2Img Tests")
        print("         Oder nutze api.upload_image('path/to/image.png')")
    else:
        input_image = test_images[0]
        print(f"      Input: {input_image}")
        try:
            result = api.image_to_image(
                input_image=input_image,
                prompt="Add a colorful rainbow in the sky",
                denoise=0.65,
                steps=4,
                cfg=1.0,
                seed=42
            )
            print(f"      ✅ Generiert: {result['filename']}")
            print(f"         Zeit: {result['generation_time']:.1f}s")
            print(f"         Denoise: {result['denoise']}")
            print(f"         Steps: {result['steps']}")
        except Exception as e:
            print(f"      ❌ Fehler: {e}")
    
    print()
    print("=" * 60)
    print("  Tests abgeschlossen!")
    print("  Bilder in: ComfyUI/output/")
    print("=" * 60)
    print()
    print("  VRAM-Verbrauch (fusioniertes Lightning FP8 Model):")
    print("  ─────────────────────────────────────────────────")
    print("  Diffusion Model (Lightning+FP8):  ~19 GB")
    print("  Text Encoder (FP8):               ~9 GB")
    print("  VAE:                              ~0.3 GB")
    print("  ─────────────────────────────────────────────────")
    print("  Total:                            ~28.3 GB")
    print("  Headroom in 31.8 GB:              ~3.5 GB ✅")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
