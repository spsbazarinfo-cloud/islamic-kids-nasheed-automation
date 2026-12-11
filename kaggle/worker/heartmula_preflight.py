"""Non-destructive HeartMuLa readiness check for the Kaggle GPU worker.

This script does not install packages, download checkpoints, or generate audio.
It records the facts needed to decide whether one isolated HeartMuLa run is safe.
"""
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone

OUT = "/kaggle/working"
os.makedirs(OUT, exist_ok=True)

report = {
    "check": "heartmula_preflight",
    "utc_time": datetime.now(timezone.utc).isoformat(),
    "python": platform.python_version(),
    "python_recommended": sys.version_info[:2] == (3, 10),
    "pytorch": None,
    "cuda_runtime": None,
    "cuda_available": False,
    "gpu_count": 0,
    "gpus": [],
    "ffmpeg_available": shutil.which("ffmpeg") is not None,
    "disk": {},
    "model_downloaded": False,
    "audio_generated": False,
    "notes": [
        "No model weights were downloaded.",
        "No packages were installed.",
        "No audio was generated.",
        "HeartMuLa upstream recommends Python 3.10.",
        "Bengali lyric intelligibility and vocal-only compliance still require one human-reviewed acceptance sample."
    ],
}

try:
    import torch
    report["pytorch"] = torch.__version__
    report["cuda_runtime"] = torch.version.cuda
    report["cuda_available"] = torch.cuda.is_available()
    report["gpu_count"] = torch.cuda.device_count()
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            item = {
                "index": i,
                "name": props.name,
                "compute_capability": f"{props.major}.{props.minor}",
                "total_vram_gib": round(props.total_memory / (1024 ** 3), 2),
                "fp16_matmul": False,
                "bf16_supported": False,
                "bf16_matmul": False,
                "errors": [],
            }
            device = torch.device(f"cuda:{i}")
            try:
                a = torch.randn((256, 256), device=device, dtype=torch.float16)
                torch.matmul(a, a)
                torch.cuda.synchronize(i)
                item["fp16_matmul"] = True
            except Exception as exc:
                item["errors"].append("fp16: " + repr(exc))
            try:
                item["bf16_supported"] = bool(torch.cuda.is_bf16_supported())
                if item["bf16_supported"]:
                    a = torch.randn((256, 256), device=device, dtype=torch.bfloat16)
                    torch.matmul(a, a)
                    torch.cuda.synchronize(i)
                    item["bf16_matmul"] = True
            except Exception as exc:
                item["errors"].append("bf16: " + repr(exc))
            report["gpus"].append(item)
except Exception as exc:
    report["torch_error"] = repr(exc)

if report["ffmpeg_available"]:
    p = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    report["ffmpeg_version"] = p.stdout.splitlines()[0] if p.stdout else "unknown"

for path, key in [("/kaggle/working", "working"), ("/kaggle/temp", "temp")]:
    if os.path.exists(path):
        usage = shutil.disk_usage(path)
        report["disk"][key] = {
            "total_gib": round(usage.total / (1024 ** 3), 2),
            "free_gib": round(usage.free / (1024 ** 3), 2),
        }

report["status"] = "preflight_complete"
report_path = os.path.join(OUT, "heartmula_preflight_report.json")
with open(report_path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print(json.dumps(report, ensure_ascii=False, indent=2))
print("HEARTMULA_PREFLIGHT_COMPLETE")
