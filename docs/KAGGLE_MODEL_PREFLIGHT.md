# Kaggle model preflight

This script is deliberately separate from `worker.py`, so the known-good GPU/FFmpeg smoke test remains unchanged.

## Run
Upload/run `model_preflight.py` in the existing Kaggle GPU notebook (or copy its contents into a temporary Kaggle script kernel). It writes:

- `/kaggle/working/model_preflight_report.json`

## What it checks
- Python version (ACE-Step 1.5's documented install path currently targets Python 3.11–3.12).
- PyTorch and CUDA runtime.
- Every visible GPU's name, compute capability and VRAM.
- Actual FP16 matrix multiplication.
- BF16 support and actual BF16 matrix multiplication when advertised.
- FFmpeg availability.

## What it does not do
It does not install packages, download model weights, create audio, create images, or render a video. A pass only establishes runtime facts; it does not prove that a particular model fits or that its license permits monetized publication.

## Current decision gates
1. Confirm the Kaggle runtime can provide an isolated Python 3.11/3.12 environment without breaking its preinstalled PyTorch.
2. Test FP16 on T4; do not assume BF16.
3. Resolve model-weight and generated-output commercial terms before using generated audio in monetized SPS BAZAR/channel videos.
4. Run short Bengali vocal-only audio and character-identity tests before building the full renderer.
