"""Non-destructive T4/model compatibility preflight for Kaggle.

This script does NOT download model weights or generate audio/video.
It records the exact runtime constraints before a model install is attempted.
"""
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone

import torch

OUT = "/kaggle/working"
os.makedirs(OUT, exist_ok=True)

report = {
    "check": "model_preflight",
    "utc_time": datetime.now(timezone.utc).isoformat(),
    "python": platform.python_version(),
    "pytorch": torch.__version__,
    "cuda_runtime": torch.version.cuda,
    "cuda_available": torch.cuda.is_available(),
    "gpu_count": torch.cuda.device_count(),
    "gpus": [],
    "ffmpeg_available": shutil.which("ffmpeg") is not None,
    "notes": [
        "No model weights were downloaded.",
        "No audio/video was generated.",
        "A successful preflight is not proof that ACE-Step or an image model will fit."
    ],
}

if report["ffmpeg_available"]:
    p = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    report["ffmpeg_version"] = p.stdout.splitlines()[0] if p.stdout else "unknown"

if torch.cuda.is_available():
    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        item = {
            "index": i,
            "name": props.name,
            "compute_capability": f"{props.major}.{props.minor}",
            "total_vram_gib": round(props.total_memory / (1024**3), 2),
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

report["python_311_or_312"] = sys.version_info[:2] in ((3, 11), (3, 12))
report["status"] = "preflight_complete"
path = os.path.join(OUT, "model_preflight_report.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=False, indent=2))
print("MODEL_PREFLIGHT_COMPLETE")
