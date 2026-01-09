#!/usr/bin/env python3
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flux2_api import Flux2API

def main():
    print("=" * 60)
    print("  FLUX.2-dev NVFP4 Model Test")
    print("=" * 60)
    
    api = Flux2API("http://localhost:8188")
    
    print("[1/1] Text-to-Image (NVFP4, 20 Steps)...")
    try:
        result = api.text_to_image(
            prompt="A futuristic cyberpunk city with neon lights, high quality, 8k",
            width=1024,
            height=1024,
            steps=20,
            seed=None,
            model="NVFP4"
        )
        print(f"      ✅ Generated: {result['filename']}")
        print(f"         Time: {result['generation_time']:.1f}s")
        print(f"         Seed: {result['seed']}")
    except Exception as e:
        print(f"      ❌ Error: {e}")
        
    print("=" * 60)

if __name__ == "__main__":
    main()
