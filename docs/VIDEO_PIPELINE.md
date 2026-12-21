# Production video pipeline contract

## Core principle: the nasheed drives the video

This is an **automated Bengali Islamic children's nasheed production system**, not a generic family-video generator. Each Short must be built around one original, approved nasheed. The topic, lesson, lyrics, vocal delivery, musical phrases, scene actions and ending must all tell the same story.

Do not reuse a fixed six-scene family-help story for every upload. The family characters are the channel's recurring visual identity; each nasheed gets its own storyboard derived from its approved topic and lyrics.

## End-to-end production order

1. **Topic and lesson:** select one age-appropriate Islamic/family learning topic and one clear takeaway. Avoid repeating recently used topics.
2. **Original Bengali lyrics:** create a complete, singable lyric with a memorable hook, simple child-friendly language, coherent rhyme/rhythm and a natural ending. Store the exact lyrics and SHA-256 in Nasheed Library. Check exact duplicates and, when available, semantic similarity. Never copy an existing nasheed, melody, singer or voice identity.
3. **Human lyric approval:** no audio or visuals are generated until the lyrics are approved.
4. **Complete nasheed audio:** HeartMuLa generates one standalone Bengali nasheed MP3 from the approved lyrics and style brief. Target 40–45 seconds (allowed 30–50 seconds). Validate file and duration, then listen for exact lyric fidelity, pronunciation, vocal clarity, musical quality, unwanted instruments and a clean ending. A technically valid MP3 is not automatically an approved nasheed.
5. **Audio timeline and storyboard:** measure the approved audio and map lyric phrases, vocal pauses and musical transitions to timestamped visual beats. Each scene must include its exact lyric anchor, meaning, start/end time, distinct action and continuity notes. Scene lengths follow the audio—not a fixed template.
6. **Scene stills:** create one clean still for each visual beat. Use the approved recurring family reference when supported, but choose characters, props, location and action to match the current nasheed topic. Do not force the same characters into every shot.
7. **Still approval:** check that every still accurately illustrates its lyric, is Islamic/family appropriate, has readable composition and preserves recurring character identity. Reject unrelated, repeated or generic scenes.
8. **Silent scene animation:** animate approved stills into separate silent MP4 clips. Each clip corresponds to its own audio time range. The current SVD-XT worker is an experimental still-to-video worker; it does not understand Bengali lyrics or prompts. It can only animate the approved still supplied to it. Therefore lyric relevance must be established in the storyboard and still before animation. Do not describe SVD-XT as a lyric-aware generator.
9. **Final edit and synchronization:** arrange clips in timestamp order, fit/crop to 1080×1920, 30 fps, and mux the complete approved MP3. Use scene boundaries and transitions that follow the musical phrases. Do not stretch, loop, freeze, trim lyrics or add unrelated filler. If the clips do not cover the audio, fail safely.
10. **Technical and human review:** validate duration (30–50 sec), vertical 9:16, MP4, audio/video streams and sync. Human review checks lyrics, pronunciation, lesson, scene relevance, character continuity, visual defects and natural musical ending.
11. **Backup and publish:** preserve each accepted revision in a GitHub Release. Publish only after the configured approval gate and platform-specific metadata checks.

## Scene planning contract

A 42-second Short may use around five or six visual beats, but scene count and timing must be derived from the actual song. Every scene plan must include:
- Nasheed ID and approved lyrics SHA-256;
- exact lyric phrase/anchor;
- audio start and end timestamps;
- the meaning that the visual should communicate;
- one distinct visible action;
- setting, cast and props selected for the topic;
- recurring-character reference and continuity notes;
- review/approval status.

The six-scene manifest under `assets/scenes/scene-manifest.json` is a gated starter storyboard. The Kaggle worker now creates the six still PNGs automatically from its lyric anchors/actions; manual scene-image creation and upload are no longer required. The manifest and audio must still be approved before GPU generation. A generic scene plan is not reusable as final content.

## Visual identity and clip rules

- Recurring cast: father, mother and young daughter; use only when relevant to the lyric.
- Style: polished, family-friendly 3D South Asian Muslim storytelling; warm natural light; modest blue/cream palette.
- One main action per clip; stable camera and readable body language.
- Reuse the approved reference sheet for recurring characters when supported. A text-only or non-conditioned model cannot guarantee exact face identity.
- No generated text, captions, logos, watermarks, random lettering or unrelated stock footage.
- Scene clips are silent; the complete approved nasheed is added once at final render.
- Every clip must be inspected for face drift, malformed hands, flicker, duplicate limbs, inconsistent clothing and lyric mismatch.
- The final renderer's technical scene gate (one video stream, no embedded audio, 1–15 seconds, minimum 256×256) is only a file check, not visual approval.

## Artifact contract

The source artifact for the final renderer must contain:
- exactly one approved complete `audio.mp3`;
- approved silent scene clips named `scene-01.mp4`, `scene-02.mp4`, etc.;
- a `scene-plan.json` with lyric anchors and audio time ranges;
- a `review-report.json` recording audio, lyric and visual approvals.

The scene clips together must cover the entire audio duration. The renderer must not silently loop clips, freeze frames, synthesize missing scenes, trim the audio or pad the video. Missing scenes or invalid duration must fail safely.

## Current implementation status

- HeartMuLa Bengali acceptance audio: a valid 30-second MP3 was generated and listened to; user feedback was usable, with vocal clarity still improvable. This is not proof that every new lyric will sing accurately.
- Lyrics database and approval foundation: implemented in Google Sheets; automatic lyric writing/similarity review is not fully connected.
- FFmpeg render/mux and final MP4 technical validator: implemented; first full production nasheed MP4 has not yet been human-reviewed.
- Automated scene worker: generates six separate lyric-led stills with SDXL + IP-Adapter from the approved family reference, then animates them with SVD-XT. First full Kaggle run, T4 compatibility, model access and visual quality remain unverified.
- Scene still generation and SVD-XT animation are now connected in one gated Kaggle worker. Lyric/audio timestamp alignment, MP3 handoff into final render, and end-to-end orchestration still need completion/testing.
- Daily two-per-day scheduler, Telegram bot and auto-publishing: intentionally disabled until the complete pipeline passes acceptance.

Do not launch a production GPU batch from the placeholder manifest. Do not enable daily scheduling or auto-publishing until one complete nasheed passes end-to-end review.
