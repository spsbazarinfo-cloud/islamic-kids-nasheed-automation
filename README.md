# SPS BAZAR — Islamic Kids Nasheed Shorts Automation

A staged automation project for original Bengali Islamic children's nasheeds and vertical story videos.

## Current verified state (13 December 2026)

- GitHub repository and source files are present.
- GitHub Actions syntax/source validation passed on the previous revision.
- Kaggle API status check succeeded and reported the existing notebook as `CANCEL_ACKNOWLEDGED`.
- The current generation workflow is manual-only, validates credentials and refuses duplicate active sessions.
- A CPU-only HeartMuLa diagnostic workflow is manual-only.
- The legacy generic Kaggle GPU workflow is disabled to prevent bypassing the guarded generation path.
- The previous HeartMuLa submission remained QUEUED for about 90 minutes and did not execute the worker. It produced no audio.
- No HeartMuLa Bengali acceptance audio has yet been generated or human-reviewed.

**Important:** GitHub workflow validation is not proof of Kaggle execution. HeartMuLa Bengali pronunciation, T4 inference, vocal-only output and audio quality remain unverified. The complete video pipeline is not yet production-ready.

## Controlled first acceptance run

1. Confirm the Kaggle notebook is terminal using **Kaggle GPU session status check**.
2. Confirm the private credential dataset `spsbazar/kaggle-api-credentials` contains a root-level non-empty `access_token` file and remains private.
3. Run **HeartMuLa Bengali acceptance generation** once. The workflow checks the Kaggle API secret, validates the embedded credential token, checks for duplicate sessions, detects the optional private model cache and submits one GPU worker.
4. If Kaggle reports QUEUED, do not submit another job. Recheck status later.
5. Once COMPLETE, run the read-only status workflow to collect the output artifact.
6. Listen to the MP3 and review Bengali pronunciation, lyric accuracy, child-friendly vocal quality and unwanted instruments before approving the model.

The first worker run needs at least 34 GiB free in `/tmp`, two visible CUDA GPUs, an isolated Python 3.10 environment and the pinned CUDA PyTorch/HeartMuLa stack. If a gate fails, the worker records a report and stops instead of continuing blindly. On first success, checkpoints are uploaded to a private Kaggle dataset for reuse.

## Creative direction

- Vertical 9:16; 30–60 seconds per final short.
- Bengali by default; original lyrics and child-friendly Islamic/family lessons.
- Audio target: gentle, warm, clear vocal nasheed; a cappella/no-instruments is a requested style, not a guaranteed model control.
- Visual target: cinematic realistic 3D South Asian Muslim family storytelling, consistent characters, warm light and mobile-safe framing.
- No imitation of existing nasheeds, melodies, singers or voice identities.

## Automation status

| Component | Current state |
|---|---|
| Google Sheets intake | Receives and validates job requests only |
| GitHub validation | Source/config validation; not media generation |
| Kaggle status check | Read-only status and completed-output retrieval |
| HeartMuLa worker | Implemented; actual GPU execution and Bengali sample not yet verified |
| Persistent model cache | Implemented in worker; first successful cache upload not yet verified |
| Lyrics generation | Not connected |
| Image/scene generation | Not connected |
| Video rendering and final MP4 | Not connected |
| End-to-end automatic production | Not ready |

Google Sheets intake currently does **not** launch audio/video generation. Do not mark a job Completed until its final audio and MP4 exist and pass human review.

## Main workflows

- [HeartMuLa Bengali acceptance generation](.github/workflows/heartmula-generation.yml)
- [Kaggle GPU session status check](.github/workflows/kaggle-status-check.yml)
- [HeartMuLa CPU-only preflight](.github/workflows/heartmula-preflight.yml)
- [Google Sheets intake](.github/workflows/sheet-job-intake.yml)

See [Kaggle setup](docs/KAGGLE_SETUP.md), [HeartMuLa integration](docs/HEARTMULA_INTEGRATION.md), [private checkpoint cache setup](docs/HEARTMULA_PRIVATE_CACHE_SETUP.md), [Google Sheets setup](docs/GOOGLE_SHEETS_SETUP.md) and [security](docs/SECURITY.md).
