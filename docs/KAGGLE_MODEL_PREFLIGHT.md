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
- A controlled NFS-first `hf-mount` test using pinned v0.15.0 Linux binaries and only the small public `HeartMuLa/HeartMuLaGen` repository. It reads up to three small JSON files, caps the cache at 128 MiB, verifies binary SHA-256 where supplied, and attempts to unmount afterward.
- Public Hugging Face metadata sizes for the selected HeartMuLa song, HeartCodec and shared config repositories. It reads metadata only; it does not download model weights.
- Installs the small uv environment manager and creates an isolated Python 3.10 virtual environment at /tmp/heartmula-py310, without replacing system Python or system PyTorch. The venv is kept outside `/kaggle/working` so it is not bundled into Kaggle notebook outputs.

## Safety boundaries

This audit does **not** install PyTorch, heartlib or model dependencies in the new environment. It does not download checkpoints, generate audio, create images or render video. The existing Python 3.13 + CUDA PyTorch remains untouched.

The 2026-12-11 report found 19.50 GiB free on `/kaggle/working`, while the three public repositories total about 20.86 GiB. `download_allowed` was therefore `false`; no weights or audio were downloaded/generated. Do not bypass this gate. The next investigation is a controlled NFS-first `hf-mount` test. Hugging Face documents NFS as the recommended backend for environments without `/dev/fuse`; public repositories do not require an HF account/token. The probe mounts only `HeartMuLa/HeartMuLaGen`, not the large song or codec checkpoints. A successful mount and JSON read proves only that Kaggle can use this mount path; it does not prove that HeartMuLa can stream large checkpoint shards or that random access is fast enough. A separate bounded checkpoint-loader test is required before any model load or audio generation. If it fails, retain the exact error and evaluate another storage/runtime route—not GitHub LFS and not a blind download.

## Next decision gates

1. Confirm isolated_python310.created = true.
2. Confirm both T4 devices pass FP16 and inspect their VRAM.
3. Confirm Hugging Face metadata was retrieved for all three repositories.
4. Check checkpoint_size_total_gib, download_allowed and disk_after_setup.
5. Check `mount_capability.nfs_mount_test.status`, `files_read`, `error` and `mountpoint_clean_after_test`. A successful metadata read is only a candidate until the actual checkpoint loader is tested.
6. If NFS works, separately test bounded reads of one checkpoint shard and measure latency/cache use; do not load the full model yet.
7. Only after storage, loader, Python 3.10 and GPU compatibility are established, prepare the pinned HeartMuLa installation and one Bengali acceptance sample.

See HEARTMULA_INTEGRATION.md for model selection, licensing and acceptance criteria.

## GPU session serialization

The HeartMuLa preflight and manual Kaggle worker share the repository-wide GitHub Actions concurrency group `kaggle-gpu-${{ github.repository }}` with `cancel-in-progress: false`. This queues competing jobs instead of cancelling an active Kaggle GPU run. The Google Sheets intake workflow currently performs validation only and does not request a GPU session.
