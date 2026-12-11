# Production model evaluation — 2026-12-11

This document records a compatibility-first evaluation. No model is installed or marked production-ready until a real Kaggle T4 test succeeds.

## Audio candidate: ACE-Step 1.5 (provisional test candidate only)

Official sources:
- Project: https://github.com/ACE-Music/ACE-Step-1.5
- Installation guide: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/INSTALL.md
- GPU compatibility: https://github.com/ACE-Music/ace-step-skills/blob/main/skills/acestep-docs/guides/GPU_COMPATIBILITY.md
- License file: https://github.com/ACE-Music/ACE-Step-1.5/blob/main/LICENSE
- License clarification issue: https://github.com/ACE-Music/ACE-Step-1.5/issues/1392

### Why it is worth testing
- The official GPU guide puts 12–16 GB GPUs in Tier 5 and recommends a 2B DiT with a 1.7B LM (or smaller 0.6B LM) for this range.
- The reported Kaggle Tesla T4 has about 14.56 GB VRAM, so it falls in that memory tier, but this is not proof that the model will run reliably on T4.
- ACE-Step describes lyric-conditioned music generation and a Lyric2Vocal LoRA for pure-vocal samples. This makes it a candidate for testing original nasheed vocals, not a guaranteed vocal-only nasheed solution.
- The project's install guide currently specifies Python 3.11–3.12. The existing Kaggle kernel is Python 3.13.16, so the worker must create/use an isolated Python 3.11 or 3.12 environment rather than install into the system environment.
- ACE-Step says less-common languages may underperform in the older README; Bengali pronunciation and lyric alignment must be tested with native Bengali lyrics before selection.

### Important license caution
The repository code license file is MIT. A recent open issue asks the maintainers to clarify whether the released model weights are covered by that license and whether local generated music can be used commercially. Until the model-weight and output-use terms are confirmed from the official model card/maintainer, do not use ACE-Step outputs in monetized or commercial SPS BAZAR publishing. Code license alone is not sufficient evidence of model-weight/output rights.

### T4 test gate
A future isolated test should:
1. Create Python 3.11/3.12 environment in the Kaggle session.
2. Detect each GPU's model, compute capability, and free VRAM; run one GPU at a time (VRAM is not pooled).
3. Install the smallest compatible ACE-Step 1.5 configuration only after checking dependency compatibility.
4. Generate a short original Bengali lyric sample with a vocal-only / lyric2vocal configuration if supported by the selected release.
5. Record peak VRAM, generation time, errors, audio duration, lyric intelligibility, Bengali pronunciation, vocal-only compliance, and license/model revision.
6. Keep the model provisional unless audio is reviewed and licensing is cleared.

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
- Production audio generation: not yet installed or tested.
- Production image/character consistency: not yet installed or tested.
- Final 30–60 second MP4 generation: not yet implemented.
- Google Sheets integration: job intake only; it must not mark a request completed until media generation and review succeed.

## Decision
Proceed with an isolated, non-publishing T4 compatibility test only after resolving the ACE-Step model-weight/output licensing question. Keep the current smoke-test worker intact until a replacement worker passes end-to-end validation.
