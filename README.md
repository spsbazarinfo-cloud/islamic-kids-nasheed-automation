# SPS BAZAR — Islamic Kids Nasheed Shorts Automation

A staged automation project for original Bengali Islamic children's nasheeds and vertical story videos.

## Current verified state (20 December 2026)

- GitHub repository and source files are present.
- The approved family reference sheet is stored at `assets/Refferance Pic.png`; the asset README documents its use.
- The current generation workflow is manual-only, validates credentials and refuses duplicate active sessions.
- The legacy generic Kaggle GPU workflow is disabled to prevent bypassing the guarded generation path.
- A manual GitHub Actions FFmpeg renderer is implemented; it validates every scene clip (single silent video stream, 1–15 seconds, minimum 256×256), assembles reviewed clips with the full nasheed audio, exports 1080×1920 at 30 fps and records scene source details.
- No complete end-to-end Bengali nasheed MP4 has yet been generated and human-reviewed.
- The production Kaggle scene worker now generates six separate lyric-led stills with SDXL + IP-Adapter using the approved family reference, then animates them with Stable Video Diffusion XT. The first full run has not yet been executed; T4 compatibility and visual quality remain unverified.
- HeartMuLa Bengali acceptance generation has produced a valid 30-second MP3; the user listened and judged it usable, with a note that vocal clarity could improve. This is an initial acceptance sample, not a final quality guarantee.

**Important:** GitHub workflow validation is not proof of Kaggle execution. HeartMuLa Bengali pronunciation, vocal quality, visual character consistency and final MP4 rendering remain unverified. The complete video pipeline is not yet production-ready.

## Fixed Short duration policy

- Minimum: **30 seconds**.
- Standard target: **40–45 seconds** (default target **42 seconds**).
- Maximum: **50 seconds**.
- Google Sheets intake accepts only 30–50 seconds (default 42 seconds when omitted).\n- Run `python scripts/validate_rendered_short.py path/to/final.mp4` after rendering; FFprobe checks MP4 container, 30–50 second duration, vertical 9:16 video and an audio stream. Out-of-range or malformed exports fail; do not silently trim a lyric or pad a video.\n- Track the first 10–15 published videos in `analytics/shorts-performance-template.csv`.
- Build the edit around the complete nasheed phrase and natural musical ending. Approximately five scenes of around eight seconds each is a planning guide, not a rigid rule.
- Keep vertical 9:16, 30 fps. Use a fast, clear opening and a gentle visual/musical resolution.
- These are the project's production settings, not a claim that one duration is universally best. Review retention and completion analytics after publishing and adjust only with evidence.

## Why 40–45 seconds?

YouTube currently permits square/vertical Shorts up to three minutes, but that is a platform maximum, not a recommended target. YouTube advises creators to focus on quality and learn from audience response rather than follow a fixed duration formula. Shorts over one minute with an active third-party Content ID claim can be blocked globally, which makes a sub-minute target prudent for music-led content. See [YouTube's three-minute Shorts policy](https://support.google.com/youtube/answer/15424877?hl=en) and [YouTube Shorts for Artists tips](https://services.google.com/fh/files/misc/shorts-for-artists.pdf).

For this project's requested 30–50 second range, 40–45 seconds gives enough room for a musical hook, one clear lesson, several visual beats and a satisfying ending without requiring filler. This is a testable starting hypothesis, not a guaranteed algorithm advantage. Compare the first 10–15 published Shorts using engaged views, stayed-to-watch, average view duration and audience-retention drop-offs.

## Controlled first acceptance run

1. Confirm the Kaggle notebook is terminal using **Kaggle GPU session status check**.
2. Confirm the private credential dataset `spsbazar/kaggle-api-credentials` contains a root-level non-empty `access_token` file and remains private.
3. Run **HeartMuLa Bengali acceptance generation** once. The workflow checks the Kaggle API secret, validates the embedded credential token, checks for duplicate sessions, detects the optional private model cache and submits one GPU worker.
4. If Kaggle reports QUEUED, do not submit another job. Recheck status later.
5. Once COMPLETE, run the read-only status workflow to collect the output artifact.
6. Listen to the MP3 and review Bengali pronunciation, lyric accuracy, child-friendly vocal quality and unwanted instruments before approving the model.

The initial acceptance run required at least 34 GiB free in `/tmp`, two visible CUDA GPUs, an isolated Python 3.10 environment and the pinned CUDA PyTorch/HeartMuLa stack. That run generated a valid MP3 and populated the private checkpoint dataset for reuse. Future runs still require GPU allocation and model loading.

## Creative direction

- Bengali by default; original lyrics and child-friendly Islamic/family lessons.
- Audio target: gentle, warm, clear vocal nasheed; a cappella/no-instruments is a requested style, not a guaranteed model control.
- Visual target: cinematic realistic 3D South Asian Muslim family storytelling, using `assets/Refferance Pic.png` as the approved visual anchor, warm light and mobile-safe framing.
- No imitation of existing nasheeds, melodies, singers or voice identities.

## Automation status

| Component | Current state |
|---|---|
| Google Sheets database | Expanded Apps Script schema: Nasheed Library, Platform Metadata, Output Library, Settings; approval gate and exact-lyrics SHA-256 duplicate check implemented |
| GitHub validation | Source/config validation; not media generation |
| Kaggle status check | Read-only status and completed-output retrieval |
| HeartMuLa worker | Acceptance MP3 generated and technically validated; user listening feedback: usable, clarity can improve |
| Persistent model cache | Implemented in worker; first successful cache upload not yet verified |
| Lyrics generation and approval | Approval-gated Sheets database foundation implemented; automatic lyrics generation/similarity review not connected |
| Video acceptance test | New SVD-XT image-to-video worker now uses the approved family reference; first Kaggle run and human review still pending |
| Scene technical validation + FFmpeg rendering and final MP4 acceptance | Implemented; validates silent clips before render; awaiting production scene clips and first real render |
| Daily two-nasheed automation | 08:00/20:00 Asia/Dhaka target documented; scheduler intentionally disabled until full pipeline and publishing tests pass |
| Telegram bot controls | Requirements documented: Create Now, Preview, Publish Now, Schedule, Regenerate, Cancel, Status and Retry; bot not yet connected |
| Auto-publishing | Target is automatic publishing of two daily completed nasheeds; platform OAuth/API integrations and duplicate-post protection are not yet connected |

Google Sheets currently sends approved nasheed requests to a validation-only GitHub intake workflow; it does **not** yet launch the production audio/video pipeline. The planned daily target is two nasheeds (08:00 and 20:00 Asia/Dhaka) with automatic publishing after successful validation once platform connections are enabled. Telegram Bot will also support manual Create Now, Publish Now, Schedule and Regenerate actions at any time. Scheduled triggers and auto-publishing remain disabled until full production acceptance and platform API tests. Do not mark a job Completed until audio, platform MP4s, metadata and publish receipts are recorded.

## Audio, scene clips and final video architecture

Audio is generated as a separate complete MP3 by HeartMuLa. Visuals are planned as a sequence of individual silent scene MP4 clips (typically 5–6 clips for a 42-second Short: hook, situation, lesson/action, family response, positive result and musical resolution). Each scene is reviewed before animation/output approval. GitHub Actions then concatenates the reviewed clips and muxes the separate MP3 into the final 1080×1920, 30 fps MP4. The MP3 is not generated inside the renderer; the renderer only combines and validates the supplied assets. The detailed scene timings, reference-image rules, clip naming and artifact contract are in [Production video pipeline](docs/VIDEO_PIPELINE.md). The target daily queue, approval gate, four platform metadata records and go-live checklist are in [Production automation architecture](docs/PRODUCTION_AUTOMATION_ARCHITECTURE.md).

**Important current limitation:** the final renderer has a stricter scene-input gate. The isolated video worker now tests Stable Video Diffusion XT image-to-video with the approved family reference, but the first run, output quality and Kaggle T4 compatibility remain unverified. SVD-XT produces only short clips and may distort faces; it is not approved for production yet. The worker is still a one-clip acceptance test, not the 5–6-scene production worker. No social platform publishing integration is connected.

## Manual final rendering (new)

The **Render approved nasheed Short** workflow is a manually launched final-editing stage. Supply the GitHub Actions run ID that contains the source artifact, its artifact name, and a unique video ID. The source artifact must include:
- one complete MP3 file (30–50 seconds), and
- one or more reviewed `scene-*.mp4` clips whose combined duration covers the complete audio.

The renderer concatenates the scenes in filename order, scales/crops to 1080×1920, 30 fps, muxes the full audio, runs FFprobe acceptance checks, uploads a 30-day workflow artifact and creates a versioned GitHub Release backup. It does not loop scenes, invent missing visuals, shorten/pad the nasheed, or publish to social platforms. A render can pass technical checks and still require human review for story quality, lip/action continuity and character identity.

**Current limitation:** the existing Kaggle HeartMuLa output workflow retrieves an MP3, but the production scene-generation worker is not connected and does not yet provide the required reviewed scene MP4 clips. Therefore the new renderer is implemented but cannot produce a complete Short until those clips are supplied in the source artifact. Do not launch the render workflow against the current audio-only artifact expecting success.

## Main workflows

- [HeartMuLa Bengali acceptance generation](.github/workflows/heartmula-generation.yml)
- [Kaggle GPU session status check](.github/workflows/kaggle-status-check.yml)
- [Kaggle family-reference image-to-video acceptance test](.github/workflows/kaggle-video-clip-test.yml)
- [Kaggle video-test output retrieval](.github/workflows/kaggle-video-status-check.yml)
- [HeartMuLa CPU-only preflight](.github/workflows/heartmula-preflight.yml)
- [Google Sheets intake](.github/workflows/sheet-job-intake.yml)
- [Render approved nasheed Short](.github/workflows/render-approved-short.yml)

See [Kaggle setup](docs/KAGGLE_SETUP.md), [HeartMuLa integration](docs/HEARTMULA_INTEGRATION.md), [private checkpoint cache setup](docs/HEARTMULA_PRIVATE_CACHE_SETUP.md), [Google Sheets setup](docs/GOOGLE_SHEETS_SETUP.md) and [security](docs/SECURITY.md).

**Production readiness notice:** The complete end-to-end production system is **not yet connected and not ready for daily automatic publishing**. The HeartMuLa sample is usable but still needs normal human listening approval for each generated track; production reference-conditioned scene generation, full MP4 acceptance, Telegram bot integration, social platform OAuth/API publishing, duplicate-post protection and Google Sheets status callbacks must pass before enabling the daily scheduler and automatic publishing.

## Six-scene worker (20 December 2026 update)

A separate six-scene SVD-XT batch worker and manual GitHub Actions workflow have been added under `kaggle/video-production/` and `.github/workflows/kaggle-scene-batch.yml`. It requires six separate, clean, individually approved still images in `assets/scenes/`; it explicitly rejects the family collage as a scene source. The worker creates six silent scene clips and a JSON report. The workflow checks the manifest and all six image files before any Kaggle GPU submission, prevents duplicate active sessions, waits for completion and stores the outputs as a GitHub artifact.

**This stage is intentionally gated and is not yet runnable:** `assets/scenes/scene-manifest.json` currently has `approved: false`, and the six PNG scene stills have not yet been added. Therefore the workflow will stop before submitting any GPU job. Do not mark the manifest approved until each real still has been added and visually reviewed. The separate single-clip acceptance test remains only a technical experiment, not production video proof.

Next acceptance sequence: add and review the six clean stills → approve the manifest → manually run the six-scene workflow → review all six clips → combine approved clips with the complete HeartMuLa audio using the existing renderer → human-review the final MP4. Daily scheduling, Telegram actions and platform publishing remain disabled.



## End-to-end assembly handoff (21 December 2026)

A new guarded workflow, `.github/workflows/assemble-approved-nasheed.yml`, connects the two independent production artifacts:
- HeartMuLa MP3 artifact from a successful audio generation run;
- six silent scene MP4s plus `scene_generation_report.json` from a successful six-scene Kaggle run.

The workflow requires the source run IDs and explicit `audio_reviewed=yes` and `visuals_reviewed=yes` confirmations. It rejects missing source files/reports, requires all six scene clips, renders the vertical 1080×1920 MP4 with the existing FFmpeg renderer, runs the 30–50 second MP4 acceptance validator, uploads a 90-day artifact and creates a versioned GitHub Release containing the MP4 and an audit report. The report records source run/artifact IDs and MP4 checksum.

This is an orchestration handoff, not proof of a completed production video. It has not yet been exercised with real paired audio/scene artifacts. The current first-nasheed manifest still has `approved:false` and `audio_approved:false`, so the scene worker remains blocked until those content approvals are deliberately updated. Daily triggers, Telegram controls and social publishing remain disabled.
