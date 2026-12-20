"""Gated six-scene SVD-XT batch worker. Requires six clean, individually approved stills."""
import os,json,time,hashlib,shutil,subprocess,traceback,urllib.request
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
REPO="spsbazarinfo-cloud/islamic-kids-nasheed-automation"
REV=os.environ.get("SOURCE_REV","main")
BASE=f"https://raw.githubusercontent.com/{REPO}/{REV}/"
WORK=Path("/kaggle/working"); SRC=WORK/"scene-inputs"; OUT=WORK/"scene-output"
REPORT=OUT/"scene_generation_report.json"; MODEL="stabilityai/stable-video-diffusion-img2vid-xt"
def run(a,timeout=900): return subprocess.run(a,check=True,text=True,capture_output=True,timeout=timeout)
def fetch(url,path):
 r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"SPS-Nasheed-Worker/1.0"}),timeout=60)
 b=r.read()
 if len(b)<20000: raise RuntimeError(f"Asset too small: {url}")
 path.write_bytes(b); return hashlib.sha256(b).hexdigest()
report={"status":"preflight","model":MODEL,"source_revision":REV,"started_utc":datetime.now(timezone.utc).isoformat(),"scenes":[],"generation_started":False}
def save(): OUT.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
try:
 SRC.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
 mp=SRC/"scene-manifest.json"; report["manifest_sha256"]=fetch(BASE+"assets/scenes/scene-manifest.json",mp)
 manifest=json.loads(mp.read_text(encoding="utf-8")); scenes=manifest.get("scenes",[])
 if manifest.get("approved") is not True or len(scenes)!=6: raise RuntimeError("Need an approved manifest with exactly six scenes.")
 prepared=[]
 for i,item in enumerate(scenes,1):
  name=f"scene-{i:02d}.png"
  if item.get("file")!=name or item.get("approved") is not True or not str(item.get("action","")).strip(): raise RuntimeError(f"{name}: missing individual approval/action.")
  p=SRC/name; digest=fetch(BASE+"assets/scenes/"+name,p)
  with Image.open(p) as im:
   im.verify()
  with Image.open(p) as im:
   if im.width<768 or im.height<432 or not 1.6<=im.width/im.height<=2.0: raise RuntimeError(f"{name}: use a clean landscape still, minimum 768x432.")
   im=im.convert("RGB"); im.thumbnail((1024,576),Image.Resampling.LANCZOS)
   canvas=Image.new("RGB",(1024,576),(18,18,18)); canvas.paste(im,((1024-im.width)//2,(576-im.height)//2))
   clean=SRC/f"prepared-{i:02d}.png"; canvas.save(clean)
  prepared.append((i,clean)); report["scenes"].append({"file":name,"action":item["action"],"sha256":digest,"approved":True})
 report["status"]="references_validated"; save()
 import torch
 if not torch.cuda.is_available(): raise RuntimeError("No CUDA GPU.")
 if shutil.disk_usage(WORK).free<8*1024**3: raise RuntimeError("Less than 8 GiB free disk.")
 report["gpu"]={"name":torch.cuda.get_device_name(0),"count":torch.cuda.device_count(),"vram_gib":round(torch.cuda.get_device_properties(0).total_memory/1024**3,2)}
 run(["python","-m","pip","install","--no-cache-dir","diffusers==0.36.0","transformers==4.57.3","tokenizers==0.22.1","accelerate==1.12.0","safetensors>=0.4.4","imageio[ffmpeg]"],1800)
 from diffusers import StableVideoDiffusionPipeline
 from diffusers.utils import export_to_video
 import diffusers,transformers
 pipe=StableVideoDiffusionPipeline.from_pretrained(MODEL,torch_dtype=torch.float16,variant="fp16",use_safetensors=True)
 pipe.enable_model_cpu_offload()
 if hasattr(pipe.unet,"enable_forward_chunking"): pipe.unet.enable_forward_chunking()
 vae=getattr(pipe,"vae",None)
 for m in ("enable_slicing","enable_tiling"):
  if vae is not None and hasattr(vae,m):
   try: getattr(vae,m)()
   except (NotImplementedError,AttributeError): pass
 report["runtime"]={"torch":torch.__version__,"diffusers":diffusers.__version__,"transformers":transformers.__version__}
 report["generation_started"]=True; save(); start=time.time()
 for i,p in prepared:
  image=Image.open(p).convert("RGB"); gen=torch.Generator(device="cpu").manual_seed(20261220+i)
  frames=pipe(image,num_frames=25,decode_chunk_size=2,generator=gen,motion_bucket_id=110,noise_aug_strength=0.04).frames[0]
  if len(frames)!=25: raise RuntimeError(f"Scene {i}: expected 25 frames.")
  raw=OUT/f"raw-{i:02d}.mp4"; dest=OUT/f"scene-{i:02d}.mp4"; export_to_video(frames,str(raw),fps=7)
  run(["ffmpeg","-y","-i",str(raw),"-vf","setpts=2*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=obmc:me_mode=bidir","-an","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart",str(dest)],600)
  probe=json.loads(run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_type,width,height","-of","json",str(dest)]).stdout)
  vs=[s for s in probe.get("streams",[]) if s.get("codec_type")=="video"]; dur=float(probe.get("format",{}).get("duration",0))
  if len(vs)!=1 or not 6.5<=dur<=7.5: raise RuntimeError(f"Scene {i} output failed validation: {probe}")
  report["scenes"][i-1].update({"output":dest.name,"duration_seconds":round(dur,3),"bytes":dest.stat().st_size,"ffprobe":probe}); save()
 report["elapsed_seconds"]=round(time.time()-start,1); report["total_scene_seconds"]=round(sum(x["duration_seconds"] for x in report["scenes"]),2)
 report["status"]="six_scene_clips_created_pending_human_visual_review"
except Exception as e:
 report["status"]="failed"; report["error"]=repr(e); report["traceback"]=traceback.format_exc()
finally:
 save(); print("FINAL STATUS: "+report["status"],flush=True)
