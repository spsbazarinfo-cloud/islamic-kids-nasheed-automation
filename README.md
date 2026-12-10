# Islamic Kids Nasheed Automation

An open-source starter project for a human-reviewed pipeline that prepares short-form Islamic kids' nasheed videos using Kaggle GPU notebooks, Python/FFmpeg, GitHub Actions, GitHub Releases, and (later) a Telegram control bot.

## Current stage

- [x] GitHub public repository created
- [x] Kaggle GPU smoke test completed by the owner (2 × Tesla T4, 14.56 GB reported per GPU)
- [x] Kaggle API token added to GitHub Actions secrets (reported by owner)
- [x] Kaggle API authentication workflow passed (confirmed by owner)
- [ ] GitHub Actions → Kaggle worker push/run smoke test passed
- [ ] Video generation model selected and benchmarked
- [ ] Google Sheets job queue and Telegram bot connected
- [ ] First reviewed video published as a GitHub Release

## Safety and workflow principles

1. GitHub Actions orchestrates jobs; it is not used to run large video-generation models.
2. Kaggle is an on-demand GPU execution environment, not an always-on server. Quotas and availability can change.
3. Keep reference photos, source audio, generated media, API keys, and personal data out of this public repository.
4. Require human review before publishing.
5. Create one GitHub Release per completed video. Do not delete a Release until another verified backup exists.

## Repository layout

- kaggle/ — GPU test and Kaggle notebook metadata example
- scripts/ — local environment checks and future orchestration code
- config/ — safe example configuration (no credentials)
- .github/workflows/ — repository validation workflow
- docs/ — setup and security notes

## Next steps

See docs/KAGGLE_SETUP.md and docs/SECURITY.md. Do not add secrets to committed files.

## Verify Kaggle connection

1. Open the repository Actions tab.
2. Select **Kaggle API authentication check**.
3. Click **Run workflow** on the `main` branch.
4. Open the run and confirm the **Verify Kaggle API authentication** step succeeds. The workflow uses the `KAGGLE_API_TOKEN` Actions secret and never prints it.
