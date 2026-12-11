# Kaggle model preflight

The project now has a dedicated HeartMuLa preflight. Keep it separate from `worker.py`, so the known-good GPU/FFmpeg smoke test remains unchanged.

## Recommended run
Use the **HeartMuLa Kaggle preflight** GitHub Actions workflow and the existing private notebook ID. It pushes `heartmula_preflight.py` and writes:

- `/kaggle/working/heartmula_preflight_report.json`

The workflow push replaces the notebook's current script code for that run. Save any notebook-only code elsewhere before dispatching.

## What it checks
- Whether the current Python runtime is the upstream-recommended Python 3.10.
- PyTorch and CUDA runtime.
- Every visible GPU's name, compute capability and VRAM.
- Actual FP16 matrix multiplication.
- BF16 support and actual BF16 matrix multiplication when advertised.
- FFmpeg availability and free disk space.

## What it does not do
It does not install packages, download model weights, create audio, create images, or render a video. A pass only establishes runtime facts; it does not prove that HeartMuLa fits or that Bengali vocals will be intelligible.

## HeartMuLa decision gates
1. The upstream heartlib project recommends Python 3.10; do not install it into the existing Python 3.13 system environment.
2. Confirm an isolated Python 3.10 + CUDA-enabled PyTorch environment can be created safely.
3. Do not assume BF16 on Tesla T4. Verify supported dtype in the actual inference path.
4. The two T4 GPUs have separate VRAM; the upstream CLI can place HeartMuLa and HeartCodec on separate devices.
5. Check free disk before downloading the separate large checkpoints.
6. Only after these checks pass, run one short original Bengali acceptance sample and human-review pronunciation and unwanted instruments.

See [HeartMuLa integration](HEARTMULA_INTEGRATION.md) for the pinned checkpoint plan and acceptance procedure.
