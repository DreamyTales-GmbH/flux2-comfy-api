#!/usr/bin/env python3
"""
FLUX.2-dev ComfyUI API Client
Einfache Python-Schnittstelle für Text-to-Image und Image-to-Image Generierung
"""

import requests
import json
import time
import uuid
import os
import shutil
from typing import Optional, Dict, Any


class Flux2API:
    """API Client für FLUX.2-dev über ComfyUI"""
    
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
    
    def _build_base_workflow(self, model: str = "Q2_K") -> Dict:
        """Basis-Workflow erstellen"""
        model_file = f"flux2-dev-{model}.gguf"
        
        return {
            "model_loader": {
                "class_type": "UnetLoaderGGUF",
                "inputs": {"unet_name": model_file}
            },
            "clip_loader": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "mistral_3_small_flux2_fp8.safetensors",
                    "type": "flux2"
                }
            },
            "vae_loader": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "flux2-vae.safetensors"}
            }
        }
    
    def get_system_stats(self) -> Dict:
        """System-Status abrufen"""
        response = requests.get(f"{self.base_url}/system_stats")
        return response.json()
    
    def text_to_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        steps: int = 10,
        cfg: float = 3.5,
        seed: Optional[int] = None,
        model: str = "Q4_K_M",
        filename_prefix: str = "flux2_txt2img"
    ) -> Dict[str, Any]:
        """
        Text-to-Image Generierung
        
        Args:
            prompt: Textbeschreibung des gewünschten Bildes
            width: Bildbreite (default: 1024)
            height: Bildhöhe (default: 1024)
            steps: Anzahl der Sampling-Schritte (default: 10)
            cfg: Classifier-Free Guidance Scale (default: 3.5)
            seed: Random Seed (default: zufällig)
            model: GGUF Modell - "Q2_K" oder "Q4_K_M" (default: Q4_K_M)
            filename_prefix: Präfix für Dateiname
            
        Returns:
            Dict mit filename, generation_time, etc.
        """
        if seed is None:
            seed = int(time.time() * 1000) % (2**32)
            
        model_file = f"flux2-dev-{model}.gguf"
        
        workflow = {
            "1": {
                "class_type": "UnetLoaderGGUF",
                "inputs": {"unet_name": model_file}
            },
            "2": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "mistral_3_small_flux2_fp8.safetensors",
                    "type": "flux2"
                }
            },
            "3": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "flux2-vae.safetensors"}
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt, "clip": ["2", 0]}
            },
            "5": {
                "class_type": "EmptyFlux2LatentImage",
                "inputs": {"width": width, "height": height, "batch_size": 1}
            },
            "6": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["1", 0],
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
            "model": model
        }
    
    def image_to_image(
        self,
        input_image: str,
        prompt: str,
        denoise: float = 0.65,
        steps: int = 10,
        cfg: float = 3.5,
        seed: Optional[int] = None,
        model: str = "Q2_K",
        filename_prefix: str = "flux2_img2img"
    ) -> Dict[str, Any]:
        """
        Image-to-Image Generierung
        
        Args:
            input_image: Pfad zum Input-Bild (muss in ComfyUI/input/ liegen)
            prompt: Textbeschreibung der gewünschten Änderungen
            denoise: Stärke der Änderung (0.0 = keine, 1.0 = komplett neu)
            steps: Anzahl der Sampling-Schritte (default: 10)
            cfg: Classifier-Free Guidance Scale (default: 3.5)
            seed: Random Seed (default: zufällig)
            model: GGUF Modell - "Q2_K" empfohlen für Img2Img (default: Q2_K)
            filename_prefix: Präfix für Dateiname
            
        Returns:
            Dict mit filename, generation_time, etc.
            
        Note:
            Für Img2Img wird Q2_K empfohlen, da Q4_K_M + FP8 Encoder > 32GB VRAM benötigt
        """
        if seed is None:
            seed = int(time.time() * 1000) % (2**32)
            
        # Nur Dateiname für ComfyUI
        image_name = os.path.basename(input_image)
        model_file = f"flux2-dev-{model}.gguf"
        
        workflow = {
            "1": {
                "class_type": "UnetLoaderGGUF",
                "inputs": {"unet_name": model_file}
            },
            "2": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "mistral_3_small_flux2_fp8.safetensors",
                    "type": "flux2"
                }
            },
            "3": {
                "class_type": "VAELoader",
                "inputs": {"vae_name": "flux2-vae.safetensors"}
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {"text": prompt, "clip": ["2", 0]}
            },
            "10": {
                "class_type": "LoadImage",
                "inputs": {"image": image_name}
            },
            "11": {
                "class_type": "VAEEncode",
                "inputs": {"pixels": ["10", 0], "vae": ["3", 0]}
            },
            "6": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["1", 0],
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
            "model": model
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


# Beispiel-Verwendung
if __name__ == "__main__":
    api = Flux2API()
    
    # System-Status
    print("System Stats:")
    stats = api.get_system_stats()
    device = stats["devices"][0]
    print(f"  GPU: {device['name']}")
    print(f"  VRAM: {device['vram_total'] / 1024**3:.1f} GB")
    print()
    
    # Text-to-Image Test
    print("Text-to-Image Test...")
    result = api.text_to_image(
        prompt="A majestic red cat wearing a golden crown, photorealistic, 8k",
        steps=10,
        seed=42
    )
    print(f"  ✅ {result['filename']} ({result['generation_time']:.1f}s)")

