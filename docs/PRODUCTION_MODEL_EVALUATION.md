# Production model evaluation — 2026-12-11

This document records the current compatibility-first model decisions. A model is not marked production-ready until the exact checkpoint, runtime, output quality and commercial-use basis pass review.

## Primary audio model: HeartMuLa OSS 3B

**Selected as the primary self-hosted nasheed model candidate.** It replaces ACE-Step as the planned default.

Official sources:
- Implementation and inference instructions: https://github.com/HeartMuLa/heartlib
- Base model card: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B
- Recommended checkpoint: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B-happy-new-year
- HeartCodec checkpoint: https://huggingface.co/HeartMuLa/HeartCodec-oss-20260123

Why selected:
- Generates full songs with vocals from supplied lyrics and style tags.
- The upstream project describes broad multilingual support.
- The upstream project recommends the OSS 3B happy-new-year checkpoint for lyrics controllability and music quality.
- The implementation and released HeartMuLa / HeartCodec weights are Apache 2.0 according to the upstream repository and model cards.
- Self-hosted inference avoids per-song API charges after the checkpoints are downloaded.

Important limitations:
- The base Hugging Face model card's explicit language metadata lists Chinese, English, Japanese, Korean and Spanish; it does not explicitly list Bengali. The upstream README says almost any language, but Bengali pronunciation and lyric fidelity remain unverified.
- The CLI exposes lyric and style tags, not a documented hard vocal-stem-only guarantee. A cappella / vocal-only / no-instruments tags are a request only. Human listening must reject unwanted instruments.
- The upstream project recommends Python 3.10. The existing Kaggle kernel previously reported Python 3.13.16, so do not install into the existing system environment.
- The upstream README defaults HeartMuLa to BF16. Tesla T4 must not be assumed to support BF16; verify FP16 and use only a dtype supported by the actual inference implementation.
- Two T4 devices do not pool VRAM. Upstream documents splitting the song model and codec across `cuda:0` and `cuda:1`.
- Checkpoint downloads are large and separate. Verify disk space before downloading.

### Rights decision
The upstream repository states that the HeartMuLa family code and released HeartMuLa, HeartCodec and HeartTranscriptor weights were updated to Apache 2.0 on 2026-01-20. Use only these specifically licensed components. MuLaCover is a separate non-commercial model and is excluded from monetized production. Preserve exact checkpoint revision, license URL, download date and hashes in provenance records. Apache 2.0 does not guarantee copyright protection or YouTube monetization approval.

### Single controlled acceptance gate
See [HeartMuLa integration](HEARTMULA_INTEGRATION.md). Run the non-destructive preflight first, then at most one short original Bengali acceptance sample after the isolated runtime and disk/GPU requirements pass. Do not run repeated blind generations.

## Visual candidate: ComfyUI + SD 1.5 + IP-Adapter FaceID Plus v2

Official sources:
- ComfyUI IPAdapter node repository: https://github.com/comfyorg/comfyui-ipadapter
- IP-Adapter FaceID model repository: https://huggingface.co/h94/IP-Adapter-FaceID

The official ComfyUI IPAdapter documentation lists SD 1.5 FaceID Plus v2 weights and its corresponding LoRA. This is a practical lower-VRAM still-image identity-conditioning candidate. It does not guarantee exact identity in every frame, and it is not itself a video generator.

### Visual test gate
- Use private, approved reference portraits only; never commit user reference images to this public repository.
- Generate a small contact sheet for the recurring father, mother, and daughter using the supplied channel references.
- Test each character separately across three settings, then test two-person/family compositions.
- Review identity drift, hijab/cap, clothing palette, hands, and facial expression before using the workflow in production.
- Build motion first with controlled camera movement/parallax and short image animation; do not assume a large text-to-video model will fit or preserve identity on T4.

## Current verified status
- Kaggle GitHub-triggered GPU/FFmpeg smoke test: owner-confirmed successful.
- HeartMuLa selected as primary audio model candidate; no production audio generation has yet been run.
- Dedicated non-destructive HeartMuLa preflight script and workflow added; preflight not yet run.
- Production image/character consistency: not yet installed or tested.
- Final 30–60 second MP4 generation: not yet implemented.
- Google Sheets integration: job intake only; it must not mark a request completed until media generation and review succeed.
