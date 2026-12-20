#!/usr/bin/env python3
"""Assemble approved scene clips and a complete nasheed track into a vertical Short.

Input directory must contain audio.mp3 (or --audio) and at least one scene MP4.
Scene clips are concatenated in filename order; the complete audio is never padded
or silently shortened. The assembled picture must cover the full audio duration.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

MIN_SECONDS = 30.0
MAX_SECONDS = 50.0
WIDTH, HEIGHT, FPS = 1080, 1920, 30


def command(args):
    return subprocess.run(args, capture_output=True, text=True)


def probe(path: Path) -> dict:
    result = command([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,format_name:stream=codec_type,codec_name,width,height,avg_frame_rate,pix_fmt",
        "-of", "json", str(path),
    ])
    if result.returncode:
        raise RuntimeError(f"ffprobe failed for {path}: {result.stderr[-1200:]}")
    return json.loads(result.stdout)


def duration(path: Path) -> float:
    data = probe(path)
    value = data.get("format", {}).get("duration")
    if value is None:
        raise RuntimeError(f"No media duration found: {path}")
    return float(value)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--audio", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=Path("final-short.mp4"))
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("ffmpeg and ffprobe must be installed.")
    root = args.input_dir.resolve()
    audio = (args.audio or root / "audio.mp3").resolve()
    output = args.output.resolve()
    if not root.is_dir():
        raise RuntimeError(f"Input directory not found: {root}")
    if not audio.is_file() or audio.stat().st_size < 10_000:
        raise RuntimeError(f"Missing/empty nasheed audio: {audio}")
    scenes = sorted(p for p in root.glob("scene-*.mp4") if p.is_file() and p.stat().st_size > 10_000)
    if not scenes:
        raise RuntimeError("No scene-*.mp4 files found. At least one reviewed scene clip is required.")
    if len(scenes) > 12:
        raise RuntimeError("Maximum 12 scene clips allowed per Short.")
    if output in scenes or output == audio:
        raise RuntimeError("Output path must not overwrite an input.")

    audio_duration = duration(audio)
    if not MIN_SECONDS <= audio_duration <= MAX_SECONDS:
        raise RuntimeError(f"Audio duration {audio_duration:.2f}s is outside {MIN_SECONDS:.0f}–{MAX_SECONDS:.0f}s.")
    scene_durations = []
    scene_reports = []
    for scene in scenes:
        media = probe(scene)
        streams = media.get("streams", [])
        video_streams = [s for s in streams if s.get("codec_type") == "video"]
        audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
        if len(video_streams) != 1:
            raise RuntimeError(
                f"{scene.name} must contain exactly one video stream; found {len(video_streams)}."
            )
        if audio_streams:
            raise RuntimeError(
                f"{scene.name} contains embedded audio. Scene clips must be silent; keep nasheed audio in audio.mp3."
            )
        scene_seconds = float(media.get("format", {}).get("duration", 0))
        if not 1.0 <= scene_seconds <= 15.0:
            raise RuntimeError(
                f"{scene.name} duration {scene_seconds:.2f}s is outside the allowed 1–15 second scene range."
            )
        video = video_streams[0]
        if int(video.get("width", 0)) < 256 or int(video.get("height", 0)) < 256:
            raise RuntimeError(
                f"{scene.name} resolution is too small ({video.get('width')}x{video.get('height')}); minimum is 256x256."
            )
        scene_durations.append(scene_seconds)
        scene_reports.append({
            "file": scene.name,
            "duration_seconds": round(scene_seconds, 3),
            "source_resolution": f"{video.get('width')}x{video.get('height')}",
            "source_codec": video.get("codec_name"),
            "source_fps": video.get("avg_frame_rate"),
            "source_pix_fmt": video.get("pix_fmt"),
            "silent": True,
        })
    total_scene_duration = sum(scene_durations)
    if total_scene_duration + 0.15 < audio_duration:
        raise RuntimeError(
            f"Scene clips total {total_scene_duration:.2f}s, shorter than audio "
            f"{audio_duration:.2f}s. Add/extend reviewed scenes; renderer will not loop or freeze frames."
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    inputs = []
    filters = []
    labels = []
    for i, scene in enumerate(scenes):
        inputs += ["-i", str(scene)]
        label = f"v{i}"
        labels.append(f"[{label}]")
        filters.append(
            f"[{i}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},fps={FPS},setsar=1,format=yuv420p[{label}]"
        )
    filters.append("".join(labels) + f"concat=n={len(scenes)}:v=1:a=0[vout]")
    graph = ";".join(filters)
    cmd = [
        "ffmpeg", "-hide_banner", "-y", *inputs, "-i", str(audio),
        "-filter_complex", graph, "-map", "[vout]", "-map", f"{len(scenes)}:a:0",
        "-t", f"{audio_duration:.3f}", "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-movflags", "+faststart", str(output),
    ]
    result = command(cmd)
    if result.returncode:
        raise RuntimeError("FFmpeg render failed: " + result.stderr[-5000:])

    final = probe(output)
    streams = final.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    sound = next((s for s in streams if s.get("codec_type") == "audio"), None)
    final_duration = float(final.get("format", {}).get("duration", 0))
    if not video or not sound:
        raise RuntimeError("Rendered MP4 is missing its video or audio stream.")
    if (int(video.get("width", 0)), int(video.get("height", 0))) != (WIDTH, HEIGHT):
        raise RuntimeError(f"Unexpected output dimensions: {video.get('width')}x{video.get('height')}")
    if abs(final_duration - audio_duration) > 0.35:
        raise RuntimeError(f"Rendered duration {final_duration:.2f}s differs from audio {audio_duration:.2f}s.")
    validator = Path(__file__).with_name("validate_rendered_short.py")
    checked = command([sys.executable, str(validator), str(output)])
    print(checked.stdout, end="")
    if checked.returncode:
        raise RuntimeError("Final MP4 acceptance validator rejected the render: " + checked.stderr)
    print(json.dumps({
        "render_status": "PASS",
        "output": str(output),
        "duration_seconds": round(final_duration, 3),
        "resolution": f"{WIDTH}x{HEIGHT}",
        "fps": FPS,
        "scene_count": len(scenes),
        "scene_files": [p.name for p in scenes],
        "scene_validation": scene_reports,
        "audio_file": audio.name,
        "bytes": output.stat().st_size,
    }, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RENDER_ACCEPTANCE=FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
