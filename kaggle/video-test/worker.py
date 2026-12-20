"""Reference-conditioned Stable Video Diffusion XT acceptance test.

This is an isolated single-clip experiment, not a production batch worker.
Uses the approved SPS family reference sheet and emits a silent MP4 + JSON report.
"""
import os, json, shutil, subprocess, traceback, hashlib, time
from datetime import datetime, timezone
from PIL import Image, ImageFilter

OUT = "/kaggle/working"
ROOT = "/kaggle/input"
REFERENCE = "/kaggle/working/family_reference_input.png"
MODEL_ID = "stabilityai/stable-video-diffusion-img2vid-xt"
VIDEO = os.path.join(OUT, "svd_i2v_acceptance_clip_9x16.mp4")
RAW_VIDEO = os.path.join(OUT, "svd_i2v_native.mp4")
PREPARED = os.path.join(OUT, "svd_conditioning_frame.png")
REPORT = os.path.join(OUT, "svd_i2v_acceptance_report.json")
LOG = os.path.join(OUT, "svd_i2v_acceptance.log")

report = {
    "test": "reference_conditioned_image_to_video_acceptance",
    "model": MODEL_ID,
    "status": "started",
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "generation": {"attempted": False, "video_created": False},
    "spec": {
        "frames": 25, "fps": 7, "native_width": 1024, "native_height": 576,
        "portrait_export": "720x1280", "silent": True
    },
    "gpu": {}, "storage": {}, "reference": {}, "runtime": {}
}

def save_report():
    report["updated_utc"] = datetime.now(timezone.utc).isoformat()
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

def log(message):
    message = str(message)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(message + "\n")
    print(message, flush=True)

def run(cmd, timeout=600):
    return subprocess.run(cmd, check=True, timeout=timeout, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)

try:
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("No CUDA GPU is visible to Kaggle kernel.")
    props = torch.cuda.get_device_properties(0)
    report["gpu"] = {
        "name": torch.cuda.get_device_name(0),
        "count": torch.cuda.device_count(),
        "vram_gib": round(props.total_memory / 1024**3, 2)
    }
    report["storage"] = {
        "working_free_gib": round(shutil.disk_usage(OUT).free / 1024**3, 2)
    }
    if shutil.disk_usage(OUT).free < 8 * 1024**3:
        raise RuntimeError("Less than 8 GiB free in /kaggle/working; stopping safely.")

    # Kaggle kernel input mount includes the repository-bundled approved reference.
    candidates = [
        "/kaggle/input/islamic-kids-video-clip-test/family_reference.png",
        "/kaggle/input/family-reference/family_reference.png",
        os.path.join(os.path.dirname(__file__), "family_reference.png"),
        os.path.join(os.getcwd(), "family_reference.png"),
        os.path.join(OUT, "family_reference.png")
    ]
    source = next((p for p in candidates if os.path.isfile(p)), None)
    if not source:
        # Kaggle may expose pushed source files in a different working subfolder.
        for root in ("/kaggle/input", "/kaggle/working", os.getcwd()):
            if os.path.isdir(root):
                for current, _, files in os.walk(root):
                    if "family_reference.png" in files:
                        source = os.path.join(current, "family_reference.png")
                        break
            if source:
                break
    if not source:
        # Kaggle's script push uploads code_file, not sibling binary assets.
        # Fetch the approved, version-pinned reference from this public repository.
        import urllib.request
        reference_url = (
            "https://raw.githubusercontent.com/"
            "spsbazarinfo-cloud/islamic-kids-nasheed-automation/"
            "55a5280692a7a1f9b911bb86dd220120fb75bf1e/"
            "kaggle/video-test/family_reference.png"
        )
        downloaded_reference = os.path.join(OUT, "family_reference.png")
        request = urllib.request.Request(
            reference_url,
            headers={"User-Agent": "SPS-Islamic-Kids-Nasheed-Worker/1.0"}
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read()
        if len(payload) < 100_000:
            raise RuntimeError(
                f"Downloaded reference image is unexpectedly small: {len(payload)} bytes"
            )
        with open(downloaded_reference, "wb") as f:
            f.write(payload)
        # Verify the downloaded bytes decode as a real image before inference.
        with Image.open(downloaded_reference) as check:
            check.verify()
        source = downloaded_reference
        log(f"Downloaded approved reference image ({len(payload)} bytes) from pinned repository revision.")

    original = Image.open(source).convert("RGB")
    report["reference"] = {
        "source": os.path.basename(source),
        "width": original.width,
        "height": original.height,
        "sha256": hashlib.sha256(open(source, "rb").read()).hexdigest(),
        "conditioning_method": "full-sheet letterbox; no character crop"
    }

    # SVD-XT is trained around 1024x576 landscape frames. Preserve the entire
    # family sheet rather than cropping away family members. Portrait conversion
    # uses a blurred background so no part of the approved reference is discarded.
    canvas_size = (1024, 576)
    fitted = original.copy()
    fitted.thumbnail(canvas_size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", canvas_size, (30, 30, 30))
    canvas.paste(fitted, ((canvas_size[0] - fitted.width)//2,
                          (canvas_size[1] - fitted.height)//2))
    canvas.save(PREPARED, quality=95)
    report["reference"]["conditioning_size"] = list(canvas_size)
    report["reference"]["fitted_size"] = list(fitted.size)

    # Kaggle's base image already includes CUDA PyTorch; install only inference libs.
    run(["python", "-m", "pip", "install", "--no-cache-dir",
         "diffusers==0.36.0", "transformers==4.57.3", "tokenizers==0.22.1",
         "accelerate==1.12.0", "safetensors>=0.4.4", "imageio[ffmpeg]"],
        timeout=1800)

    import diffusers, transformers
    from diffusers import StableVideoDiffusionPipeline
    from diffusers.utils import export_to_video
    report["runtime"] = {
        "python": __import__("sys").version,
        "torch": torch.__version__,
        "diffusers": diffusers.__version__,
        "transformers": transformers.__version__
    }

    hf_token = os.environ.get("HF_TOKEN")
    if not hf_token:
        try:
            from kaggle_secrets import UserSecretsClient
            hf_token = UserSecretsClient().get_secret("HF_TOKEN")
        except Exception:
            hf_token = None

    started = time.time()
    pipe = StableVideoDiffusionPipeline.from_pretrained(
        MODEL_ID, torch_dtype=torch.float16, variant="fp16",
        use_safetensors=True, token=hf_token
    )
    # Keep the inference path compatible across Diffusers pipeline versions.
    # StableVideoDiffusionPipeline 0.36.0 does not expose the older
    # enable_vae_slicing()/enable_vae_tiling() pipeline helpers; the VAE
    # module may expose enable_slicing()/enable_tiling() instead.
    pipe.enable_model_cpu_offload()
    if hasattr(pipe.unet, "enable_forward_chunking"):
        pipe.unet.enable_forward_chunking()
        log("UNet forward chunking: enabled")
    else:
        log("UNet forward chunking: unavailable; continuing without it")

    vae = getattr(pipe, "vae", None)
    if vae is not None and hasattr(vae, "enable_slicing"):
        try:
            vae.enable_slicing()
            log("VAE slicing: enabled")
        except (NotImplementedError, AttributeError) as exc:
            log(f"VAE slicing: unsupported by {type(vae).__name__}; continuing without it ({exc})")
    else:
        log("VAE slicing: unavailable; continuing without it")
    if vae is not None and hasattr(vae, "enable_tiling"):
        try:
            vae.enable_tiling()
            log("VAE tiling: enabled")
        except (NotImplementedError, AttributeError) as exc:
            log(f"VAE tiling: unsupported by {type(vae).__name__}; continuing without it ({exc})")
    else:
        log("VAE tiling: unavailable; continuing without it")

    image = Image.open(PREPARED).convert("RGB")
    generator = torch.Generator(device="cpu").manual_seed(20261220)
    report["generation"]["attempted"] = True
    output = pipe(
        image,
        num_frames=25,
        decode_chunk_size=2,
        generator=generator,
        motion_bucket_id=127,
        noise_aug_strength=0.08
    )
    frames = output.frames[0]
    if not frames or len(frames) != 25:
        raise RuntimeError(f"Expected 25 frames, received {0 if not frames else len(frames)}.")
    export_to_video(frames, RAW_VIDEO, fps=7)

    # Portrait delivery: retain the complete landscape animation in the foreground
    # and fill the vertical canvas with a softened enlargement of the same frames.
    run([
        "ffmpeg", "-y", "-i", RAW_VIDEO, "-filter_complex",
        "[0:v]split[bg][fg];"
        "[bg]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=24:12[bg];"
        "[fg]scale=720:405:force_original_aspect_ratio=decrease[fg];"
        "[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]",
        "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "22", "-r", "25", "-movflags", "+faststart", VIDEO
    ], timeout=600)

    probe = run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,pix_fmt",
        "-of", "json", VIDEO
    ], timeout=60)
    meta = json.loads(probe.stdout)
    streams = meta.get("streams", [])
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video_streams) != 1 or audio_streams:
        raise RuntimeError("Output must contain exactly one silent video stream.")
    v = video_streams[0]
    if (v.get("width"), v.get("height")) != (720, 1280):
        raise RuntimeError(f"Unexpected output dimensions: {v.get('width')}x{v.get('height')}")
    if os.path.getsize(VIDEO) < 20000:
        raise RuntimeError("MP4 missing or unexpectedly small.")

    report["generation"].update({
        "video_created": True,
        "path": VIDEO,
        "bytes": os.path.getsize(VIDEO),
        "sha256": hashlib.sha256(open(VIDEO, "rb").read()).hexdigest(),
        "ffprobe": meta,
        "frames_returned": len(frames),
        "elapsed_seconds": round(time.time() - started, 1)
    })
    report["status"] = "video_created_pending_human_visual_review"
except Exception as exc:
    report["status"] = "failed"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()
    log("FAILED: " + repr(exc))
    log(report["traceback"])
finally:
    save_report()
    log("FINAL STATUS: " + report["status"])
