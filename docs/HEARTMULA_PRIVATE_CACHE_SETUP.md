# HeartMuLa private checkpoint cache setup

The generation workflow is manual-only. Do not launch it until the existing Kaggle kernel is no longer QUEUED or RUNNING.

## One-time credential dataset

The first run must publish the downloaded checkpoints as a private Kaggle Dataset. Kaggle's CLI credentials are not inherited by a notebook pushed through the API, so provide a separate private input dataset:

1. Open https://www.kaggle.com/settings and create a dedicated API token.
2. On your computer, create a folder named `kaggle-api-credentials`.
3. Inside it, create a plain-text file named exactly `access_token`. Paste only the API token into that file.
4. On Kaggle, create a Dataset owned by `spsbazar` with the exact URL slug `kaggle-api-credentials`. Upload the single `access_token` file so it appears at the Dataset root, and keep the Dataset **Private**.
5. Never upload this credential dataset to GitHub, make it public, or share it with collaborators. If the token is exposed, revoke it in Kaggle Settings and create a replacement.

The worker reads the token from the mounted private dataset, copies it to a temporary permission-restricted file, and uses it only to publish the checkpoint cache.

## First HeartMuLa run

1. In GitHub Actions, run **Kaggle GPU session status check**. This is read-only.
2. If the result is QUEUED, RUNNING or CANCEL_REQUESTED, do not submit another generation run. Recheck status later.
3. Once the old session is terminal, run **HeartMuLa Bengali acceptance generation** manually.
4. The generation workflow validates credentials and duplicate-session status, attaches the private cache if available, submits exactly one Kaggle worker, checks the immediate response, and exits. It does **not** wait in the Kaggle queue.
5. Use **Kaggle GPU session status check** to inspect progress. While the kernel is QUEUED or RUNNING, the workflow only records status and does not download outputs. Once the kernel reaches COMPLETE, ERROR or CANCELLED, it attempts to download the notebook outputs and stores them as a GitHub Actions artifact.
6. On the first successful setup, the worker downloads the three official checkpoints into `/tmp`, verifies the expected directory structure, publishes them as the private dataset `spsbazar/heartmula-oss-3b-checkpoints`, then generates the Bengali acceptance sample.
7. The generation workflow detects the private dataset on the next manual run and attaches it as an input. Later runs read the checkpoints from `/kaggle/input/heartmula-oss-3b-checkpoints` and skip all model downloads.

**Queue limitation:** Kaggle controls GPU scheduling. A kernel may remain QUEUED even when the submission workflow has succeeded. The system cannot force Kaggle to allocate a GPU. The revised workflow avoids wasting GitHub runner time on queue polling and prevents duplicate submissions while a session is QUEUED/RUNNING; it does not cancel a queued Kaggle job automatically.

## Storage and privacy

Kaggle currently documents a 200 GB per-dataset limit and a 200 GB total private-dataset quota. The estimated checkpoint set is about 20.86 GiB, so it fits within that published limit, subject to the account's remaining quota. The checkpoint dataset remains private. The model files are never committed to this GitHub repository.

The generated MP3 still requires human listening review for Bengali pronunciation, child-friendly vocal quality, nasheed suitability, and whether the result is genuinely vocal-only.
