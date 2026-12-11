# Nasheed audio creative brief

## Target
- Original Islamic children's nasheed for a 30–60 second vertical story video.
- Bengali by default; English or bilingual only when specified in the job row.
- Lyrics should be simple, memorable, age-appropriate and centered on one positive Islamic/family lesson.
- Structure: short hook, 2–4 concise lyrical lines/sections, and a clear closing phrase; adapt to the selected duration.

## Primary generation model
- Primary self-hosted model candidate: HeartMuLa OSS 3B.
- Preferred upstream checkpoint: `HeartMuLa/HeartMuLa-oss-3B-happy-new-year`.
- Preferred codec checkpoint: `HeartMuLa/HeartCodec-oss-20260123`.
- Keep the model revision, license and component provenance with every audio asset.
- Do not use MuLaCover in monetized production; it has a separate non-commercial license.

## Vocal and nasheed direction
- Warm, clear, gentle, child-friendly vocal character; do not imitate a named singer or existing voice.
- Default request: a cappella, vocal-only, no instruments, gentle Islamic children's nasheed.
- Suggested style tags: `a cappella,vocal only,no instruments,nasheed,children's devotional song,gentle,warm,clear Bengali vocal`.
- These tags are prompts, not a guaranteed stem-isolation control. Human listening must reject outputs containing unwanted instruments or unclear vocals.
- Keep vocal intelligibility high and leave space for the story visuals.
- Align the scene timeline to lyric phrases and musical/emotional transitions.

## Bengali quality gate
- Bengali is the default content language, but the upstream model card does not explicitly list Bengali in its language metadata.
- Before production, review one short original Bengali acceptance sample for pronunciation, lyric accuracy, syllable timing and naturalness.
- Do not run repeated blind samples. Record the exact failure and only retry after a targeted correction is justified.

## Production safeguards
- Generate original lyrics and original melody; do not copy existing nasheed lyrics, melody, arrangement or voice identity.
- Confirm the chosen exact checkpoint and every auxiliary component license permits the intended commercial/channel use.
- Keep source audio and generated masters in private storage, not this public repository.
- Do not mark a job complete until the final audio and MP4 have been checked.
