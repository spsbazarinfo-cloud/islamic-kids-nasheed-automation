# Production architecture and daily operating plan

## Target operating model
Google Sheets is the single source of truth. Kaggle is the GPU media worker. GitHub Actions validates jobs, orchestrates transfers, edits/renders platform outputs, validates files and stores versioned releases.

A nasheed is eligible for production only when its row in Nasheed Library has a unique Nasheed ID, original complete lyrics, a topic/core lesson, a non-duplicate exact-lyrics SHA-256, and Approval Status = Approved. Never auto-approve generated lyrics. Human approval is required.

## Daily target: two approved nasheeds
The planned Bangladesh-time schedule is 08:00 and 20:00 (Asia/Dhaka), one approved nasheed per run, maximum two per local calendar day. If no approved row is available, skip the run; do not invent a nasheed or reuse a completed row. If a run fails, retry the same Nasheed ID idempotently.

The Apps Script contains the database schema, exact-lyrics duplicate check, approved-only dispatch, daily cap logic and a scheduler safety gate. The scheduler is intentionally not enabled yet: the current GitHub sheet-job-intake workflow only validates and stores a request artifact. It does not start HeartMuLa or a production video model. Enable time triggers only after the full production workflow is connected and acceptance-tested.

## Google Sheets tabs
### Nasheed Library
One row per original nasheed: Nasheed ID, topic/story, core lesson, complete lyrics, Lyrics SHA256, language, target duration, mood, approval status/date, production status, GitHub run, audio URL, final output URL and last error.

### Platform Metadata
One row per Nasheed ID and platform. Keep separate Title, Caption/Description, Hashtags and CTA for YouTube Shorts, Facebook Reels, Instagram Reels and TikTok. Do not copy one caption blindly across platforms. Metadata should be generated from the approved lyrics/story and reviewed.

### Output Library
One row per Nasheed ID and platform. Store aspect ratio, final video URL, GitHub Release URL, review status, published URL and update time.

### Settings
Repository, timezone, daily target, schedule and rollout status.

## Production pipeline
1. Idea and lyrics: create an original child-friendly Islamic lesson and lyrics. Check exact duplicate lyrics and similarity against the existing library. Similarity checking is a later enhancement; SHA-256 only catches exact matches.
2. Approval: user reviews and approves lyrics. No media generation before approval.
3. Audio: HeartMuLa generates a full 30–50 second Bengali nasheed MP3. Validate duration, codec, file size and generation report. Human listening review remains required for pronunciation, vocal clarity, melody and unwanted instruments.
4. Storyboard: create 5–6 timed scenes based on the approved lyrics and audio. Use assets/Refferance Pic.png, assets/character-bible.md, assets/visual-style.md and assets/prompts/scene-template.md. Preserve the recurring father, mother and daughter identities.
5. Video: prefer reference-conditioned image-to-video, not the experimental 256×256 text-to-video acceptance worker. Generate scene stills first, review them, animate approved stills, and reject identity/hand/artifact failures. Do not upscale a poor 256×256 test clip and call it production quality.
6. Final edit: GitHub Actions combines scene clips and the complete MP3, synchronizes timing, applies approved branding/subtitles and validates a vertical master.
7. Platform exports: render separate files from the master using per-platform profiles. Each export must pass FFprobe checks and its own aspect-ratio, duration, resolution, audio and safe-area rules.
8. Metadata and review: create separate title/caption/hashtags for all four platforms. Place outputs and metadata in Review. Human approval is required before publishing.
9. Backup and status: create one GitHub Release per Nasheed ID, save artifact/release URLs and update the corresponding Sheet rows.

## Platform output policy
The master is the highest-quality source. Produce separate platform files rather than assuming one encoded file is optimal everywhere. Initial compatible export targets for all four platforms are vertical 9:16, MP4 H.264/AAC, 1080×1920, 30 fps. Re-check platform limits before enabling direct publishing. Captions, descriptions, hashtag count, CTA and title fields remain separate.

## Reliability and safety
- One active Kaggle GPU job at a time; do not submit duplicate active sessions.
- Use one stable Nasheed ID across Sheet, Kaggle input/output, GitHub artifacts and Release.
- Retry a failed stage without regenerating already accepted stages when checksums and job ID match.
- Keep credentials in GitHub Secrets / Apps Script Properties, never in the Sheet or repository.
- Kaggle temporary cache is not durable. Reuse the private checkpoint Dataset; do not assume /tmp persists across sessions.
- Stop Kaggle sessions after successful output transfer and report collection.
- Do not publish automatically in the initial release. Review the actual video and metadata first.
- Mark Completed only after all required platform exports, metadata, backup links and human review are recorded.

## Go-live acceptance checklist
- [ ] Google Sheet setup run and tabs/validation rules verified.
- [ ] Two approved rows dispatch at the planned local times, no more than two per day.
- [ ] Unapproved and duplicate-lyrics rows are rejected.
- [ ] One full HeartMuLa audio job completes and is listened to.
- [ ] Reference-conditioned 5–6-scene video test is visually accepted.
- [ ] Complete master MP4 renders and passes FFprobe.
- [ ] Four platform exports render and pass independent validation.
- [ ] Separate metadata saved for all four platforms.
- [ ] GitHub Release backup and Sheet status updates work.
- [ ] Failure/retry and Kaggle shutdown paths are tested.

Current implementation status: the Apps Script database/approval/dispatch foundation has been expanded. The current intake workflow remains validation-only, and production scene-generation, full automated render fan-out, Sheet status callback and daily triggers are not yet live. Do not treat this project as a fully automated daily publisher until every go-live check above passes.