#!/usr/bin/env python3
"""
FLUX.2-dev API Test Script
Testet Text-to-Image und Image-to-Image Funktionalität
"""

import sys
import os

# Füge das aktuelle Verzeichnis zum Pfad hinzu
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flux2_api import Flux2API


def main():
    print("=" * 60)
    print("  FLUX.2-dev ComfyUI API - Test Suite")
    print("=" * 60)
    print()
    
    api = Flux2API("http://localhost:8188")
    
    # Test 1: System Stats
    print("[1/3] System Stats...")
    try:
        stats = api.get_system_stats()
        device = stats["devices"][0]
        vram_total = device["vram_total"] / 1024**3
        vram_free = device["vram_free"] / 1024**3
        print(f"      ✅ GPU: {device['name']}")
        print(f"         VRAM: {vram_free:.1f} / {vram_total:.1f} GB frei")
    except Exception as e:
        print(f"      ❌ Fehler: {e}")
        print("      Ist der Server gestartet? ./start_server.sh")
        return False
    print()
    
    # Test 2: Text-to-Image
    print("[2/3] Text-to-Image (Q4_K_M, 10 Steps)...")
    try:
        result = api.text_to_image(
            prompt="A beautiful sunset over the ocean, vibrant orange and purple colors, photorealistic",
            width=1024,
            height=1024,
            steps=10,
            seed=12345,
            model="Q4_K_M"
        )
        print(f"      ✅ Generiert: {result['filename']}")
        print(f"         Zeit: {result['generation_time']:.1f}s")
    except Exception as e:
        print(f"      ❌ Fehler: {e}")
    print()
    
    # Test 3: Image-to-Image
    print("[3/3] Image-to-Image (Q2_K, denoise=0.65)...")
    
    # Prüfe ob Input-Bild existiert
    input_dir = "ComfyUI/input"
    test_images = [f for f in os.listdir(input_dir) if f.endswith(('.png', '.jpg', '.jpeg'))] if os.path.exists(input_dir) else []
    
    if not test_images:
        print("      ⚠️  Kein Input-Bild gefunden in ComfyUI/input/")
        print("         Kopiere ein Bild dorthin für Img2Img Tests")
    else:
        input_image = test_images[0]
        print(f"      Input: {input_image}")
        try:
            result = api.image_to_image(
                input_image=input_image,
                prompt="Add a colorful parrot sitting on the shoulder",
                denoise=0.65,
                steps=10,
                seed=42,
                model="Q2_K"
            )
            print(f"      ✅ Generiert: {result['filename']}")
            print(f"         Zeit: {result['generation_time']:.1f}s")
        except Exception as e:
            print(f"      ❌ Fehler: {e}")
    
    print()
    print("=" * 60)
    print("  Tests abgeschlossen!")
    print("  Bilder in: ComfyUI/output/")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

