"""Safe HeartMuLa runtime and storage preflight for Kaggle.

Creates only an isolated Python 3.10 virtual environment. It does NOT install
PyTorch/heartlib, download model weights, or generate audio. The system Python
and its existing CUDA-enabled PyTorch remain untouched.
"""
import json
import os
import platform
import shutil
import subprocess
import sys
import traceback
import urllib.request
from datetime import datetime, timezone

OUT = "/kaggle/working"
VENV = "/tmp/heartmula-py310"  # Keep the venv out of Kaggle notebook output artifacts.
os.makedirs(OUT, exist_ok=True)

def _save_uncaught_exception(exc_type, exc_value, exc_tb):
    """Persist Python-level failures so Kaggle ERROR runs remain diagnosable."""
    rendered = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    try:
        with open(os.path.join(OUT, "heartmula_preflight_traceback.txt"), "w", encoding="utf-8") as f:
            f.write(rendered)
    finally:
        sys.__excepthook__(exc_type, exc_value, exc_tb)

sys.excepthook = _save_uncaught_exception

MODEL_REPOS = [
    "HeartMuLa/HeartMuLa-oss-3B-happy-new-year",
    "HeartMuLa/HeartCodec-oss-20260123",
    "HeartMuLa/HeartMuLaGen",
]

def gib(n):
    return round(n / (1024 ** 3), 2)

def disk_report(path):
    if not os.path.exists(path):
        return None
    u = shutil.disk_usage(path)
    return {"total_gib": gib(u.total), "free_gib": gib(u.free), "device_id": os.stat(path).st_dev}

def hf_repo_size(repo_id):
    """Read public Hugging Face metadata only; never fetch model files."""
    url = "https://huggingface.co/api/models/" + repo_id + "?blobs=true"
    req = urllib.request.Request(url, headers={"User-Agent": "SPSBazar-HeartMuLa-preflight/1.0"})
    with urllib.request.urlopen(req, timeout=25) as response:
        data = json.loads(response.read().decode("utf-8"))
    total = 0
    files = 0
    for item in data.get("siblings", []):
        size = item.get("size")
        if size is None:
            size = (item.get("lfs") or {}).get("size")
        if isinstance(size, int):
            total += size
            files += 1
    return {"repo_id": repo_id, "known_files": files, "total_gib": gib(total), "total_bytes": total}

report = {
    "check": "heartmula_runtime_storage_preflight",
    "utc_time": datetime.now(timezone.utc).isoformat(),
    "system_python": platform.python_version(),
    "system_python_unchanged": True,
    "system_torch": None,
    "cuda_available": False,
    "gpu_count": 0,
    "gpus": [],
    "ffmpeg_available": shutil.which("ffmpeg") is not None,
    "disk": {},
    "mount_capability": {
        "nfs_mount_test": {"attempted": False, "status": "not_started"},
        "dev_fuse_exists": os.path.exists("/dev/fuse"),
        "dev_fuse_accessible": os.access("/dev/fuse", os.R_OK | os.W_OK) if os.path.exists("/dev/fuse") else False,
        "fusermount3": shutil.which("fusermount3"),
        "fusermount": shutil.which("fusermount"),
        "mount_command": shutil.which("mount"),
        "hf_mount_binary": shutil.which("hf-mount"),
    },
    "isolated_python310": {"attempted": False, "created": False, "path": VENV},
    "checkpoint_repositories": [],
    "checkpoint_size_total_gib": None,
    "download_allowed": False,
    "model_downloaded": False,
    "audio_generated": False,
    "notes": [
        "Only the small uv installer and isolated Python 3.10 runtime/venv may be created.",
        "The isolated venv is stored under /tmp so Kaggle does not publish it as a notebook output artifact.",
        "FUSE mount prerequisites are reported for a possible lazy remote-model mount; no mount is attempted by this audit.",
        "No PyTorch/heartlib packages or model weights are installed or downloaded.",
        "System Python and system PyTorch are not replaced.",
        "Checkpoint sizes are metadata estimates from public Hugging Face repository listings.",
        "A later installation step must budget separately for Python 3.10 CUDA PyTorch and runtime dependencies."
    ],
}

try:
    import torch
    report["system_torch"] = torch.__version__
    report["cuda_available"] = torch.cuda.is_available()
    report["gpu_count"] = torch.cuda.device_count()
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            p = torch.cuda.get_device_properties(i)
            item = {
                "index": i, "name": p.name, "total_vram_gib": gib(p.total_memory),
                "fp16_matmul": False, "bf16_supported": False, "bf16_matmul": False,
                "errors": []
            }
            try:
                a = torch.randn((128, 128), device=f"cuda:{i}", dtype=torch.float16)
                torch.matmul(a, a)
                torch.cuda.synchronize(i)
                item["fp16_matmul"] = True
            except Exception as e:
                item["errors"].append("fp16: " + repr(e))
            try:
                item["bf16_supported"] = bool(torch.cuda.is_bf16_supported())
                if item["bf16_supported"]:
                    a = torch.randn((128, 128), device=f"cuda:{i}", dtype=torch.bfloat16)
                    torch.matmul(a, a)
                    torch.cuda.synchronize(i)
                    item["bf16_matmul"] = True
            except Exception as e:
                item["errors"].append("bf16: " + repr(e))
            report["gpus"].append(item)
except Exception as e:
    report["torch_error"] = repr(e)

for path, key in [("/", "root"), ("/tmp", "tmp"), ("/kaggle/working", "working"), ("/kaggle/temp", "temp")]:
    value = disk_report(path)
    if value:
        report["disk"][key] = value

if report["ffmpeg_available"]:
    try:
        p = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, timeout=10)
        report["ffmpeg_version"] = p.stdout.splitlines()[0] if p.stdout else "unknown"
    except Exception as e:
        report["ffmpeg_error"] = repr(e)

# Checkpoint metadata audit; no weights are downloaded.
for repo in MODEL_REPOS:
    try:
        report["checkpoint_repositories"].append(hf_repo_size(repo))
    except Exception as e:
        report["checkpoint_repositories"].append({"repo_id": repo, "error": repr(e)})

# Kaggle's script-kernel upload may not include auxiliary files. Treat the
# NFS helper as optional so a missing helper cannot abort the entire audit.
helper_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "heartmula_nfs_probe.py")
try:
    if not os.path.isfile(helper_path):
        raise FileNotFoundError("Kaggle upload did not include auxiliary file: " + helper_path)
    nfs_probe = subprocess.run(
        [sys.executable, helper_path], capture_output=True, text=True, timeout=300
    )
    marker = "HEARTMULA_NFS_PROBE_RESULT="
    if marker not in nfs_probe.stdout:
        raise RuntimeError(
            "NFS helper returned no result marker; exit=" + str(nfs_probe.returncode)
            + "; stderr=" + (nfs_probe.stderr or "")[-2000:]
        )
    report["mount_capability"]["nfs_mount_test"] = json.loads(
        nfs_probe.stdout.split(marker, 1)[1]
    )
except Exception as e:
    report["mount_capability"]["nfs_mount_test"] = {
        "attempted": True, "status": "failed", "error": repr(e)
    }

known_sizes = [x["total_bytes"] for x in report["checkpoint_repositories"] if "total_bytes" in x]
if len(known_sizes) == len(MODEL_REPOS):
    total = sum(known_sizes)
    report["checkpoint_size_total_gib"] = gib(total)
    free = report["disk"].get("working", {}).get("free_gib", 0)
    # Keep 35% headroom for download/cache, Python 3.10 CUDA stack and temp files.
    report["download_allowed"] = free >= gib(total) * 1.35 + 4.0

# Create Python 3.10 only when there is enough room for a small runtime.
free_gib = report["disk"].get("working", {}).get("free_gib", 0)
if free_gib >= 2.0:
    report["isolated_python310"]["attempted"] = True
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "uv"], check=True, timeout=240)
        uv = [sys.executable, "-m", "uv"]
        subprocess.run(uv + ["python", "install", "3.10"], check=True, timeout=300)
        subprocess.run(uv + ["venv", "--python", "3.10", VENV], check=True, timeout=120)
        py = os.path.join(VENV, "bin", "python")
        version = subprocess.run([py, "--version"], check=True, capture_output=True, text=True, timeout=20)
        report["isolated_python310"]["created"] = "3.10." in version.stdout
        report["isolated_python310"]["version"] = version.stdout.strip()
    except Exception as e:
        report["isolated_python310"]["error"] = repr(e)
else:
    report["isolated_python310"]["error"] = "Skipped: less than 2 GiB free disk."

report["disk_after_setup"] = {
    "root": disk_report("/"),
    "tmp": disk_report("/tmp"),
    "working": disk_report("/kaggle/working"),
    "temp": disk_report("/kaggle/temp"),
}
report["status"] = "runtime_audit_complete"
report_path = os.path.join(OUT, "heartmula_preflight_report.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=False, indent=2))
print("HEARTMULA_RUNTIME_AUDIT_COMPLETE")
