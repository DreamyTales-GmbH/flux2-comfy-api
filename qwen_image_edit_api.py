#!/usr/bin/env python3
"""
Qwen-Image-Edit 2511 ComfyUI API Client
Mit Lightning (4-Step Inferenz, FP8)
Optimiert für 31.8 GB VRAM
"""

import requests
import json
import time
import uuid
import os
import shutil
from typing import Optional, Dict, Any, List, Tuple


class QwenImageEditAPI:
    """API Client für Qwen-Image-Edit 2511 über ComfyUI"""
    
    # Unterstützte Bildgrößen für Qwen-Image-Edit 2511
    SUPPORTED_RESOLUTIONS = {
        "1:1": (1328, 1328),
        "16:9": (1664, 928),
        "9:16": (928, 1664),
        "4:3": (1472, 1104),
        "3:4": (1104, 1472),
        "3:2": (1584, 1056),
        "2:3": (1056, 1584),
    }
    
    def __init__(self, base_url: str = "http://localhost:8188"):
        self.base_url = base_url.rstrip("/")
        self.client_id = str(uuid.uuid4())
        
    def _queue_prompt(self, workflow: Dict) -> str:
        """Workflow zur Queue hinzufügen"""
        payload = {"prompt": workflow, "client_id": self.client_id}
        response = requests.post(f"{self.base_url}/prompt", json=payload)
        result = response.json()
        
        if "error" in result:
            raise Exception(f"API Error: {result['error']}")
        if "prompt_id" not in result:
            raise Exception(f"Unexpected response: {result}")
            
        return result["prompt_id"]
    
    def _wait_for_completion(self, prompt_id: str, timeout: int = 300) -> Dict:
        """Warte auf Fertigstellung"""
        start = time.time()
        while time.time() - start < timeout:
            response = requests.get(f"{self.base_url}/history/{prompt_id}")
            history = response.json()
            
            if prompt_id in history:
                status = history[prompt_id].get("status", {})
                
                # Fehler prüfen
                if status.get("status_str") == "error":
                    for msg in status.get("messages", []):
                        if msg[0] == "execution_error":
                            error_msg = msg[1].get("exception_message", "Unknown error")
                            raise Exception(f"Generation failed: {error_msg}")
                    raise Exception("Generation failed with unknown error")
                
                # Erfolg prüfen
                if history[prompt_id].get("outputs"):
                    return history[prompt_id]
                    
            time.sleep(1)
            
        raise TimeoutError(f"Generation timed out after {timeout}s")
    
    def get_resolution(self, aspect_ratio: str = "1:1") -> Tuple[int, int]:
        """
        Hole optimale Auflösung für Aspect Ratio
        
        Args:
            aspect_ratio: "1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"
            
        Returns:
            (width, height) Tuple
        """
        if aspect_ratio not in self.SUPPORTED_RESOLUTIONS:
            raise ValueError(f"Unsupported aspect ratio: {aspect_ratio}. "
                           f"Supported: {list(self.SUPPORTED_RESOLUTIONS.keys())}")
        return self.SUPPORTED_RESOLUTIONS[aspect_ratio]
    
    def get_system_stats(self) -> Dict:
        """System-Status abrufen"""
        response = requests.get(f"{self.base_url}/system_stats")
        return response.json()
    
    def text_to_image(
        self,
        prompt: str,
        aspect_ratio: str = "1:1",
        width: Optional[int] = None,
        height: Optional[int] = None,
        steps: int = 4,
        cfg: float = 1.0,
        seed: Optional[int] = None,
        filename_prefix: str = "qwen_txt2img"
    ) -> Dict[str, Any]:
        """
        Text-to-Image Generierung mit Qwen-Image 2511 Lightning
        
        Args:
            prompt: Textbeschreibung des gewünschten Bildes
            aspect_ratio: Bildformat - "1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"
            width: Bildbreite (überschreibt aspect_ratio)
            height: Bildhöhe (überschreibt aspect_ratio)
            steps: Anzahl der Sampling-Schritte (default: 4 - Lightning optimiert)
            cfg: Classifier-Free Guidance Scale (default: 1.0 für Lightning)
            seed: Random Seed (default: zufällig)
            filename_prefix: Präfix für Dateiname
            
        Returns:
            Dict mit filename, generation_time, etc.
        """
        if seed is None:
            seed = int(time.time() * 1000) % (2**32)
        
        # Auflösung bestimmen
        if width is None or height is None:
            width, height = self.get_resolution(aspect_ratio)
        
        # Workflow für Text-to-Image mit fusioniertem Lightning Model
        workflow = {
            "1": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
                    "type": "qwen_image"
                }
            },
            "2": {
                "class_type": "UNETLoader",
                "inputs": {
                    "unet_name": "qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors",
                    "weight_dtype": "fp8_e4m3fn"
                }
            },
            "3": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "qwen_image_vae.safetensors"}
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt, "clip": ["1", 0]}
            },
            "5": {
                "class_type": "EmptyLatentImage",
                "inputs": {"width": width, "height": height, "batch_size": 1}
            },
            "6": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["2", 0],
                    "positive": ["4", 0],
                    "negative": ["4", 0],
                    "latent_image": ["5", 0],
                    "seed": seed,
                    "steps": steps,
                    "cfg": cfg,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": 1.0
                }
            },
            "7": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["6", 0], "vae": ["3", 0]}
            },
            "8": {
                "class_type": "SaveImage",
                "inputs": {"images": ["7", 0], "filename_prefix": filename_prefix}
            }
        }
        
        start_time = time.time()
        prompt_id = self._queue_prompt(workflow)
        result = self._wait_for_completion(prompt_id)
        generation_time = time.time() - start_time
        
        outputs = result.get("outputs", {})
        filename = outputs.get("8", {}).get("images", [{}])[0].get("filename", "unknown")
        
        return {
            "success": True,
            "filename": filename,
            "prompt_id": prompt_id,
            "generation_time": generation_time,
            "seed": seed,
            "width": width,
            "height": height,
            "steps": steps,
            "model": "qwen_image_edit_2511_lightning_fp8"
        }
    
    def image_to_image(
        self,
        input_image: str,
        prompt: str,
        denoise: float = 0.65,
        steps: int = 4,
        cfg: float = 1.0,
        seed: Optional[int] = None,
        filename_prefix: str = "qwen_img2img"
    ) -> Dict[str, Any]:
        """
        Image-to-Image Bearbeitung mit Qwen-Image-Edit 2511 Lightning
        
        Args:
            input_image: Pfad zum Input-Bild (muss in ComfyUI/input/ liegen)
            prompt: Textbeschreibung der gewünschten Änderungen
            denoise: Stärke der Änderung (0.0 = keine, 1.0 = komplett neu)
            steps: Anzahl der Sampling-Schritte (default: 4 - Lightning optimiert)
            cfg: Classifier-Free Guidance Scale (default: 1.0 für Lightning)
            seed: Random Seed (default: zufällig)
            filename_prefix: Präfix für Dateiname
            
        Returns:
            Dict mit filename, generation_time, etc.
            
        Note:
            VRAM-Verbrauch mit fusioniertem Lightning FP8 Model:
            - Diffusion Model (Lightning+FP8): ~19 GB
            - Text Encoder FP8:                ~9 GB
            - VAE:                             ~0.3 GB
            - Total:                           ~28.3 GB
            - Headroom in 31.8 GB:             ~3.5 GB
        """
        if seed is None:
            seed = int(time.time() * 1000) % (2**32)
            
        # Nur Dateiname für ComfyUI
        image_name = os.path.basename(input_image)
        
        workflow = {
            "1": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
                    "type": "qwen_image"
                }
            },
            "2": {
                "class_type": "UNETLoader",
                "inputs": {
                    "unet_name": "qwen_image_edit_2511_fp8_e4m3fn_scaled_lightning_comfyui.safetensors",
                    "weight_dtype": "fp8_e4m3fn"
                }
            },
            "3": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "qwen_image_vae.safetensors"}
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt, "clip": ["1", 0]}
            },
            "9": {
                "class_type": "LoadImage",
                "inputs": {"image": image_name}
            },
            "11": {
                "class_type": "VAEEncode",
                "inputs": {"pixels": ["9", 0], "vae": ["3", 0]}
            },
            "6": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["2", 0],
                    "positive": ["4", 0],
                    "negative": ["4", 0],
                    "latent_image": ["11", 0],
                    "seed": seed,
                    "steps": steps,
                    "cfg": cfg,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "denoise": denoise
                }
            },
            "7": {
                "class_type": "VAEDecode",
                "inputs": {"samples": ["6", 0], "vae": ["3", 0]}
            },
            "8": {
                "class_type": "SaveImage",
                "inputs": {"images": ["7", 0], "filename_prefix": filename_prefix}
            }
        }
        
        start_time = time.time()
        prompt_id = self._queue_prompt(workflow)
        result = self._wait_for_completion(prompt_id)
        generation_time = time.time() - start_time
        
        outputs = result.get("outputs", {})
        filename = outputs.get("8", {}).get("images", [{}])[0].get("filename", "unknown")
        
        return {
            "success": True,
            "filename": filename,
            "prompt_id": prompt_id,
            "generation_time": generation_time,
            "seed": seed,
            "denoise": denoise,
            "steps": steps,
            "model": "qwen_image_edit_2511_lightning_fp8"
        }
    
    def upload_image(self, image_path: str, comfyui_input_dir: str = "ComfyUI/input") -> str:
        """
        Kopiere ein Bild in den ComfyUI Input-Ordner
        
        Args:
            image_path: Pfad zum Quellbild
            comfyui_input_dir: Pfad zum ComfyUI Input-Ordner
            
        Returns:
            Dateiname im Input-Ordner
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
            
        filename = os.path.basename(image_path)
        dest_path = os.path.join(comfyui_input_dir, filename)
        
        shutil.copy2(image_path, dest_path)
        return filename
    
    def download_image(self, filename: str, output_path: str) -> str:
        """
        Lade generiertes Bild herunter
        
        Args:
            filename: Dateiname des generierten Bildes
            output_path: Lokaler Speicherpfad
            
        Returns:
            Pfad zum heruntergeladenen Bild
        """
        response = requests.get(f"{self.base_url}/view", params={"filename": filename})
        response.raise_for_status()
        
        with open(output_path, "wb") as f:
            f.write(response.content)
            
        return output_path


# Beispiel-Verwendung
if __name__ == "__main__":
    api = QwenImageEditAPI()
    
    # System-Status
    print("System Stats:")
    try:
        stats = api.get_system_stats()
        device = stats["devices"][0]
        print(f"  GPU: {device['name']}")
        print(f"  VRAM: {device['vram_total'] / 1024**3:.1f} GB")
    except Exception as e:
        print(f"  ❌ Server nicht erreichbar: {e}")
        print("  Starte mit: ./start_server.sh")
        exit(1)
    
    print()
    print("Unterstützte Auflösungen:")
    for ratio, (w, h) in api.SUPPORTED_RESOLUTIONS.items():
        print(f"  {ratio}: {w}x{h}")
    
    print()
    print("Text-to-Image Test (Lightning 4-Steps)...")
    result = api.text_to_image(
        prompt="A majestic red cat wearing a golden crown, photorealistic, 8k",
        aspect_ratio="1:1",
        steps=4,
        seed=42
    )
    print(f"  ✅ {result['filename']} ({result['generation_time']:.1f}s)")
