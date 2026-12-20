# SPS BAZAR — Islamic Kids Nasheed Shorts Automation

A staged automation project for original Bengali Islamic children's nasheeds and vertical story videos.

## Current verified state (20 December 2026)

- GitHub repository and source files are present.
- The approved family reference sheet is stored at `assets/Refferance Pic.png`; the asset README documents its use.
- The current generation workflow is manual-only, validates credentials and refuses duplicate active sessions.
- The legacy generic Kaggle GPU workflow is disabled to prevent bypassing the guarded generation path.
- A manual GitHub Actions FFmpeg renderer is now implemented; it assembles reviewed scene MP4 clips with the full nasheed audio, exports 1080×1920 at 30 fps and validates the result.
- No complete end-to-end Bengali nasheed MP4 has yet been generated and human-reviewed.
- A separate Kaggle video acceptance test previously generated a test clip; it is an experimental clip result, not proof of production-quality character-consistent scene generation.
- HeartMuLa audio acceptance generation has not yet been run to a listenable, reviewed MP3; audio test status is **PENDING**.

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

The first worker run needs at least 34 GiB free in `/tmp`, two visible CUDA GPUs, an isolated Python 3.10 environment and the pinned CUDA PyTorch/HeartMuLa stack. If a gate fails, the worker records a report and stops instead of continuing blindly. On first success, checkpoints are uploaded to a private Kaggle dataset for reuse.

## Creative direction

- Bengali by default; original lyrics and child-friendly Islamic/family lessons.
- Audio target: gentle, warm, clear vocal nasheed; a cappella/no-instruments is a requested style, not a guaranteed model control.
- Visual target: cinematic realistic 3D South Asian Muslim family storytelling, using `assets/Refferance Pic.png` as the approved visual anchor, warm light and mobile-safe framing.
- No imitation of existing nasheeds, melodies, singers or voice identities.

## Automation status

| Component | Current state |
|---|---|
| Google Sheets intake | Receives and validates job requests only |
| GitHub validation | Source/config validation; not media generation |
| Kaggle status check | Read-only status and completed-output retrieval |
| HeartMuLa worker | Implemented; audio acceptance test pending; Bengali sample not yet verified |
| Persistent model cache | Implemented in worker; first successful cache upload not yet verified |
| Lyrics generation | Not connected |
| Video acceptance test | Test clip generated in earlier Kaggle experiment; production scene pipeline not connected |
| FFmpeg rendering and final MP4 acceptance | Implemented; awaiting scene clips and first real render |
| End-to-end automatic production | Not ready; scene generation and transfer are not connected |

Google Sheets intake currently does **not** launch audio/video generation. Do not mark a job Completed until its final audio and MP4 exist, the duration is 30–50 seconds, and it passes human review.

## Audio, scene clips and final video architecture

Audio is generated as a separate complete MP3 by HeartMuLa. Visuals are planned as a sequence of individual silent scene MP4 clips (typically 5–6 clips for a 42-second Short: hook, situation, lesson/action, family response, positive result and musical resolution). Each scene is reviewed before animation/output approval. GitHub Actions then concatenates the reviewed clips and muxes the separate MP3 into the final 1080×1920, 30 fps MP4. The MP3 is not generated inside the renderer; the renderer only combines and validates the supplied assets. The detailed scene timings, reference-image rules, clip naming and artifact contract are in [Production video pipeline](docs/VIDEO_PIPELINE.md).

**Important current limitation:** the final renderer is ready, but the production scene-generation model/worker and its upload into the source artifact are not connected yet. The experimental 256×256 text-to-video worker is not suitable for production and does not preserve the family reference identity. No Kaggle GPU generation has been started for this change.

## Manual final rendering (new)

The **Render approved nasheed Short** workflow is a manually launched final-editing stage. Supply the GitHub Actions run ID that contains the source artifact, its artifact name, and a unique video ID. The source artifact must include:
- one complete MP3 file (30–50 seconds), and
- one or more reviewed `scene-*.mp4` clips whose combined duration covers the complete audio.

The renderer concatenates the scenes in filename order, scales/crops to 1080×1920, 30 fps, muxes the full audio, runs FFprobe acceptance checks, uploads a 30-day workflow artifact and creates a versioned GitHub Release backup. It does not loop scenes, invent missing visuals, shorten/pad the nasheed, or publish to social platforms. A render can pass technical checks and still require human review for story quality, lip/action continuity and character identity.

**Current limitation:** the existing Kaggle HeartMuLa output workflow retrieves an MP3, but the production scene-generation worker is not connected and does not yet provide the required reviewed scene MP4 clips. Therefore the new renderer is implemented but cannot produce a complete Short until those clips are supplied in the source artifact. Do not launch the render workflow against the current audio-only artifact expecting success.

## Main workflows

- [HeartMuLa Bengali acceptance generation](.github/workflows/heartmula-generation.yml)
- [Kaggle GPU session status check](.github/workflows/kaggle-status-check.yml)
- [HeartMuLa CPU-only preflight](.github/workflows/heartmula-preflight.yml)
- [Google Sheets intake](.github/workflows/sheet-job-intake.yml)
- [Render approved nasheed Short](.github/workflows/render-approved-short.yml)

See [Kaggle setup](docs/KAGGLE_SETUP.md), [HeartMuLa integration](docs/HEARTMULA_INTEGRATION.md), [private checkpoint cache setup](docs/HEARTMULA_PRIVATE_CACHE_SETUP.md), [Google Sheets setup](docs/GOOGLE_SHEETS_SETUP.md) and [security](docs/SECURITY.md).
