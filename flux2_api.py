import requests
import json
import time
import uuid
import os
import shutil
import hashlib
from typing import Optional, Dict, Any
from PIL import Image, ImageOps

class Flux2API:
    """API Client für FLUX.2-dev über ComfyUI"""
    
    def __init__(self, base_url: str = "http://localhost:8188"):
        self.base_url = base_url.rstrip("/")
        self.client_id = str(uuid.uuid4())
        
    def _process_image_locally(self, image_path: str, target_width: int = 1024, target_height: int = 1024) -> str:
        """Fix orientation and resize image properly before use"""
        try:
            with Image.open(image_path) as img:
                # Fix orientation (EXIF)
                img = ImageOps.exif_transpose(img)
                img = img.convert("RGB")
                
                # Smart resize (center crop to maintain aspect ratio)
                w, h = img.size
                target_ratio = target_width / target_height
                img_ratio = w / h
                
                if img_ratio > target_ratio:
                    # Wider than target
                    new_w = int(h * target_ratio)
                    left = (w - new_w) // 2
                    img = img.crop((left, 0, left + new_w, h))
                elif img_ratio < target_ratio:
                    # Taller than target
                    new_h = int(w / target_ratio)
                    top = (h - new_h) // 2
                    img = img.crop((0, top, w, top + new_h))
                
                img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
                
                # Save back to same path
                processed_filename = f"proc_{os.path.basename(image_path)}"
                processed_path = os.path.join(os.path.dirname(image_path), processed_filename)
                img.save(processed_path, quality=95)
                return processed_filename
        except Exception as e:
            print(f"⚠️ Image processing failed: {e}")
            return os.path.basename(image_path)

    def upload_image_from_url(self, image_url: str, width: int = 1024, height: int = 1024) -> str:
        """Download image from URL and save to ComfyUI/input"""
        input_dir = "ComfyUI/input"
        os.makedirs(input_dir, exist_ok=True)
        
        url_hash = hashlib.md5(image_url.encode()).hexdigest()
        filename = f"web_{url_hash}.jpg"
        dest_path = os.path.join(input_dir, filename)
        
        if not os.path.exists(dest_path):
            print(f"📥 Downloading image from URL...")
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(image_url, headers=headers, timeout=30)
            response.raise_for_status()
            with open(dest_path, "wb") as f:
                f.write(response.content)
        
        return self._process_image_locally(dest_path, width, height)

    def upload_image(self, image_path: str, width: int = 1024, height: int = 1024) -> str:
        """Copy and process image for ComfyUI"""
        input_dir = "ComfyUI/input"
        os.makedirs(input_dir, exist_ok=True)
        
        filename = os.path.basename(image_path)
        dest_path = os.path.join(input_dir, filename)
        
        if image_path != dest_path:
            shutil.copy2(image_path, dest_path)
            
        return self._process_image_locally(dest_path, width, height)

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
    
    def get_system_stats(self) -> Dict:
        """System-Status abrufen"""
        response = requests.get(f"{self.base_url}/system_stats")
        return response.json()
    
    def download_lora(self, lora_url: str) -> str:
        """Download LoRA von URL und speichere in ComfyUI/models/loras"""
        lora_dir = "ComfyUI/models/loras"
        os.makedirs(lora_dir, exist_ok=True)
        
        url_hash = hashlib.md5(lora_url.encode()).hexdigest()
        filename = f"lora_{url_hash}.safetensors"
        dest_path = os.path.join(lora_dir, filename)
        
        if os.path.exists(dest_path):
            return filename
            
        print(f"📥 Downloade LoRA von {lora_url}...")
        response = requests.get(lora_url, stream=True, timeout=120)
        response.raise_for_status()
        
        with open(dest_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        return filename

    def generate(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        num_inference_steps: int = 15,
        guidance_scale: float = 3.5,
        seed: Optional[int] = None,
        strength: float = 1.0,
        input_image: Optional[str] = None,
        model: str = "NVFP4",
        lora_url: Optional[str] = None,
        lora_scale: float = 1.0,
        filename_prefix: str = "flux2_gen"
    ) -> Dict[str, Any]:
        """
        Unified Generation Methode (Text-to-Image oder Image-to-Image)
        """
        if seed is None:
            seed = int(time.time() * 1000) % (2**32)
            
        # Model Loader Setup
        if model == "NVFP4":
            model_file = "flux2-dev-nvfp4.safetensors"
            model_loader_class = "UNETLoader"
            model_loader_input_key = "unet_name"
            model_loader_extra_inputs = {"weight_dtype": "default"}
        else:
            model_file = f"flux2-dev-{model}.gguf"
            model_loader_class = "UnetLoaderGGUF"
            model_loader_input_key = "unet_name"
            model_loader_extra_inputs = {}
            
        workflow_inputs = {model_loader_input_key: model_file}
        workflow_inputs.update(model_loader_extra_inputs)
        
        workflow = {
            "1": {
                "class_type": model_loader_class,
                "inputs": workflow_inputs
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
            }
        }
        
        last_model_node = "1"
        last_clip_node = "2"
        
        # LoRA hinzufügen
        if lora_url:
            lora_file = self.download_lora(lora_url)
            workflow["10"] = {
                "class_type": "LoraLoader",
                "inputs": {
                    "model": ["1", 0],
                    "clip": ["2", 0],
                    "lora_name": lora_file,
                    "strength_model": lora_scale,
                    "strength_clip": lora_scale
                }
            }
            last_model_node = "10"
            last_clip_node = "10"
            
        # Prompt Encoding
        workflow["4"] = {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": prompt, "clip": [last_clip_node, 0]}
        }
        
        # Latent / Image Input
        if input_image:
            if input_image.startswith(('http://', 'https://')):
                image_name = self.upload_image_from_url(input_image, width, height)
            else:
                image_name = self.upload_image(input_image, width, height)
                
            workflow["5"] = {
                "class_type": "LoadImage",
                "inputs": {"image": image_name}
            }
            workflow["11"] = {
                "class_type": "VAEEncode",
                "inputs": {"pixels": ["5", 0], "vae": ["3", 0]}
            }
            latent_node = "11"
            denoise = strength
        else:
            workflow["5"] = {
                "class_type": "EmptyFlux2LatentImage",
                "inputs": {"width": width, "height": height, "batch_size": 1}
            }
            latent_node = "5"
            denoise = 1.0
            
        # Sampler
        workflow["6"] = {
            "class_type": "KSampler",
            "inputs": {
                "model": [last_model_node, 0],
                "positive": ["4", 0],
                "negative": ["4", 0],
                "latent_image": [latent_node, 0],
                "seed": seed,
                "steps": num_inference_steps,
                "cfg": guidance_scale,
                "sampler_name": "euler",
                "scheduler": "normal",
                "denoise": denoise
            }
        }
        
        # Decode and Save
        workflow["7"] = {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["6", 0], "vae": ["3", 0]}
        }
        workflow["8"] = {
            "class_type": "SaveImage",
            "inputs": {"images": ["7", 0], "filename_prefix": filename_prefix}
        }
        
        start_time = time.time()
        prompt_id = self._queue_prompt(workflow)
        result_data = self._wait_for_completion(prompt_id)
        generation_time = time.time() - start_time
        
        outputs = result_data.get("outputs", {})
        filename = outputs.get("8", {}).get("images", [{}])[0].get("filename", "unknown")
        
        return {
            "success": True,
            "filename": filename,
            "prompt_id": prompt_id,
            "generation_time": generation_time,
            "seed": seed,
            "model": model,
            "lora_applied": lora_url if lora_url else None
        }

    def text_to_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024,
        steps: int = 10,
        cfg: float = 3.5,
        seed: Optional[int] = None,
        model: str = "NVFP4",
        filename_prefix: str = "flux2_txt2img"
    ) -> Dict[str, Any]:
        return self.generate(
            prompt=prompt, width=width, height=height, 
            num_inference_steps=steps, guidance_scale=cfg, 
            seed=seed, model=model, filename_prefix=filename_prefix
        )
    
    def image_to_image(
        self,
        input_image: str,
        prompt: str,
        denoise: float = 0.5,
        steps: int = 10,
        cfg: float = 3.5,
        seed: Optional[int] = None,
        model: str = "NVFP4",
        filename_prefix: str = "flux2_img2img"
    ) -> Dict[str, Any]:
        return self.generate(
            prompt=prompt, input_image=input_image, strength=denoise,
            num_inference_steps=steps, guidance_scale=cfg,
            seed=seed, model=model, filename_prefix=filename_prefix
        )
