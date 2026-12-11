# Kaggle model preflight

The dedicated HeartMuLa preflight now performs a **safe runtime and storage audit**.

## What the current workflow does

Run the **HeartMuLa Kaggle preflight** GitHub Actions workflow against the existing private notebook:

- /kaggle/working/heartmula_preflight_report.json

It checks:
- System Python, PyTorch, CUDA and each GPU's VRAM.
- Actual FP16/BF16 matrix multiplication.
- FFmpeg availability.
- Free space on Kaggle working/temp disks.
- Public Hugging Face metadata sizes for the selected HeartMuLa song, HeartCodec and shared config repositories. It reads metadata only; it does not download model weights.
- Installs the small uv environment manager and creates an isolated Python 3.10 virtual environment at /kaggle/working/heartmula-py310, without replacing system Python or system PyTorch.

## Safety boundaries

This audit does **not** install PyTorch, heartlib or model dependencies in the new environment. It does not download checkpoints, generate audio, create images or render video. The existing Python 3.13 + CUDA PyTorch remains untouched.

The report calculates whether checkpoint downloads appear to fit, with extra disk headroom. This is only a preliminary storage gate: the later Python 3.10 CUDA PyTorch installation and other dependencies also need space. Do not download weights unless the report explicitly permits it and the final dependency/storage budget is confirmed.

## Next decision gates

1. Confirm isolated_python310.created = true.
2. Confirm both T4 devices pass FP16 and inspect their VRAM.
3. Confirm Hugging Face metadata was retrieved for all three repositories.
4. Check checkpoint_size_total_gib, download_allowed and disk_after_setup.
5. Only after a safe disk budget is established, prepare a separate, pinned Python 3.10 CUDA/HeartMuLa installation step.
6. Generate one short original Bengali acceptance sample and human-review lyric intelligibility and unwanted instruments.

See HEARTMULA_INTEGRATION.md for model selection, licensing and acceptance criteria.