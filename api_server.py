from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import time
import shutil
import traceback
from flux2_api import Flux2API

app = FastAPI(title="FLUX.2-dev ComfyUI API Wrapper")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Client
api = Flux2API()

# Input/Output Models
class GenerationRequest(BaseModel):
    prompt: str
    guidance_scale: float = 3.5
    num_inference_steps: int = 15
    seed: Optional[int] = None
    use_existing_cat: bool = True
    input_image_path: Optional[str] = None
    width: int = 1024
    height: int = 1024
    priority: int = 10
    strength: float = 0.35
    lora_url: Optional[str] = None
    lora_scale: float = 1.0
    resize_mode: str = "center_crop"

class GenerationResponse(BaseModel):
    success: bool
    message: str
    image_path: Optional[str] = None
    image_url: Optional[str] = None
    generation_time: Optional[float] = None
    gpu_memory_used: Optional[float] = None
    pipeline_version: str = "4.0.0-lora"
    lora_applied: Optional[str] = None
    lora_scale: Optional[float] = None

@app.get("/")
async def root():
    return {
        "message": "FLUX KONTEXT API V4-LORA läuft",
        "status": "ready",
        "model": "FLUX.2-dev-GGUF/NVFP4",
        "version": "4.0.0-lora"
    }

@app.get("/health")
async def health():
    try:
        stats = api.get_system_stats()
        device = stats["devices"][0]
        vram_free = device["vram_free"] / 1024**3
        return {
            "status": "healthy",
            "gpu_memory_free": f"{vram_free:.2f} GB",
            "pipeline_loaded": True,
            "version": "4.0.0-lora"
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

@app.post("/generate", response_model=GenerationResponse)
async def generate(request: GenerationRequest):
    try:
        print(f"🚀 Generation: {request.prompt}")
        
        # Use NVFP4 as requested by user
        model_to_use = "NVFP4"
        
        result = api.generate(
            prompt=request.prompt,
            width=request.width,
            height=request.height,
            num_inference_steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            seed=request.seed,
            strength=request.strength,
            input_image=request.input_image_path,
            lora_url=request.lora_url,
            lora_scale=request.lora_scale,
            model=model_to_use
        )
        
        public_ip = os.environ.get("PUBLIC_IP", "83.27.147.160")
        external_port = os.environ.get("VAST_TCP_PORT_8080", "42227")
        image_url = f"http://{public_ip}:{external_port}/images/{result['filename']}"
        
        return GenerationResponse(
            success=True,
            message=f"Bild erfolgreich generiert (Modell: {model_to_use})",
            image_path=result['filename'],
            image_url=image_url,
            generation_time=result['generation_time'],
            gpu_memory_used=0.0,
            lora_applied=result.get('lora_applied'),
            lora_scale=request.lora_scale if request.lora_url else None
        )
    except Exception as e:
        print(f"❌ Error in /generate: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/queue")
async def get_queue():
    # Mocking for compatibility
    return {
        "queue_size": 0,
        "total_processed": 0,
        "status": "idle",
        "priority_info": "Niedrigere Zahlen = höhere Priorität",
        "version": "4.0.0-lora"
    }

@app.get("/lora/status")
async def get_lora_status():
    lora_dir = "ComfyUI/models/loras"
    loras = []
    if os.path.exists(lora_dir):
        loras = os.listdir(lora_dir)
    return {
        "current_lora": None,
        "cache": {"total_loras": len(loras), "loras": loras},
        "version": "4.0.0-lora"
    }

@app.post("/upload-base-image")
async def upload_base_image(file: UploadFile = File(...)):
    try:
        input_dir = "ComfyUI/input"
        os.makedirs(input_dir, exist_ok=True)
        file_path = os.path.join(input_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"success": True, "file_path": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/images/{image_name}")
async def get_image(image_name: str):
    output_path = os.path.join("ComfyUI/output", image_name)
    if os.path.exists(output_path):
        return FileResponse(output_path)
    input_path = os.path.join("ComfyUI/input", image_name)
    if os.path.exists(input_path):
        return FileResponse(input_path)
    raise HTTPException(status_code=404, detail="Image not found")

@app.get("/logs")
async def get_logs(lines: int = 50):
    log_file = "api_server.log"
    if os.path.exists(log_file):
        try:
            with open(log_file, "r") as f:
                all_lines = f.readlines()
                return {"logs": [l.strip() for l in all_lines[-lines:]]}
        except:
            return {"logs": ["Error reading logs"]}
    return {"logs": []}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
