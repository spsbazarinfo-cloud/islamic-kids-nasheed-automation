# Islamic Kids Nasheed Automation

An evolving automation project for SPS BAZAR's original Islamic children's nasheed stories.

## Current verified foundation

- [x] Public GitHub repository created
- [x] Owner-reported Kaggle session: 2 × Tesla T4, CUDA and FFmpeg available
- [x] GitHub Actions Kaggle API authentication passed (owner-confirmed)
- [x] GitHub-triggered Kaggle GPU + FFmpeg smoke test produced a playable MP4 (owner-confirmed)
- [x] Google Sheets Apps Script queue/intake scaffold added
- [x] Reference-based character and visual style notes added from the two owner-supplied published videos
- [x] Non-destructive general Kaggle model preflight script added
- [x] HeartMuLa OSS 3B selected as the primary self-hosted nasheed model candidate; license and integration gates documented
- [x] Dedicated non-destructive Kaggle HeartMuLa preflight script and GitHub Actions workflow added
- [ ] HeartMuLa Bengali pronunciation / vocal-only acceptance sample reviewed
- [ ] HeartMuLa isolated Python 3.10 + CUDA environment verified on Kaggle T4
- [ ] Character identity workflow and image/video generation benchmarked on T4
- [ ] End-to-end production worker connected to Google Sheets
- [ ] First reviewed 30–60 second output completed

## Creative direction

- Vertical 9:16, target 30–60 seconds, Bengali by default.
- Original Islamic children's nasheed and family stories.
- Audio default: HeartMuLa OSS 3B, original Bengali lyrics, gentle child-friendly vocal direction, request a cappella / vocal-only / no instruments. This is a requested style, not a guaranteed model control; reject outputs that include unwanted accompaniment.
- Visual continuity based on the owner-supplied published references: recurring South Asian Muslim father, mother and young daughter; blue/navy family wardrobe cues; cinematic realistic 3D family storytelling.
- The supplied reference MP4s are intentionally not stored in this public repository.

## Repository layout

- `apps-script/Code.gs` — Google Sheets queue script.
- `assets/` — text-only character bible, visual guide, prompt template and audio brief.
- `kaggle/` — Kaggle GPU smoke-test worker, model preflight scripts and metadata.
- `.github/workflows/` — validation, Kaggle worker, HeartMuLa preflight and Sheets intake workflows.
- `docs/` — setup, security, model integration and monetization compliance notes.

## Important current limitation

The Google Sheets integration currently submits and validates job requests in GitHub Actions. It does **not** yet generate lyrics, vocals/nasheed audio, images, animation or a finished MP4. The Kaggle worker is still a smoke test; HeartMuLa has been selected as the primary audio model candidate, but its Bengali output and T4 inference have not yet been tested. Do not treat the project as production-ready until the acceptance run and end-to-end QA pass.

See [Google Sheets setup](docs/GOOGLE_SHEETS_SETUP.md), [Kaggle setup](docs/KAGGLE_SETUP.md), [HeartMuLa integration](docs/HEARTMULA_INTEGRATION.md), [Security](docs/SECURITY.md), and [Monetization compliance](docs/MONETIZATION_COMPLIANCE.md).
