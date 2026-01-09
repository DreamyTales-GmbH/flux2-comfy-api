#!/usr/bin/env python3
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flux2_api import Flux2API

def main():
    print("=" * 60)
    print("  FLUX.2-dev NVFP4 Image-to-Image (Edit) Test")
    print("=" * 60)
    
    api = Flux2API("http://localhost:8188")
    
    # We copied flux2_txt2img_00002_.png to test_input.png
    input_image = "test_input.png"
    
    print(f"[1/1] Image-to-Image (NVFP4, denoise=0.6, 20 Steps)...")
    try:
        result = api.image_to_image(
            input_image=input_image,
            prompt="A futuristic cyberpunk city with neon lights, many flying cars in the sky, cinematic lighting, 8k",
            denoise=0.6,
            steps=20,
            seed=42,
            model="NVFP4"
        )
        print(f"      ✅ Generated: {result['filename']}")
        print(f"         Time: {result['generation_time']:.1f}s")
    except Exception as e:
        print(f"      ❌ Error: {e}")
        
    print("=" * 60)

if __name__ == "__main__":
    main()
