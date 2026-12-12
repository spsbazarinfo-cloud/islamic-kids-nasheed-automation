# HeartMuLa OSS 3B — primary nasheed model

**Decision (2026-12-11):** HeartMuLa OSS 3B is the project's primary self-hosted audio-generation candidate for original Bengali children's nasheeds. It replaces ACE-Step and paid music APIs as the planned default. It is not yet production-approved: Bengali intelligibility, vocal-only control, Kaggle compatibility and end-to-end output quality must pass the single controlled acceptance run described below.

## Exact model family and checkpoints

Use the upstream-recommended release:
- HeartMuLa song model: `HeartMuLa/HeartMuLa-oss-3B-happy-new-year`
- HeartCodec decoder: `HeartMuLa/HeartCodec-oss-20260123`
- HeartCodec encoder, only if a later workflow needs encoding/reference conditioning: `HeartMuLa/HeartCodec-oss-encoder`
- HeartMuLaGen shared config/tokenizer: `HeartMuLa/HeartMuLaGen`

Official implementation and instructions: https://github.com/HeartMuLa/heartlib
Official model card: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B
Recommended release announcement and checkpoint commands are in the upstream README.

## Rights and monetization

The upstream heartlib repository and the HeartMuLa/HeartCodec/HeartTranscriptor released weights are identified by the project as Apache 2.0. The upstream README records that the model and related released weights were updated to Apache 2.0 on 2026-01-20. Keep a copy of the exact LICENSE, model-card URL, checkpoint repository/revision, download date and file hashes in each production provenance manifest.

Do not use MuLaCover in monetized production: its separate official weights are CC BY-NC 4.0 / non-commercial. Do not assume every model in the HeartMuLa family has the same license.

Apache 2.0 permits commercial use of the covered code/weights, but it does not guarantee copyright protection, exclusivity, or YouTube monetization approval for generated audio. Use only original lyrics and prompts; do not imitate existing songs, nasheeds, singers or voice identities. Keep human review and YouTube's applicable AI disclosure.

## Language and nasheed limitations

The upstream README describes multilingual lyric-conditioned song generation and says it supports almost any language. However, the base Hugging Face model card's explicit language metadata lists Chinese, English, Japanese, Korean and Spanish (plus multilingual), not Bengali. Therefore Bengali support is **claimed broadly by the project but not specifically verified in the model metadata**. Bengali pronunciation, syllable timing, lyric fidelity and child-friendly vocal quality are acceptance gates, not assumptions.

HeartMuLa is a full-song generator with vocals. The published CLI documents lyric and style-tag conditioning but does not document a hard vocal-stem-only/no-instrument guarantee. Use tags such as `a cappella,vocal only,no instruments,nasheed,children's devotional song` as a request, then reject outputs that contain unwanted instruments. Do not claim strict vocal-only control until listening confirms it.

## Kaggle T4 deployment constraints

The upstream project recommends Python 3.10. The existing Kaggle notebook previously reported Python 3.13.16, so do not install heartlib directly into the known-good system environment. Build an isolated Python 3.10 environment and install a compatible CUDA-enabled PyTorch/heartlib stack there, or stop if a safe compatible environment cannot be established.

The existing two Tesla T4 GPUs are separate devices; their VRAM is not pooled. The upstream README recommends placing HeartMuLa and HeartCodec on separate GPUs using `--mula_device cuda:0 --codec_device cuda:1`. It documents BF16 as the default HeartMuLa dtype, but T4 should not be assumed to support BF16. The compatibility run must use a supported dtype (try FP16 only if the upstream code path supports it) and verify actual inference. If the model cannot fit or run reliably, stop rather than repeatedly retrying downloads or generation.

The full checkpoints are large (the base 3B repository listing is about 15.8 GB; the recommended release and codec are separate downloads), and the current Kaggle disk audit found insufficient free space for a full download. The next step is an NFS-first `hf-mount` compatibility probe against only the tiny public `HeartMuLaGen` config repository; no song/codec weights are read during this probe. Even if NFS works, the actual loader must be tested separately for large-shard streaming, random-access latency and cache growth before inference. Do not assume a mount alone makes the full model viable. Never commit model weights to this repository.

## One controlled acceptance run — no repeated blind tests

1. Run `kaggle/worker/heartmula_preflight.py` first. It must confirm GPU count, VRAM, dtype capability, free disk, Python, FFmpeg and NFS metadata mount.
2. If NFS metadata mounting succeeds, separately test a bounded checkpoint-shard read and measure cache/disk use; then test the actual pinned loader. Do not download all checkpoints first.
3. Only after Python 3.10 + CUDA PyTorch, storage, loader and VRAM are verified, generate one short (about 20–30 seconds) original Bengali sample. Prompt for a cappella/vocal-only nasheed; no copyrighted reference audio.
4. Save audio, generation log, checkpoint revisions, license/provenance manifest, peak VRAM and elapsed time.
5. Human reviewer checks Bengali pronunciation, exact lyric delivery, vocal quality, unwanted instruments, clipping and child-appropriateness.
6. If it fails, record the exact failure and stop. Do not run a batch of alternative seeds/models. Decide whether a single targeted correction is justified before any second generation.

A successful acceptance run makes HeartMuLa the production audio model. Until then it remains the primary candidate, not a verified production capability.
