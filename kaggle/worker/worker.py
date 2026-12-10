"""Minimal Kaggle GPU worker smoke test.

This is an orchestration test, not the final AI video generator.
It verifies that a GitHub-triggered Kaggle kernel can access GPU + FFmpeg
and writes a tiny MP4 plus a JSON report to /kaggle/working.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

import torch

out_dir = "/kaggle/working"
os.makedirs(out_dir, exist_ok=True)
report = {
    "status": "started",
    "utc_time": datetime.now(timezone.utc).isoformat(),
    "python": sys.version,
    "pytorch": torch.__version__,
    "cuda_available": torch.cuda.is_available(),
    "gpu_count": torch.cuda.device_count(),
    "gpus": [],
}

if torch.cuda.is_available():
    for index in range(torch.cuda.device_count()):
        device = torch.device(f"cuda:{index}")
        a = torch.randn((512, 512), device=device)
        b = torch.randn((512, 512), device=device)
        result = torch.matmul(a, b)
        torch.cuda.synchronize(index)
        report["gpus"].append({
            "index": index,
            "name": torch.cuda.get_device_name(index),
            "test_shape": list(result.shape),
        })

ffmpeg = subprocess.run(
    ["ffmpeg", "-version"],
    capture_output=True,
    text=True,
    check=True,
)
report["ffmpeg"] = ffmpeg.stdout.splitlines()[0]

video_path = os.path.join(out_dir, "github_kaggle_smoke_test.mp4")
subprocess.run(
    [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=blue:s=360x640:r=24:d=2",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        video_path,
    ],
    check=True,
    capture_output=True,
)
report["video_path"] = video_path
report["video_bytes"] = os.path.getsize(video_path)
report["status"] = "success"

report_path = os.path.join(out_dir, "worker_report.json")
with open(report_path, "w", encoding="utf-8") as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)

print(json.dumps(report, ensure_ascii=False, indent=2))
print("WORKER_SMOKE_TEST_SUCCESS")
