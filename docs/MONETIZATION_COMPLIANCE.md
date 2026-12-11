# Monetized-video rights and YouTube policy gate

**Project rule: every output intended for SPS BAZAR monetized YouTube publication must pass this checklist before rendering/export.** A model being called "open", "Apache", or "commercial-ready" is not enough by itself; record the exact checkpoint and all components used.

## 1. Primary audio model: HeartMuLa OSS 3B

**Project decision (2026-12-11):** HeartMuLa OSS 3B is the primary self-hosted nasheed model candidate.

Official sources:
- Implementation and license: https://github.com/HeartMuLa/heartlib
- Base model card: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B
- Recommended song checkpoint: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B-happy-new-year
- HeartCodec checkpoint: https://huggingface.co/HeartMuLa/HeartCodec-oss-20260123

The upstream heartlib project states that its repository and the released HeartMuLa, HeartCodec and HeartTranscriptor weights are Apache 2.0, and records that the license for the repo and related weights was updated on 2026-01-20. Apache 2.0 permits commercial use subject to its conditions. For each generation, preserve the exact model/checkpoint repository and revision, LICENSE URL/copy, download date, component list and file hashes in the private provenance manifest.

**Do not use MuLaCover for monetized production.** It is a separate model with a non-commercial license; do not infer that every model in the HeartMuLa family shares the same license.

Important quality limitations:
- The upstream README describes broad multilingual support, but the base model card's explicit language metadata lists Chinese, English, Japanese, Korean and Spanish, not Bengali. Bengali pronunciation and lyric fidelity must pass a human-reviewed acceptance sample.
- The model generates full songs with vocals. The published CLI does not document a hard vocal-only/no-instruments guarantee. A cappella/vocal-only tags are a request; reject audio with unwanted accompaniment.
- Apache 2.0 does not guarantee copyright protection, uniqueness, exclusivity or YouTube monetization approval.

## 2. Lyrics, prompts and audio content
- Use original lyrics, original story concepts and original prompts. Do not copy existing nasheed lyrics, melodies, arrangements or recordings.
- Do not request imitation of a named singer, public figure or existing recording/voice identity.
- Keep source audio and generated masters in private storage, not this public repository.
- Keep a record of human review: Bengali pronunciation, lyric accuracy, vocal quality, unwanted instruments, clipping and age-appropriateness.
- Record the exact model and checkpoint used for each output.

## 3. Visual model and character rights
- Use only models whose exact checkpoint, VAE, LoRA, face adapter and auxiliary component licenses are recorded and permit the intended use.
- Keep owner-provided reference videos/portraits private; never commit them to this public repository.
- Do not clone or imitate a real person's face/voice without permission.
- The recurring fictional family characters are a project visual continuity guide, not real-person identity claims.
- Store a model manifest for every generated asset: provider, model/checkpoint, version/revision, license URL, generation date, prompt ID and asset hash.
- Avoid using an adapter/LoRA if its own license or source provenance is unclear.

## 4. YouTube monetization safeguards
YouTube's channel monetization policy says content must be original/authentic and not mass-produced, generic or repetitive. It specifically flags interchangeable template videos, repetitive story outcomes, and AI content made from generic templates without original value.

Therefore the automation must not produce near-identical videos by swapping only names, colors or a few prompt words. Every job must have:
- A distinct original story premise and meaningful lesson.
- Newly written lyrics and a different hook/chorus structure where appropriate.
- A scene-by-scene storyboard with different actions, emotional beats and settings.
- Meaningful variation in pacing, framing, camera movement and sound design.
- Human review of story, lyric, final audio, visual continuity and final MP4.
- A record of the review and any corrections.

A recurring cast and recognizable channel style are allowed creative continuity; they must not become a repetitive story template.

## 5. AI disclosure
YouTube requires disclosure for AI-generated music and for realistic AI-generated scenes that did not actually happen. Disclosure by itself does not reduce monetization eligibility. For each upload, the job report must include a disclosure recommendation and reason. The uploader must set YouTube Studio's "AI use" field to Yes when the video contains AI-generated music or realistic synthetic scenes, as applicable.

## 6. Release gate
A job is not marked publish-ready unless all are true:
- Audio model, exact checkpoint/components and commercial permission are recorded.
- Lyrics and all inputs are original or cleared.
- Visual model and every adapter/component license recorded.
- Similarity/originality review passed.
- Human content and technical QA passed.
- AI disclosure recommendation recorded.
- Final MP4/audio and provenance manifest saved privately.

This is a practical rights and platform-compliance workflow, not a guarantee of copyright protection or YouTube monetization approval. Platform reviewers decide eligibility at channel/video level.
