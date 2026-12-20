#!/usr/bin/env python3
"""Validate a rendered nasheed Short before it can be marked ready.

Requires ffprobe (from FFmpeg). This checks the actual MP4 container, duration,
video stream, audio stream and vertical aspect ratio. It does not render media.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

MIN_SECONDS = 30.0
MAX_SECONDS = 50.0
TARGET_SECONDS = 42.0
TOLERANCE_SECONDS = 1.0
ASPECT_RATIO = 9 / 16
ASPECT_TOLERANCE = 0.025


def probe(path: Path) -> dict:
    command = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,format_name:stream=codec_type,codec_name,width,height",
        "-of", "json", str(path),
    ]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def validate(path: Path) -> list[str]:
    errors = []
    if not path.is_file() or path.stat().st_size == 0:
        return [f"MP4 not found or empty: {path}"]
    try:
        data = probe(path)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        return [f"ffprobe failed: {exc}"]

    fmt = data.get("format", {})
    try:
        duration = float(fmt.get("duration", 0))
    except (TypeError, ValueError):
        duration = 0.0
    if not MIN_SECONDS <= duration <= MAX_SECONDS:
        errors.append(f"Duration {duration:.3f}s outside allowed {MIN_SECONDS:.0f}–{MAX_SECONDS:.0f}s")
    if abs(duration - TARGET_SECONDS) > TOLERANCE_SECONDS:
        print(f"INFO: duration {duration:.2f}s; standard target {TARGET_SECONDS:.0f}s ± {TOLERANCE_SECONDS:.0f}s")

    streams = data.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    if not videos:
        errors.append("No video stream found")
    else:
        width, height = int(videos[0].get("width", 0)), int(videos[0].get("height", 0))
        if width <= 0 or height <= 0:
            errors.append("Invalid video dimensions")
        elif height <= width:
            errors.append(f"Expected vertical video, got {width}x{height}")
        elif abs((width / height) - ASPECT_RATIO) > ASPECT_TOLERANCE:
            errors.append(f"Expected 9:16 aspect ratio, got {width}x{height}")
    if not audios:
        errors.append("No audio stream found (nasheed audio is required)")
    if "mp4" not in str(fmt.get("format_name", "")):
        errors.append(f"Expected MP4 container, got {fmt.get('format_name', 'unknown')}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mp4", type=Path, help="Rendered MP4 to validate")
    args = parser.parse_args()
    errors = validate(args.mp4)
    if errors:
        for error in errors:
            print(f"REJECT: {error}", file=sys.stderr)
        print("VIDEO_ACCEPTANCE=FAIL", file=sys.stderr)
        return 1
    print("VIDEO_ACCEPTANCE=PASS")
    print(f"Validated: {args.mp4}")
    print("Duration: within 30–50 seconds; vertical video and audio streams present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
