# Monetized-video rights and YouTube policy gate

**Project rule: every output intended for SPS BAZAR monetized YouTube publication must pass this checklist before rendering/export.** A model being called "open", "MIT", or "commercial-ready" is not enough by itself.

## 1. Audio model decision (checked 2026-12-11)

### Self-hosted ACE-Step 1.5: HOLD / do not use for monetized production yet
The Hugging Face model card currently labels ACE-Step 1.5 as MIT and says generated music may be used commercially. However, two public GitHub issues specifically ask the maintainers to clarify whether the MIT license covers all released model weights and whether self-hosted outputs may be commercially distributed. The issues are still open and have no substantive maintainer answer in the visible activity checked on 2026-12-11:
- https://github.com/ACE-Music/ACE-Step-1.5/issues/1392
- https://github.com/ACE-Music/ACE-Step-1.5/issues/1406

**Decision:** do not use self-hosted ACE-Step weights in the monetized production path until a definitive license file or written maintainer clarification resolves the weight/output scope. The model card's commercial-use statement is encouraging, but the unresolved weight-license questions make it a weaker compliance basis for this project.

### ACE Music official API: preferred candidate for a controlled pilot, subject to account/API checks
The official ACE Music API Terms state that API outputs generated using paid, trial or promotional API credits may be used commercially, subject to those API Terms and third-party rights. The API Terms also say the user retains input rights and owns output to the extent permitted by law. This is a clearer contractual route than self-hosting the weights.

Before production:
1. Confirm API access, current price/credit requirements and available generation model/version.
2. Store the API key only as a GitHub Actions secret (never in Sheets, repository files, logs, or prompts).
3. Keep original lyrics written for this project; do not submit copied lyrics, protected melodies, reference recordings, or artist voice prompts.
4. Save the API Terms version/date, task ID, model/version, generation date, credit type and output file hash with each job.
5. Review every generated Bengali lyric/vocal manually for pronunciation, intelligibility, unwanted words and similarity before release.
6. Re-check the API Terms before large-scale use; terms and service availability can change.

Official terms: https://acemusic.ai/api-terms/
API FAQ: https://acemusic.ai/api-docs/faq/

### Stability Audio 3.0: not a singing-nasheed replacement
Stability's Community License permits qualifying commercial use of listed Core Models below the USD $1M annual revenue threshold, with registration and other conditions. But Stability's own current documentation says Stable Audio 3.0 does not generate lyrics or intelligible singing. It may be useful later for instrumental ambience only if the owner explicitly approves an accompaniment policy; it cannot supply the required sung nasheed.

Official license: https://stability.ai/license
Commercial use FAQ: https://kb.stability.ai/knowledge-base/stable-audio-commerical-and-usage-licensing
Audio capability note: https://stability.ai/explainers/generative-audio-api-for-apps-what-music-software-platforms-can-ship

## 2. Visual model and character rights
- Use only models whose exact checkpoint, VAE, LoRA, face adapter and auxiliary component licenses are recorded and permit the intended use.
- Keep owner-provided reference videos/portraits private; never commit them to this public repository.
- Do not clone or imitate a real person's face/voice without permission.
- The recurring fictional family characters are a project visual continuity guide, not real-person identity claims.
- Store a model manifest for every generated asset: provider, model/checkpoint, version/revision, license URL, generation date, prompt ID and asset hash.
- Avoid using an adapter/LoRA if its own license or source provenance is unclear.

## 3. YouTube monetization safeguards
YouTube's channel monetization policy says content must be original/authentic and not mass-produced, generic or repetitive. It specifically flags interchangeable template videos, repetitive story outcomes, and AI content made from generic templates without original value.

Therefore the automation must not produce near-identical videos by swapping only names, colors or a few prompt words. Every job must have:
- A distinct original story premise and meaningful lesson.
- Newly written lyrics and a different hook/chorus structure where appropriate.
- A scene-by-scene storyboard with different actions, emotional beats and settings.
- Meaningful variation in pacing, framing, camera movement and sound design.
- Human review of story, lyric, final audio, visual continuity and final MP4.
- A record of the review and any corrections.

A recurring cast and recognizable channel style are allowed creative continuity; they must not become a repetitive story template.

## 4. AI disclosure
YouTube requires disclosure for AI-generated music and for realistic AI-generated scenes that did not actually happen. Disclosure by itself does not reduce monetization eligibility. For each upload, the job report must include a disclosure recommendation and reason. The uploader must set YouTube Studio's "AI use" field to Yes when the video contains AI-generated music or realistic synthetic scenes, as applicable.

## 5. Release gate
A job is not marked publish-ready unless all are true:
- Audio provider/model and exact commercial permission recorded.
- Lyrics and all inputs are original or cleared.
- Visual model and every adapter/component license recorded.
- Similarity/originality review passed.
- Human content and technical QA passed.
- AI disclosure recommendation recorded.
- Final MP4/audio and provenance manifest saved privately.

This is a practical rights and platform-compliance workflow, not a guarantee of copyright protection or YouTube monetization approval. Platform reviewers decide eligibility at channel/video level.
