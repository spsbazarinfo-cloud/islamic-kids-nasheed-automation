"""Repository-level safety and readiness checks for the staged media pipeline."""
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"

def load_workflow(name):
    path = WORKFLOWS / name
    if not path.is_file():
        raise AssertionError(f"Missing workflow: {path}")
    data = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    if not isinstance(data, dict):
        raise AssertionError(f"Invalid YAML mapping: {name}")
    return data

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def main():
    generation = load_workflow("heartmula-generation.yml")
    status = load_workflow("kaggle-status-check.yml")
    preflight = load_workflow("heartmula-preflight.yml")
    legacy = load_workflow("kaggle-worker.yml")
    load_workflow("sheet-job-intake.yml")
    render_workflow = load_workflow("render-approved-short.yml")
    assemble_workflow = load_workflow("assemble-approved-nasheed.yml")
    video_workflow = load_workflow("kaggle-video-clip-test.yml")

    # No workflow that can submit a Kaggle kernel may start from a normal push.
    for name, workflow in (
        ("generation", generation),
        ("preflight", preflight),
        ("legacy worker", legacy),
    ):
        triggers = workflow.get("on", {})
        require(isinstance(triggers, dict), f"{name}: expected explicit workflow triggers")
        require("push" not in triggers and "pull_request" not in triggers,
                f"{name}: Kaggle workflow must not start from push/PR")

    require("workflow_dispatch" in generation.get("on", {}),
            "Generation must remain manually launched")
    require("workflow_dispatch" in status.get("on", {}),
            "Status check must remain manually launched")
    require("workflow_dispatch" in preflight.get("on", {}),
            "Preflight must remain manually launched")

    # Video acceptance may auto-submit only when its worker/reference inputs change.
    video_triggers = video_workflow.get("on", {})
    require(isinstance(video_triggers, dict) and "workflow_dispatch" in video_triggers,
            "Video acceptance must support manual launch")
    video_push = video_triggers.get("push", {})
    require(video_push.get("paths") == ["kaggle/video-test/**"],
            "Editing the video workflow alone must not trigger a GPU session")
    video_worker_text = (ROOT / "kaggle" / "video-test" / "worker.py").read_text(encoding="utf-8")
    require("hasattr(vae, \"enable_slicing\")" in video_worker_text,
            "SVD worker must feature-detect VAE slicing instead of calling an unsupported pipeline helper")
    require("hasattr(vae, \"enable_tiling\")" in video_worker_text,
            "SVD worker must feature-detect VAE tiling instead of calling an unsupported pipeline helper")
    require("pipe.enable_vae_slicing()" not in video_worker_text and
            "pipe.enable_vae_tiling()" not in video_worker_text,
            "SVD worker must not call unavailable VAE pipeline helpers unconditionally")

    video_text = (WORKFLOWS / "kaggle-video-clip-test.yml").read_text(encoding="utf-8")
    for needle in ("kaggle kernels push", "kaggle kernels status", "kaggle kernels output",
                   "100*60", "video_created_pending_human_visual_review",
                   "ffprobe", "720x1280", "actions/upload-artifact@v6",
                   "Kaggle worker ended in an error/cancelled state"):
        require(needle in video_text, f"Video acceptance collection/validation missing: {needle}")


    gen_text = (WORKFLOWS / "heartmula-generation.yml").read_text(encoding="utf-8")
    status_text = (WORKFLOWS / "kaggle-status-check.yml").read_text(encoding="utf-8")
    preflight_text = (WORKFLOWS / "heartmula-preflight.yml").read_text(encoding="utf-8")
    worker_text = (ROOT / "kaggle" / "worker" / "worker.py").read_text(encoding="utf-8")
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")

    for needle in ("kaggle kernels status", "QUEUED", "RUNNING",
                   "CANCEL_REQUESTED", "kaggle kernels push",
                   "kaggle-api-credentials", "KAGGLE_API_TOKEN"):
        require(needle in gen_text, f"Generation safety gate missing: {needle}")

    require("kaggle kernels push" not in status_text,
            "Read-only status workflow must never push a Kaggle kernel")
    require("kaggle kernels output" in status_text,
            "Status workflow must collect output after terminal status")
    require('no non-empty MP3 was retrieved' in status_text,
            "Status workflow must reject COMPLETE without a real audio file")
    require("push:" not in preflight_text,
            "Preflight must not have a push trigger")

    require(legacy.get("jobs", {}).get("deprecated", {}).get("if") == "${{ false }}",
            "Legacy generic worker must stay disabled")

    for needle in ("device_count() < 2", "free < 34 * 1024**3",
                   "uv", "3.10", "audio_generated_pending_human_listening_review",
                   "heartmula_bengali_acceptance.mp3", "heartmula-oss-3b-checkpoints"):
        require(needle in worker_text, f"Worker acceptance gate missing: {needle}")

    # Enforce the agreed 30–50 second Shorts policy in the checked-in config.
    config = yaml.safe_load((ROOT / "config" / "settings.example.yaml").read_text(encoding="utf-8"))
    video = config.get("video", {})
    require(video.get("type") == "islamic_nasheed_short", "Video type must be Islamic nasheed Short")
    require(video.get("min_duration_seconds") == 30, "Short minimum duration must be 30 seconds")
    require(video.get("target_duration_seconds") == 42, "Short target duration must be 42 seconds")
    require(video.get("max_duration_seconds") == 50, "Short maximum duration must be 50 seconds")
    require(video.get("reject_out_of_range_duration") is True,
            "Out-of-range final videos must be rejected")
    require(video.get("reference_image") == "assets/Refferance Pic.png",
            "Approved family reference image must be configured")

    intake_text = (WORKFLOWS / "sheet-job-intake.yml").read_text(encoding="utf-8")
    render_validator = (ROOT / "scripts" / "validate_rendered_short.py").read_text(encoding="utf-8")
    require("30 <= duration <= 50" in intake_text,
            "Google Sheets intake must accept only 30–50 second Shorts")
    for needle in ("ffprobe", "MIN_SECONDS = 30.0", "MAX_SECONDS = 50.0",
                   "No audio stream found", "VIDEO_ACCEPTANCE=PASS"):
        require(needle in render_validator,
                f"Rendered-video acceptance validator missing: {needle}")
    require("does not generate" in intake_text.lower(),
            "Google Sheets intake must not claim to generate media")
    require("not yet" in readme_text.lower() and "not ready" in readme_text.lower(),
            "README must disclose the unverified / incomplete production state")

    assemble_triggers = assemble_workflow.get("on", {})
    require(isinstance(assemble_triggers, dict) and "workflow_dispatch" in assemble_triggers,
            "End-to-end assembly must remain manually launched")
    require("push" not in assemble_triggers and "pull_request" not in assemble_triggers,
            "Assembly must not auto-run on repository changes")
    assemble_text = (WORKFLOWS / "assemble-approved-nasheed.yml").read_text(encoding="utf-8")
    for needle in ("audio_run_id", "scene_run_id", "audio_reviewed", "visuals_reviewed",
                   'AUDIO_REVIEWED" == "yes"', 'VISUALS_REVIEWED" == "yes"',
                   "scene_generation_report.json", "render_nasheed_short.py",
                   "validate_rendered_short.py", "gh release create",
                   "technical_validation_passed_pending_final_human_review"):
        require(needle in assemble_text, f"End-to-end assembly approval/validation requirement missing: {needle}")

    render_triggers = render_workflow.get("on", {})
    require(isinstance(render_triggers, dict) and "workflow_dispatch" in render_triggers,
            "Render workflow must be manually launched")
    require("push" not in render_triggers and "pull_request" not in render_triggers,
            "Render workflow must not auto-run on repository changes")
    render_text = (WORKFLOWS / "render-approved-short.yml").read_text(encoding="utf-8")
    renderer_text = (ROOT / "scripts" / "render_nasheed_short.py").read_text(encoding="utf-8")
    for needle in ("source_run_id", "artifact_name", "video_id", "gh run download",
                   "actions: read", "contents: write", "gh release create",
                   "No reviewed scene-*.mp4 clips found"):
        require(needle in render_text, f"Render workflow safety/backup requirement missing: {needle}")
    for needle in ("ffmpeg", "ffprobe", "1080, 1920, 30", "MIN_SECONDS = 30.0",
                   "MAX_SECONDS = 50.0", "will not loop or freeze frames",
                   "validate_rendered_short.py", "RENDER_ACCEPTANCE=FAIL"):
        require(needle in renderer_text, f"Renderer acceptance requirement missing: {needle}")

    print("SYSTEM_VALIDATION=PASS")
    print("Kaggle submission workflows are manual-only.")
    print("Legacy duplicate worker is disabled.")
    print("Status workflow is read-only and collects terminal outputs.")
    print("Nasheed Shorts duration policy: 30–50 seconds; 42-second target.")
    print("Sheets intake range and FFprobe rendered-video acceptance gate are present.")
    print("Approved family reference image is configured.")
    print("Manual FFmpeg renderer, MP4 validator and GitHub Release backup workflow are present.")
    print("Guarded assembly workflow joins separate audio/scene artifacts and requires explicit audio + visual review attestations.")
    print("Video acceptance waits for Kaggle, downloads MP4/report, validates with FFprobe, and preserves diagnostics.")
    print("Renderer requires both nasheed audio and reviewed scene MP4 clips; it never fabricates missing scenes.")
    print("End-to-end media pipeline remains gated pending real scene assets and human output review.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"SYSTEM_VALIDATION=FAIL: {exc}", file=sys.stderr)
        raise
