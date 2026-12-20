"""One-shot HeartMuLa Bengali acceptance run on Kaggle's two T4 GPUs.

All large checkpoints and the isolated Python 3.10 environment live under /tmp.
Only the generated MP3 and compact reports are written to /kaggle/working.
This is deliberately a single acceptance sample, not a batch generator.
"""
import hashlib
import json
import glob
import os
import shutil
import subprocess
import sys
import traceback
from datetime import datetime, timezone

OUT = "/kaggle/working"
TMP = "/tmp"
ENV_DIR = "/tmp/heartmula-py310"
REPO_DIR = "/tmp/heartlib"
CKPT_DIR = "/tmp/heartmula-ckpt"
CKPT_INPUT = "/kaggle/input/heartmula-oss-3b-checkpoints"
CACHE_DATASET_ID = "spsbazar/heartmula-oss-3b-checkpoints"
CREDENTIALS_INPUT = "/kaggle/input/kaggle-api-credentials/access_token.txt"
KAGGLE_ENV_DIR = "/tmp/kaggle-cli-py311"
LOG_PATH = os.path.join(OUT, "heartmula_acceptance_install.log")
REPORT_PATH = os.path.join(OUT, "heartmula_acceptance_report.json")
AUDIO_PATH = os.path.join(OUT, "heartmula_bengali_acceptance.mp3")
os.makedirs(OUT, exist_ok=True)

report = {
    "check": "heartmula_bengali_acceptance",
    "started_utc": datetime.now(timezone.utc).isoformat(),
    "status": "started",
    "model": {
        "song": "HeartMuLa/HeartMuLa-oss-3B-happy-new-year",
        "codec": "HeartMuLa/HeartCodec-oss-20260123",
        "shared": "HeartMuLa/HeartMuLaGen",
        "version": "3B"
    },
    "storage": {},
    "system_runtime": {},
    "isolated_runtime": {},
    "generation": {"attempted": False, "audio_generated": False},
    "notes": [
        "Single original Bengali acceptance sample only.",
        "Vocal-only/acapella tags are a request, not a guaranteed model constraint; human listening review is required.",
        "NFS/FUSE are not used. Models are downloaded to /tmp once, persisted in a private Kaggle Dataset, then reused from /kaggle/input on later runs."
    ]
}

def save_report():
    report["updated_utc"] = datetime.now(timezone.utc).isoformat()
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

def log(message):
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(str(message) + "\n")
    print(message, flush=True)

def checkpoint_ready(path):
    required = ["config.json", "gen_config.json", "tokenizer.json"]
    if not os.path.isdir(path) or not all(os.path.isfile(os.path.join(path, x)) for x in required):
        return False
    for folder in ["HeartMuLa-oss-3B", "HeartCodec-oss"]:
        full = os.path.join(path, folder)
        if not os.path.isdir(full) or not any(os.path.isfile(os.path.join(root, name))
                                              for root, _, files in os.walk(full) for name in files):
            return False
    return True


def run(cmd, *, env=None, cwd=None, timeout=None, label=None):
    log("\n===== " + (label or "COMMAND") + " =====")
    log("CMD: " + " ".join(map(str, cmd)))
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        p = subprocess.run(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT,
                           text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError((label or "command") + " failed with exit code " + str(p.returncode))
    return p

try:
    # Gate 1: GPU availability and enough real /tmp capacity.
    import torch as system_torch
    report["system_runtime"] = {
        "python": sys.version,
        "torch": system_torch.__version__,
        "cuda_available": system_torch.cuda.is_available(),
        "gpu_count": system_torch.cuda.device_count(),
        "gpus": []
    }
    if not system_torch.cuda.is_available() or system_torch.cuda.device_count() < 2:
        raise RuntimeError("Acceptance run requires two visible CUDA GPUs; refusing single-GPU fallback.")
    for i in range(system_torch.cuda.device_count()):
        props = system_torch.cuda.get_device_properties(i)
        report["system_runtime"]["gpus"].append({
            "index": i, "name": props.name,
            "vram_gib": round(props.total_memory / 1024**3, 2)
        })
    free = shutil.disk_usage(TMP).free
    report["storage"] = {
        "tmp_free_gib_before": round(free / 1024**3, 2),
        "required_headroom_gib": 34,
        "working_free_gib": round(shutil.disk_usage(OUT).free / 1024**3, 2)
    }
    if free < 34 * 1024**3:
        raise RuntimeError("Less than 34 GiB free in /tmp; refusing model download.")

    # Gate 2: isolated Python 3.10. Do not alter Kaggle's system Python/PyTorch.
    run([sys.executable, "-m", "pip", "install", "--quiet", "--no-cache-dir", "uv"],
        timeout=240, label="Install uv")
    run([sys.executable, "-m", "uv", "python", "install", "3.10"],
        timeout=600, label="Install isolated Python 3.10")
    if os.path.isdir(ENV_DIR):
        shutil.rmtree(ENV_DIR)
    run([sys.executable, "-m", "uv", "venv", "--python", "3.10", "--seed", ENV_DIR],
        timeout=240, label="Create isolated venv with pip")
    py = os.path.join(ENV_DIR, "bin", "python")
    run([py, "-m", "pip", "--version"], timeout=60,
        label="Verify isolated pip is available")
    pip_env = os.environ.copy()
    pip_env.update({
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "PIP_NO_CACHE_DIR": "1",
        "HF_HOME": "/tmp/hf-home",
        "HF_HUB_CACHE": "/tmp/hf-home/hub",
        "HF_XET_CACHE": "/tmp/hf-home/xet",
        "HF_HUB_DISABLE_TELEMETRY": "1"
    })
    report["isolated_runtime"]["python_path"] = py
    report["isolated_runtime"]["python_version"] = subprocess.check_output(
        [py, "--version"], text=True
    ).strip()

    # Gate 3: HeartMuLa's pinned stack. T4 supports FP16; BF16 is not assumed.
    run([py, "-m", "pip", "install", "--no-cache-dir",
         "torch==2.6.0+cu124", "torchaudio==2.6.0+cu124", "torchvision==0.21.0+cu124",
         "--index-url", "https://download.pytorch.org/whl/cu124"],
        env=pip_env, timeout=1800, label="Install CUDA PyTorch 2.6 stack")
    check = subprocess.check_output(
        [py, "-c",
         "import torch,json; print(json.dumps({'torch':torch.__version__,'cuda':torch.version.cuda,"
         "'available':torch.cuda.is_available(),'count':torch.cuda.device_count(),"
         "'gpus':[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],"
         "'fp16':[bool(torch.matmul(torch.ones((64,64),device=f'cuda:{i}',dtype=torch.float16),"
         "torch.ones((64,64),device=f'cuda:{i}',dtype=torch.float16)).shape==(64,64)) "
         "for i in range(torch.cuda.device_count())]}))"],
        text=True, env=pip_env, timeout=180)
    report["isolated_runtime"]["torch_gpu_check"] = json.loads(check.strip().splitlines()[-1])
    if not report["isolated_runtime"]["torch_gpu_check"]["available"] or report["isolated_runtime"]["torch_gpu_check"]["count"] < 2:
        raise RuntimeError("Isolated CUDA PyTorch cannot see both GPUs.")

    # Gate 4: install official HeartMuLa source and its pinned project dependencies.
    run(["git", "clone", "--depth", "1", "https://github.com/HeartMuLa/heartlib.git", REPO_DIR],
        env=pip_env, timeout=300, label="Clone official heartlib")
    run([py, "-m", "pip", "install", "--no-cache-dir", "-e", "."],
        cwd=REPO_DIR, env=pip_env, timeout=2400, label="Install heartlib and dependencies")

    # Gate 5: reuse the persistent private Kaggle Dataset when attached.
    if checkpoint_ready(CKPT_INPUT):
        CKPT_DIR = CKPT_INPUT
        report["storage"]["checkpoint_source"] = "private_kaggle_dataset"
        report["storage"]["checkpoint_dataset"] = CACHE_DATASET_ID
        log("Verified persistent checkpoint dataset; skipping all model downloads.")
    else:
        os.makedirs(CKPT_DIR, exist_ok=True)
        run([py, "-m", "pip", "install", "--no-cache-dir", "huggingface_hub[hf_transfer]"],
            env=pip_env, timeout=300, label="Install Hugging Face downloader")
        hf = os.path.join(ENV_DIR, "bin", "hf")
        run([hf, "download", "HeartMuLa/HeartMuLaGen", "--local-dir", CKPT_DIR],
            env=pip_env, timeout=1800, label="Download shared HeartMuLa config")
        run([hf, "download", "HeartMuLa/HeartMuLa-oss-3B-happy-new-year",
             "--local-dir", os.path.join(CKPT_DIR, "HeartMuLa-oss-3B")],
            env=pip_env, timeout=3600, label="Download HeartMuLa 3B checkpoint")
        run([hf, "download", "HeartMuLa/HeartCodec-oss-20260123",
             "--local-dir", os.path.join(CKPT_DIR, "HeartCodec-oss")],
            env=pip_env, timeout=2400, label="Download HeartCodec checkpoint")
        report["storage"]["checkpoint_source"] = "fresh_download_to_tmp"
        report["storage"]["tmp_free_gib_after_download"] = round(
            shutil.disk_usage(TMP).free / 1024**3, 2
        )

        # Persist weights once. The credential dataset is private and is mounted read-only.
        if not os.path.isfile(CREDENTIALS_INPUT):
            raise RuntimeError(
                "Private Kaggle credentials dataset is missing. Create spsbazar/kaggle-api-credentials "
                "with an access_token.txt file at its root, then rerun this workflow."
            )
        os.makedirs("/tmp/kaggle-config", exist_ok=True)
        shutil.copy2(CREDENTIALS_INPUT, "/tmp/kaggle-config/access_token")
        os.chmod("/tmp/kaggle-config/access_token", 0o600)
        kaggle_env = os.environ.copy()
        kaggle_env["KAGGLE_CONFIG_DIR"] = "/tmp/kaggle-config"
        run([sys.executable, "-m", "uv", "python", "install", "3.11"],
            timeout=600, label="Install isolated Python 3.11 for Kaggle dataset upload")
        run([sys.executable, "-m", "uv", "venv", "--python", "3.11", "--seed", KAGGLE_ENV_DIR],
            timeout=180, label="Create isolated Kaggle CLI environment")
        kaggle_cli = os.path.join(KAGGLE_ENV_DIR, "bin", "kaggle")
        run([os.path.join(KAGGLE_ENV_DIR, "bin", "python"), "-m", "pip",
             "install", "--no-cache-dir", "six", "kaggle>=1.8.0"],
            env=kaggle_env, timeout=600, label="Install Kaggle dataset uploader")
        metadata = {
            "title": "HeartMuLa OSS 3B Checkpoints",
            "id": CACHE_DATASET_ID,
            "licenses": [{"name": "Apache 2.0"}],
            "description": "Private cache of official HeartMuLa OSS 3B, HeartCodec and shared generation config."
        }
        with open(os.path.join(CKPT_DIR, "dataset-metadata.json"), "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        run([kaggle_cli, "datasets", "create", "-p", CKPT_DIR, "--dir-mode", "tar", "-q"],
            env=kaggle_env, timeout=5400, label="Upload private HeartMuLa checkpoint dataset")
        report["storage"]["checkpoint_persisted"] = True
        report["storage"]["checkpoint_dataset"] = CACHE_DATASET_ID

    # Gate 6: one short original Bengali sample. The model is split across the two T4s.
    lyrics_path = "/tmp/heartmula_acceptance_lyrics.txt"
    tags_path = "/tmp/heartmula_acceptance_tags.txt"
    lyrics = """[Intro]
বিসমিল্লাহ বলে শুরু করি

[Verse]
আল্লাহ তুমি দয়াময়
তোমার রহমত অফুরান
সত্য পথে চলতে শেখাও
ভরে দাও ঈমান

[Chorus]
আল্লাহর নামে ভালো কাজ
হাসিমুখে করি
মা-বাবাকে ভালোবেসে
সবার উপকার করি

[Outro]
আলহামদুলিল্লাহ"""
    tags = "acapella,children_nasheed,vocal_only,no_instruments,gentle_devotional,warm_clear_Bengali_vocals"
    with open(lyrics_path, "w", encoding="utf-8") as f:
        f.write(lyrics)
    with open(tags_path, "w", encoding="utf-8") as f:
        f.write(tags)
    report["generation"]["attempted"] = True
    report["generation"]["lyrics"] = lyrics
    report["generation"]["tags"] = tags
    report["generation"]["max_audio_length_ms"] = 30000
    run([py, os.path.join(REPO_DIR, "examples", "run_music_generation.py"),
         "--model_path=" + CKPT_DIR,
         "--version=3B",
         "--lyrics=" + lyrics_path,
         "--tags=" + tags_path,
         "--save_path=" + AUDIO_PATH,
         "--max_audio_length_ms=30000",
         "--mula_device=cuda:0",
         "--codec_device=cuda:1",
         "--mula_dtype=fp16",
         "--codec_dtype=fp32"],
        cwd=REPO_DIR, env=pip_env, timeout=2400, label="Generate one Bengali acceptance sample")

    if not os.path.isfile(AUDIO_PATH) or os.path.getsize(AUDIO_PATH) < 10_000:
        raise RuntimeError("Generation command returned but MP3 is missing or unexpectedly small.")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,size", "-of", "json", AUDIO_PATH],
                           capture_output=True, text=True, timeout=30)
    if probe.returncode != 0:
        raise RuntimeError("ffprobe could not validate generated MP3: " + probe.stderr[-1000:])
    audio_meta = json.loads(probe.stdout).get("format", {})
    digest = hashlib.sha256()
    with open(AUDIO_PATH, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    report["generation"].update({
        "audio_generated": True,
        "audio_path": AUDIO_PATH,
        "audio_bytes": os.path.getsize(AUDIO_PATH),
        "audio_sha256": digest.hexdigest(),
        "audio_duration_seconds": float(audio_meta.get("duration", 0)),
        "ffprobe": audio_meta
    })
    report["status"] = "audio_generated_pending_human_listening_review"
except Exception as exc:
    report["status"] = "failed"
    report["error"] = repr(exc)
    report["traceback"] = traceback.format_exc()
    log("FAILED: " + repr(exc))
    log(report["traceback"])
finally:
    # Remove temporary model weights, caches, venv and cloned source before the
    # Kaggle script exits. Keep only deliverables in /kaggle/working.
    cleanup_targets = [ENV_DIR, REPO_DIR, "/tmp/hf-home", KAGGLE_ENV_DIR, "/tmp/kaggle-config",
                       "/tmp/heartmula-acceptance_lyrics.txt",
                       "/tmp/heartmula_acceptance_lyrics.txt",
                       "/tmp/heartmula_acceptance_tags.txt"]
    if CKPT_DIR != CKPT_INPUT:
        cleanup_targets.append(CKPT_DIR)
    cleanup = []
    for target in cleanup_targets:
        try:
            if os.path.isdir(target):
                shutil.rmtree(target, ignore_errors=False)
            elif os.path.exists(target):
                os.remove(target)
            cleanup.append({"path": target, "removed": not os.path.exists(target)})
        except Exception as cleanup_exc:
            cleanup.append({"path": target, "removed": False, "error": repr(cleanup_exc)})
    report["cleanup"] = cleanup
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    report["storage"]["tmp_free_gib_after"] = round(shutil.disk_usage(TMP).free / 1024**3, 2)
    save_report()
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    print("HEARTMULA_ACCEPTANCE_STATUS=" + report["status"], flush=True)
    print("HEARTMULA_TEMP_CLEANUP_COMPLETE=" + str(all(x["removed"] for x in cleanup)), flush=True)

if report["status"] != "audio_generated_pending_human_listening_review":
    raise SystemExit(1)
