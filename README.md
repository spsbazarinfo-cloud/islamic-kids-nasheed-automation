# Islamic Kids Nasheed Automation

An evolving automation project for SPS BAZAR's original Islamic children's nasheed stories.

## Current verified foundation

- [x] Public GitHub repository created
- [x] Owner-reported Kaggle session: 2 × Tesla T4, CUDA and FFmpeg available
- [x] GitHub Actions Kaggle API authentication passed (owner-confirmed)
- [x] GitHub-triggered Kaggle GPU + FFmpeg smoke test produced a playable MP4 (owner-confirmed)
- [x] Google Sheets Apps Script queue/intake scaffold added
- [x] Reference-based character and visual style notes added from the two owner-supplied published videos
- [x] Non-destructive Kaggle model preflight script added (FP16/BF16/VRAM/Python/FFmpeg checks; not yet run)
- [x] Monetization compliance gates documented (self-hosted ACE-Step held pending weight-license clarification; ACE Music website terms and separate API terms/model availability distinguished)
- [ ] Production audio/nasheed generation model selected and licensed
- [ ] Character identity workflow and image/video generation benchmarked on T4
- [ ] End-to-end production worker connected to Google Sheets
- [ ] First reviewed 30–60 second output completed

## Creative direction

- Vertical 9:16, target 30–60 seconds, Bengali by default.
- Original Islamic children's nasheed and family stories.
- Visual continuity based on the owner-supplied published references: recurring South Asian Muslim father, mother and young daughter; blue/navy family wardrobe cues; cinematic realistic 3D family storytelling.
- The supplied reference MP4s are intentionally not stored in this public repository.

## Repository layout

- `apps-script/Code.gs` — Google Sheets queue script.
- `assets/` — text-only character bible, visual guide, prompt template and audio brief.
- `kaggle/` — Kaggle GPU smoke-test worker and metadata.
- `.github/workflows/` — validation, Kaggle worker and Sheets intake workflows.
- `docs/` — setup, security and workflow notes.

## Important current limitation

The Google Sheets integration currently submits and validates job requests in GitHub Actions. It does **not** yet generate lyrics, vocals/nasheed audio, images, animation or a finished MP4. The Kaggle worker is still a smoke test. Production model choice and end-to-end generation must be completed and tested before claiming full automation.

See [Google Sheets setup](docs/GOOGLE_SHEETS_SETUP.md), [Kaggle setup](docs/KAGGLE_SETUP.md), [Security](docs/SECURITY.md), and [Monetization compliance](docs/MONETIZATION_COMPLIANCE.md).
