"""Single short text-to-video acceptance test on Kaggle GPU.
Creates one 24-frame 256x256 MP4. Does not touch the HeartMuLa worker.
"""
import json, os, shutil, subprocess, traceback, hashlib
from datetime import datetime, timezone

OUT="/kaggle/working"
os.makedirs(OUT, exist_ok=True)
VIDEO=os.path.join(OUT,"t2v_acceptance_clip_9x16.mp4")
SQUARE=os.path.join(OUT,"t2v_acceptance_square_temp.mp4")
REPORT=os.path.join(OUT,"t2v_acceptance_report.json")
LOG=os.path.join(OUT,"t2v_acceptance.log")
report={
 "test":"text_to_video_acceptance","model":"damo-vilab/text-to-video-ms-1.7b",
 "started_utc":datetime.now(timezone.utc).isoformat(),"status":"started",
 "generation":{"attempted":False,"video_created":False},
 "spec":{"frames":24,"width":256,"height":256,"fps":8,"steps":25},
 "gpu":{},"storage":{}
}
def save():
 report["updated_utc"]=datetime.now(timezone.utc).isoformat()
 with open(REPORT,"w",encoding="utf-8") as f: json.dump(report,f,ensure_ascii=False,indent=2)
def log(s):
 with open(LOG,"a",encoding="utf-8") as f: f.write(str(s)+"\n")
 print(s,flush=True)
try:
 import torch
 if not torch.cuda.is_available(): raise RuntimeError("No CUDA GPU is visible to Kaggle kernel.")
 report["gpu"]={"name":torch.cuda.get_device_name(0),"count":torch.cuda.device_count(),
                "vram_gib":round(torch.cuda.get_device_properties(0).total_memory/1024**3,2)}
 report["storage"]={"working_free_gib":round(shutil.disk_usage(OUT).free/1024**3,2)}
 if shutil.disk_usage(OUT).free < 5*1024**3:
  raise RuntimeError("Less than 5 GiB free in /kaggle/working; stopping safely.")
 # Kaggle image already contains PyTorch/CUDA. Install only the inference stack.
 # Python 3.13 needs a tokenizers wheel; transformers 4.44 pins tokenizers<0.20,
 # which falls back to a Rust source build and fails on the stock Kaggle image.
 # Use a Python-3.13-compatible Transformers/tokenizers pair instead.
 subprocess.run(["python","-m","pip","install","--no-cache-dir",
  "diffusers==0.36.0","transformers==4.57.3","tokenizers==0.22.1",
  "accelerate==1.12.0","safetensors>=0.4.4","imageio[ffmpeg]"],
  check=True,timeout=1200)
 import diffusers, transformers
 from diffusers import DiffusionPipeline
 from diffusers.utils import export_to_video
 report["runtime"]={"torch":torch.__version__,"diffusers":diffusers.__version__,
                    "transformers":transformers.__version__}
 pipe=DiffusionPipeline.from_pretrained(
   "damo-vilab/text-to-video-ms-1.7b",
   torch_dtype=torch.float16,
   variant="fp16",
   use_safetensors=True
 )
 pipe.enable_model_cpu_offload()
 pipe.enable_vae_slicing()
 pipe.enable_vae_tiling()
 try: pipe.enable_attention_slicing("max")
 except Exception: pass
 prompt=("A cheerful 4-year-old Bangladeshi Muslim boy wearing a simple red kurta, "
         "playing with colorful educational wooden blocks on a low table in a warm, "
         "sunlit family living room, gentle natural movement, cinematic realistic video, "
         "consistent child appearance, vertical composition, no text, no logos, no watermark.")
 report["generation"]["attempted"]=True
 result=pipe(prompt,num_frames=24,num_inference_steps=25,guidance_scale=7.0)
 frames=result.frames[0]
 if frames is None or len(frames) == 0: raise RuntimeError("The text-to-video model returned no frames.")
 export_to_video(frames,SQUARE,fps=8)
 # Convert the model's native square frame to 9:16 without cropping the subject.
 # A blurred full-frame background fills the portrait canvas; the original frame stays centered.
 subprocess.run(["ffmpeg","-y","-i",SQUARE,"-filter_complex",
  "[0:v]split[bg][fg];[bg]scale=450:800:force_original_aspect_ratio=increase,crop=450:800,boxblur=20:10[bg];"
  "[fg]scale=450:450:force_original_aspect_ratio=decrease[fg];"
  "[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]",
  "-map","[v]","-an","-c:v","libx264","-preset","veryfast","-crf","23","-r","8",
  "-movflags","+faststart",VIDEO],check=True,timeout=300)
 if not os.path.isfile(VIDEO) or os.path.getsize(VIDEO)<20000:
  raise RuntimeError("MP4 missing or unexpectedly small after export.")
 probe=subprocess.run(["ffprobe","-v","error","-show_entries",
  "format=duration,size:stream=width,height,codec_name,r_frame_rate",
  "-of","json",VIDEO],capture_output=True,text=True,timeout=60)
 if probe.returncode: raise RuntimeError("ffprobe failed: "+probe.stderr[-1500:])
 meta=json.loads(probe.stdout)
 sha=hashlib.sha256(open(VIDEO,"rb").read()).hexdigest()
 report["generation"].update({"video_created":True,"path":VIDEO,
  "bytes":os.path.getsize(VIDEO),"sha256":sha,"ffprobe":meta,
  "frames_returned":len(frames)})
 report["status"]="video_created_pending_human_visual_review"
except Exception as e:
 report["status"]="failed"
 report["error"]=repr(e)
 report["traceback"]=traceback.format_exc()
 log("FAILED: "+repr(e)); log(report["traceback"])
finally:
 save()
 log("FINAL STATUS: "+report["status"])
