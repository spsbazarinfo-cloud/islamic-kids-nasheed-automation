# Kaggle setup

## Previously confirmed runtime

The project owner previously reported a Kaggle session with CUDA available, two Tesla T4 GPUs and approximately 14.56 GiB reported per GPU. This is historical evidence, not a guarantee that the next Kaggle run will receive the same hardware. The two GPUs have separate VRAM; their memory is not pooled.

## Required credentials

Two separate credentials are intentionally used:

1. GitHub Actions secret named exactly KAGGLE_API_TOKEN. It lets GitHub Actions query Kaggle, submit the notebook and retrieve outputs.
2. Private Kaggle input dataset named spsbazar/kaggle-api-credentials, containing a non-empty root-level file named access_token. The worker uses this private token only to publish the model checkpoint cache dataset.

Never commit either token to this public repository, put it in a Sheet cell, or paste it into chat. Keep the credential dataset private. If a token is exposed, revoke and replace it.

## Guarded notebook workflow

Use only these active workflows:

- Kaggle GPU session status check — read-only; queries state and downloads outputs only after a terminal state.
- HeartMuLa Bengali acceptance generation — manual-only; validates notebook ID, credentials and duplicate-session state, then submits exactly one GPU worker.
- HeartMuLa Kaggle preflight — manual-only CPU diagnostic; does not generate audio or download checkpoints.

The older generic Kaggle GPU worker entry point is disabled because it bypassed the current safeguards.

## First controlled generation

1. Run the read-only status check. Do not submit if the notebook is QUEUED, RUNNING or CANCEL_REQUESTED.
2. Verify both credential arrangements above.
3. Run the HeartMuLa Bengali acceptance generation workflow once.
4. If Kaggle reports QUEUED, wait and use the status workflow later. Do not submit a second job.
5. When Kaggle reaches COMPLETE, use the status workflow to retrieve the MP3, JSON report and logs.
6. Listen to the sample and review Bengali pronunciation, lyric accuracy, vocal quality and unwanted instruments.

The first generation requires at least 34 GiB free in /tmp, two CUDA GPUs and an isolated Python 3.10/CUDA environment. On the first successful run, checkpoints are downloaded and published to the private cache dataset. Later runs reuse that dataset.

## Important limitations

- Kaggle controls GPU scheduling; GitHub cannot force a GPU allocation.
- A successful workflow validation or notebook submission does not prove that inference ran.
- The first Bengali acceptance sample has not yet been generated or approved.
- Google Sheets currently sends job requests to an intake/validation workflow only. It does not yet create lyrics, audio, images or final MP4s.

See HEARTMULA_INTEGRATION.md, KAGGLE_MODEL_PREFLIGHT.md and HEARTMULA_PRIVATE_CACHE_SETUP.md.
