# Kaggle model preflight

The dedicated HeartMuLa preflight now performs a **safe runtime and storage audit**.

## What the current workflow does

Run the **HeartMuLa Kaggle preflight** GitHub Actions workflow against the existing private notebook:

- /kaggle/working/heartmula_preflight_report.json

It checks:
- System Python, PyTorch, CUDA and each GPU's VRAM.
- Actual FP16/BF16 matrix multiplication.
- FFmpeg availability.
- Free space and filesystem device IDs for `/`, `/tmp`, `/kaggle/working` and `/kaggle/temp`.
- Whether `/dev/fuse`, `fusermount` and `hf-mount` are available; this is only a capability probe and does not mount anything.
- Public Hugging Face metadata sizes for the selected HeartMuLa song, HeartCodec and shared config repositories. It reads metadata only; it does not download model weights.
- Installs the small uv environment manager and creates an isolated Python 3.10 virtual environment at /tmp/heartmula-py310, without replacing system Python or system PyTorch. The venv is kept outside `/kaggle/working` so it is not bundled into Kaggle notebook outputs.

## Safety boundaries

This audit does **not** install PyTorch, heartlib or model dependencies in the new environment. It does not download checkpoints, generate audio, create images or render video. The existing Python 3.13 + CUDA PyTorch remains untouched.

The 2026-12-11 report found 19.50 GiB free on `/kaggle/working`, while the three public repositories total about 20.86 GiB. `download_allowed` was therefore `false`; no weights or audio were downloaded/generated. Do not bypass this gate. The next investigation is whether Kaggle exposes a usable FUSE device so the public Hugging Face repositories can be mounted read-only and fetched lazily. Hugging Face documents `hf-mount` as a read-only repository mount that fetches file bytes on demand, but compatibility with Kaggle and HeartMuLa's checkpoint loader is not yet verified. If FUSE is unavailable or HeartMuLa requires full local files, the next safe route is a larger persistent model-storage/runtime environment—not GitHub LFS and not a blind download.

## Next decision gates

1. Confirm isolated_python310.created = true.
2. Confirm both T4 devices pass FP16 and inspect their VRAM.
3. Confirm Hugging Face metadata was retrieved for all three repositories.
4. Check checkpoint_size_total_gib, download_allowed and disk_after_setup.
5. Check `mount_capability.dev_fuse_exists`, `dev_fuse_accessible`, `fusermount3` and `hf_mount_binary`. A usable FUSE mount is only a candidate until tested with HeartMuLa's actual checkpoint loader.
6. Only after a safe disk/mount budget is established, prepare a separate, pinned Python 3.10 CUDA/HeartMuLa installation step.
7. Generate one short original Bengali acceptance sample and human-review lyric intelligibility and unwanted instruments.

See HEARTMULA_INTEGRATION.md for model selection, licensing and acceptance criteria.