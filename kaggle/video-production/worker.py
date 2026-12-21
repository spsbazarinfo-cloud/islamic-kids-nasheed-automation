"""Automated six-scene worker: generate lyric-led stills, then animate them.

Requires an approved scene manifest and the approved family reference image.
Creates still PNGs, silent MP4 scene clips, and a machine-readable report.
"""
import os,json,time,hashlib,shutil,subprocess,traceback,urllib.request
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import quote
from PIL import Image
REPO="spsbazarinfo-cloud/islamic-kids-nasheed-automation"
REV=os.environ.get("SOURCE_REV","main")
BASE=f"https://raw.githubusercontent.com/{REPO}/{REV}/"
WORK=Path("/kaggle/working"); SRC=WORK/"scene-inputs"; OUT=WORK/"scene-output"
REPORT=OUT/"scene_generation_report.json"; IMAGE_MODEL="stabilityai/stable-diffusion-xl-base-1.0"
VIDEO_MODEL="stabilityai/stable-video-diffusion-img2vid-xt"
def run(a,timeout=900): return subprocess.run(a,check=True,text=True,capture_output=True,timeout=timeout)
def fetch(url,path,min_bytes=20000):
 r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"SPS-Nasheed-Worker/2.0"}),timeout=90)
 b=r.read()
 if len(b)<min_bytes: raise RuntimeError(f"Asset too small: {url}")
 path.write_bytes(b); return hashlib.sha256(b).hexdigest()
report={"status":"preflight","image_model":IMAGE_MODEL,"video_model":VIDEO_MODEL,"source_revision":REV,
        "started_utc":datetime.now(timezone.utc).isoformat(),"scenes":[],"image_generation_started":False,
        "video_generation_started":False}
def save(): OUT.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
try:
 SRC.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
 mp=SRC/"scene-manifest.json"; report["manifest_sha256"]=fetch(BASE+"assets/scenes/scene-manifest.json",mp)
 manifest=json.loads(mp.read_text(encoding="utf-8")); scenes=manifest.get("scenes",[])
 if manifest.get("approved") is not True or len(scenes)!=6: raise RuntimeError("Need an approved manifest with exactly six scenes.")
 if manifest.get("nasheed",{}).get("audio_approved") is not True: raise RuntimeError("Audio has not been approved; refusing GPU generation.")
 audio_duration=float(manifest.get("nasheed",{}).get("audio_duration_seconds",0))
 if not 30.0 <= audio_duration <= 50.0: raise RuntimeError(f"Approved audio duration must be 30–50 seconds; got {audio_duration:.2f}s.")
 for i,item in enumerate(scenes,1):
  if item.get("file")!=f"scene-{i:02d}.png" or not str(item.get("action","")).strip() or not str(item.get("lyric_anchor","")).strip():
   raise RuntimeError(f"Scene {i}: lyric anchor/action missing.")
 ref=SRC/"family-reference.png"
 report["reference_sha256"]=fetch(BASE+"assets/Refferance%20Pic.png",ref,100000)
 with Image.open(ref) as im: im.verify()
 with Image.open(ref) as im: reference=im.convert("RGB")
 report["reference"]={"file":"assets/Refferance Pic.png","width":reference.width,"height":reference.height}
 import torch
 if not torch.cuda.is_available(): raise RuntimeError("No CUDA GPU.")
 if shutil.disk_usage(WORK).free<12*1024**3: raise RuntimeError("Less than 12 GiB free disk.")
 report["gpu"]={"name":torch.cuda.get_device_name(0),"count":torch.cuda.device_count(),
                "vram_gib":round(torch.cuda.get_device_properties(0).total_memory/1024**3,2)}
 run(["python","-m","pip","install","--no-cache-dir","diffusers==0.36.0","transformers==4.57.3",
      "tokenizers==0.22.1","accelerate==1.12.0","safetensors>=0.4.4","imageio[ffmpeg]"],1800)
 import diffusers,transformers
 from diffusers import StableDiffusionXLPipeline,StableVideoDiffusionPipeline
 from diffusers.utils import export_to_video
 report["runtime"]={"torch":torch.__version__,"diffusers":diffusers.__version__,"transformers":transformers.__version__}
 hf_token=os.environ.get("HF_TOKEN")
 if not hf_token:
  try:
   from kaggle_secrets import UserSecretsClient
   hf_token=UserSecretsClient().get_secret("HF_TOKEN")
  except Exception: hf_token=None
 # Generate each still independently, conditioned on the approved family reference.
 report["image_generation_started"]=True; save()
 image_pipe=StableDiffusionXLPipeline.from_pretrained(IMAGE_MODEL,torch_dtype=torch.float16,
                 use_safetensors=True,variant="fp16",token=hf_token)
 image_pipe.enable_model_cpu_offload()
 image_pipe.load_ip_adapter("h94/IP-Adapter",subfolder="sdxl_models",
                 weight_name="ip-adapter-plus_sdxl_vit-h.safetensors",token=hf_token)
 image_pipe.set_ip_adapter_scale(0.45)
 negative=("text, letters, captions, watermark, logo, collage, contact sheet, blurry, low quality, "
           "deformed hands, extra fingers, duplicate people, face blending, inconsistent clothing")
 for i,item in enumerate(scenes,1):
  prompt=("Polished cinematic 3D animated South Asian Muslim family story, warm natural light, "
          "modest blue and cream clothing, believable environment. One coherent scene, one clear action. "
          f"Visual meaning: {item.get('visual_meaning','')}. Action: {item['action']}. "
          f"Lyrical context: {item['lyric_anchor']}. Preserve the identity and visual design from the reference image. "
          "Wide 16:9 composition, expressive natural faces, anatomically correct hands, no written text.")
  gen=torch.Generator(device="cpu").manual_seed(20261220+i)
  result=image_pipe(prompt=prompt,negative_prompt=negative,ip_adapter_image=reference,width=1024,height=576,
                    num_inference_steps=25,guidance_scale=6.0,generator=gen)
  still=SRC/f"scene-{i:02d}.png"; result.images[0].convert("RGB").save(still)
  with Image.open(still) as check:
   if check.size!=(1024,576): raise RuntimeError(f"Generated still {i} has wrong dimensions.")
  if still.stat().st_size<50000: raise RuntimeError(f"Generated still {i} is unexpectedly small.")
  report["scenes"].append({"file":still.name,"lyric_anchor":item["lyric_anchor"],
       "action":item["action"],"still_sha256":hashlib.sha256(still.read_bytes()).hexdigest(),
       "still_bytes":still.stat().st_size,"still_status":"generated_pending_human_visual_review"})
  save()
 del image_pipe
 if torch.cuda.is_available(): torch.cuda.empty_cache()
 # Free the large SDXL weights before loading SVD-XT on a limited Kaggle disk.
 cache=Path.home()/".cache/huggingface/hub"
 for model_cache in ("models--stabilityai--stable-diffusion-xl-base-1.0","models--h94--IP-Adapter"):
  shutil.rmtree(cache/model_cache,ignore_errors=True)
 report["image_generation_complete"]=True; save()
 # Animate the generated stills. SVD is image-conditioned; the storyboard/still carries lyric meaning.
 video_pipe=StableVideoDiffusionPipeline.from_pretrained(VIDEO_MODEL,torch_dtype=torch.float16,
                  variant="fp16",use_safetensors=True,token=hf_token)
 video_pipe.enable_model_cpu_offload()
 if hasattr(video_pipe.unet,"enable_forward_chunking"): video_pipe.unet.enable_forward_chunking()
 vae=getattr(video_pipe,"vae",None)
 if vae is not None:
  for m in ("enable_slicing","enable_tiling"):
   if hasattr(vae,m):
    try: getattr(vae,m)()
    except (NotImplementedError,AttributeError): pass
 report["video_generation_started"]=True; save(); started=time.time()
 for i in range(1,7):
  item=scenes[i-1]
  still=SRC/f"scene-{i:02d}.png"; image=Image.open(still).convert("RGB")
  gen=torch.Generator(device="cpu").manual_seed(20261230+i)
  frames=video_pipe(image,num_frames=25,decode_chunk_size=2,generator=gen,
                    motion_bucket_id=95,noise_aug_strength=0.035).frames[0]
  if len(frames)!=25: raise RuntimeError(f"Scene {i}: expected 25 frames.")
  raw=OUT/f"raw-{i:02d}.mp4"; dest=OUT/f"scene-{i:02d}.mp4"
  export_to_video(frames,str(raw),fps=7)
  # Fit every shot to its assigned audio interval rather than forcing six fixed 7-second shots.
  if item.get("start_seconds") is not None and item.get("end_seconds") is not None:
   target_duration=float(item["end_seconds"])-float(item["start_seconds"])
  else:
   target_duration=audio_duration/len(scenes)
  if not 1.0 <= target_duration <= 15.0: raise RuntimeError(f"Scene {i}: invalid target duration {target_duration:.2f}s.")
  pts_factor=target_duration/(25/7)
  vf=f"setpts={pts_factor:.8f}*PTS,minterpolate=fps=25:mi_mode=mci:mc_mode=obmc:me_mode=bidir"
  run(["ffmpeg","-y","-i",str(raw),"-vf",vf,
       "-an","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",
       "-movflags","+faststart",str(dest)],600)
  probe=json.loads(run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_type,width,height",
                        "-of","json",str(dest)]).stdout)
  vs=[s for s in probe.get("streams",[]) if s.get("codec_type")=="video"]
  dur=float(probe.get("format",{}).get("duration",0))
  if len(vs)!=1 or abs(dur-target_duration)>0.20: raise RuntimeError(f"Scene {i} output duration differs from assigned audio interval ({target_duration:.2f}s): {probe}")
  report["scenes"][i-1].update({"output":dest.name,"target_duration_seconds":round(target_duration,3),"duration_seconds":round(dur,3),
       "bytes":dest.stat().st_size,"ffprobe":probe,"clip_status":"created_pending_human_visual_review"})
  save()
 report["elapsed_seconds"]=round(time.time()-started,1)
 report["total_scene_seconds"]=round(sum(x["duration_seconds"] for x in report["scenes"]),2)
 total_scene_seconds=report["total_scene_seconds"]
 if abs(total_scene_seconds-audio_duration)>0.75: raise RuntimeError(f"Scene timeline ({total_scene_seconds:.2f}s) does not cover approved audio ({audio_duration:.2f}s).")
 report["audio_duration_seconds"]=audio_duration
 report["status"]="six_scene_stills_and_clips_created_pending_human_visual_review"
except Exception as e:
 report["status"]="failed"; report["error"]=repr(e); report["traceback"]=traceback.format_exc()
finally:
 save(); print("FINAL STATUS: "+report["status"],flush=True)
