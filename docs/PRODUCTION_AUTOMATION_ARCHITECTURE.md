# Production architecture and daily operating plan

## Target operating model
Google Sheets is the single source of truth. Kaggle is the GPU media worker. GitHub Actions validates jobs, orchestrates transfers, edits/renders platform outputs, validates files and stores versioned releases.

A nasheed is eligible for production only when its row in Nasheed Library has a unique Nasheed ID, original complete lyrics, a topic/core lesson, a non-duplicate exact-lyrics SHA-256, and Approval Status = Approved. Never auto-approve generated lyrics. Human approval is required.

## Daily target: two approved nasheeds
The planned Bangladesh-time schedule is 08:00 and 20:00 (Asia/Dhaka), one new nasheed per run, maximum two automatically initiated nasheeds per local calendar day. Each successful end-to-end job is automatically published to the connected, enabled platforms when global Auto Publish is enabled. If no eligible topic/job is available, skip the slot; do not reuse a completed Nasheed ID. If a run fails, retry the same Nasheed ID idempotently. Manual bot jobs are available at any time and are tracked separately from the two-job automatic daily quota.

The Apps Script contains the database schema, exact-lyrics duplicate check, approved-only dispatch, daily cap logic and a scheduler safety gate. The scheduler is intentionally not enabled yet: the current GitHub sheet-job-intake workflow only validates and stores a request artifact. It does not start HeartMuLa or a production video model. Enable time triggers and automatic publishing only after the complete media pipeline, platform OAuth/API connections, bot authorization and end-to-end publish tests are connected and acceptance-tested.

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
9. Publish and backup: when Auto Publish is enabled, publish the completed platform-specific exports through the connected official APIs, save each platform's post URL and status, create one GitHub Release per Nasheed ID, and update the corresponding Sheet rows.

## Telegram bot control panel

Telegram Bot is the anytime manual control surface, while Google Sheets remains the source of truth and GitHub Actions/Kaggle remain the execution engine. The bot must not generate media locally or keep its own separate job database.

### Required bot buttons/actions
- **Create Now**: request a new original nasheed at any time; create a unique Nasheed ID and enqueue the job.
- **Preview**: show lyrics, audio/video preview links, platform metadata and current job status.
- **Approve**: approve the content or an individual stage when approval is required by the configured policy.
- **Publish Now**: publish an already completed and validated item immediately to the selected connected platforms.
- **Schedule**: select a future Bangladesh-local date/time and platform targets; persist the schedule in Sheets and queue the publish action.
- **Regenerate**: regenerate the selected stage (lyrics, audio, storyboard/stills, video scene or final render) under the same Nasheed ID, incrementing a revision and preserving prior accepted artifacts. Do not silently regenerate or overwrite a published version.
- **Cancel**: cancel a queued job or scheduled publish; running GPU work is cancelled only through a safe worker stop path.
- **Status / Retry**: show per-stage state, last error and retry only the failed stage when its inputs remain valid.

### Publishing and scheduling rules
- Automatic production target: two new nasheeds daily at 08:00 and 20:00 Asia/Dhaka; successful jobs publish automatically when Auto Publish is enabled.
- Manual Create Now jobs can be requested at any time and do not consume an automatic daily slot.
- Publish Now is an explicit immediate action. Schedule stores a UTC timestamp plus the selected Asia/Dhaka local time and timezone.
- A global Auto Publish setting and per-platform enable switches are required. They remain OFF until each platform's official API/OAuth connection, scopes, quota and a test post are verified.
- Telegram user/chat IDs must be allow-listed. Bot tokens and platform OAuth tokens live only in GitHub Secrets or a dedicated secret store, never in Sheets, source code, artifacts or chat messages.
- Use an idempotency key per Nasheed ID + revision + platform + publish action. Persist a publishing receipt before retrying so a timeout cannot create duplicate posts.
- Regenerate creates a new revision. If a prior revision has already been published, never replace or repost it without an explicit Publish Now or Schedule action.
- Keep per-platform title, caption/description, hashtags and CTA separate. Save the resulting public post URL and timestamp for each platform.
- If an API rejects a post, retain the rendered asset and mark only that platform as failed; do not repeat successful platform posts.

## Platform output policy
The master is the highest-quality source. Produce separate platform files rather than assuming one encoded file is optimal everywhere. Initial compatible export targets for all four platforms are vertical 9:16, MP4 H.264/AAC, 1080×1920, 30 fps. Re-check platform limits before enabling direct publishing. Captions, descriptions, hashtag count, CTA and title fields remain separate.

## Reliability and safety
- One active Kaggle GPU job at a time; do not submit duplicate active sessions.
- Use one stable Nasheed ID across Sheet, Kaggle input/output, GitHub artifacts and Release.
- Retry a failed stage without regenerating already accepted stages when checksums and job ID match.
- Keep credentials in GitHub Secrets / Apps Script Properties, never in the Sheet or repository.
- Kaggle temporary cache is not durable. Reuse the private checkpoint Dataset; do not assume /tmp persists across sessions.
- Stop Kaggle sessions after successful output transfer and report collection.
- Automatic publishing remains disabled until official platform connections, bot allow-listing, idempotency and end-to-end test posts pass. After activation, scheduled jobs may auto-publish; manual Publish Now and Schedule remain explicit bot actions.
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
- [ ] Telegram bot allow-list, Create Now, Preview, Publish Now, Schedule, Regenerate, Cancel and Status actions are tested.
- [ ] Automatic publishing succeeds on connected platforms with duplicate-post protection; per-platform failures do not repeat successful posts.

Current implementation status: the Apps Script database/approval/dispatch foundation has been expanded. The current intake workflow remains validation-only, and production scene-generation, full automated render fan-out, Sheet status callback and daily triggers are not yet live. Do not treat this project as a fully automated daily publisher until every go-live check above passes.

## 21 December 2026 — guarded artifact assembly added
The new `.github/workflows/assemble-approved-nasheed.yml` workflow accepts the run IDs and artifact names from the separate HeartMuLa audio run and six-scene Kaggle run. It requires explicit audio-listening and visual-review confirmations, verifies the scene worker report and all six clips, then invokes the existing FFmpeg vertical renderer and 30–50 second MP4 validator. On technical success it uploads a 90-day output artifact and creates a versioned GitHub Release with an audit report and source-run references.

This closes the previously missing manual handoff between the audio and visual production stages. It does not yet automate lyric/storyboard generation, launch both GPU stages from one queue item, update Google Sheets with final status, provide Telegram controls, or publish to social platforms. The assembly workflow has not yet been exercised with a real paired artifact set. Do not enable daily triggers or auto-publishing until that end-to-end acceptance test passes.
