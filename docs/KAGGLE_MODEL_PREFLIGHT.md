# Kaggle model preflight

The dedicated HeartMuLa preflight is a CPU-only runtime/storage diagnostic. It does not request a GPU, download model weights or generate audio.

## Current behavior

1. Open GitHub Actions and select HeartMuLa Kaggle preflight.
2. Run it manually only after checking that the existing Kaggle notebook is not QUEUED, RUNNING or CANCEL_REQUESTED.
3. The workflow submits a CPU-only diagnostic script to the existing private notebook identity.
4. Use the read-only Kaggle GPU session status check workflow to inspect the result and collect the report after the notebook reaches a terminal state.

The diagnostic reports system Python, PyTorch, CUDA and visible GPU/VRAM information; FP16/BF16 capability when CUDA is visible; FFmpeg availability; free space and filesystem device IDs; public Hugging Face checkpoint metadata sizes; isolated Python 3.10 creation; and NFS/FUSE capability. The NFS probe is diagnostic only and is not used by the current generation worker.

## Current generation worker storage strategy

The current guarded worker does not use NFS/FUSE. It requires at least 34 GiB free in /tmp, creates an isolated Python 3.10 environment, installs the pinned CUDA PyTorch stack, and downloads the official HeartMuLa/HeartCodec checkpoints to /tmp on the first successful run. It then publishes those checkpoints to the private Kaggle dataset spsbazar/heartmula-oss-3b-checkpoints. Later runs attach that dataset and reuse it from /kaggle/input.

The first run can take substantial time and depends on Kaggle GPU allocation, internet throughput and remaining private dataset quota. If any gate fails, the worker records a report and exits. Do not repeatedly retry a failed run without inspecting its report.

## Safety

- The preflight workflow is manual-only and has no push trigger.
- The preflight is not the production generation worker.
- The legacy generic GPU worker workflow is disabled.
- The generation workflow separately checks Kaggle status, credentials and duplicate sessions before submitting one GPU worker.
- Kaggle controls scheduling. A successful GitHub submission is not proof that a GPU was allocated or audio was generated.

See HEARTMULA_INTEGRATION.md and HEARTMULA_PRIVATE_CACHE_SETUP.md.
