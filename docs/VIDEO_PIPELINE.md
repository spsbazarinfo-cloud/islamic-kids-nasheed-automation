# Production video pipeline contract

## Output architecture

**Audio and video are generated as separate assets.** The renderer is the only stage that combines them into the final MP4.

1. Story/lyrics planner creates a timed scene plan from the approved Bengali lyrics and the final audio duration.
2. HeartMuLa generates one complete standalone nasheed file: `audio.mp3`. It is listened to and approved separately. The audio must be 30–50 seconds; target 42 seconds.
3. Visual planner creates individual scene prompts and a continuity checklist. The family reference image `assets/Refferance Pic.png` is supplied to every image/video generation request when the model supports reference conditioning.
4. A still-image approval step checks each scene's composition, cast and character continuity before animation.
5. Scene generator produces separate silent video clips named `scene-01.mp4`, `scene-02.mp4`, etc. Each clip is a visual beat; it must not contain a replacement soundtrack. Clips are reviewed before being accepted.
6. GitHub Actions downloads the audio and reviewed clips as one source artifact and runs the FFmpeg renderer.
7. Renderer orders clips by filename, concatenates them, fits/crops to 1080x1920, 30 fps, then muxes the complete MP3. It validates streams, dimensions and duration, stores an artifact and creates a GitHub Release backup.
8. Human review checks story flow, Bengali audio, visual defects, character continuity and ending before any publishing.

## Recommended scene design for a 42-second Short

Use approximately five or six clips, with timings adapted to the actual lyrics. This is a storyboard template, not a requirement to force every song into the same sequence.

| Scene | Approx. timing | Purpose |
|---|---:|---|
| 01 | 0–5 s | Visual hook: immediately understandable family moment |
| 02 | 5–12 s | Establish the everyday situation and main character action |
| 03 | 12–20 s | Show the lesson through a clear action, not a lecture |
| 04 | 20–29 s | Family interaction / emotional response |
| 05 | 29–37 s | Positive result and memorable visual beat |
| 06 | 37–42 s | Gentle resolution matching the musical ending |

For a 30–50 second track, adjust the scene count and durations to cover the whole song. Prefer 5–9 seconds per clip. A scene can be longer if its action remains visually engaging. Do not add filler, random cutaways or unrelated stock footage.

## Clip generation rules

- Cast: father, mother and young daughter only unless the story explicitly requires otherwise.
- Visual style: polished realistic 3D South Asian Muslim family storytelling; warm natural light; modest blue/cream wardrobe palette; vertical 9:16.
- One main action per clip; stable camera and readable body language.
- Reuse the approved reference sheet for every scene when supported by the selected model. A text-only model cannot guarantee face identity; do not claim that it does.
- Prefer image-to-video/reference-conditioned generation over unrelated text-to-video generations. First create and approve stills, then animate.
- No generated text, captions, logos, watermarks, random lettering or unwanted extra characters.
- Scene files should be silent, 1080x1920 preferred, 24–30 fps, H.264 MP4. If the model exports another size, the renderer normalizes it to 1080x1920.
- Every clip must be inspected. Reject face drift, malformed hands, flicker, duplicate limbs, inconsistent clothing, wrong cast or unrelated actions.
- The final renderer now performs a technical scene gate before concatenation: exactly one video stream per clip, no embedded audio, 1–15 seconds per clip, and at least 256×256 source resolution. It records each accepted clip's source properties in the render report. This is a technical check, not an automatic visual-quality approval.
- Do not use the experimental `damo-vilab/text-to-video-ms-1.7b` 256x256 test worker as production output. It is not reference-conditioned and does not satisfy the visual quality or identity requirements.

## Artifact contract

The source GitHub Actions artifact supplied to `Render approved nasheed Short` must contain:
- exactly one approved complete `audio.mp3` (or one MP3 with another name);
- at least one approved silent scene MP4 named `scene-01.mp4`, `scene-02.mp4`, etc.;
- optional `scene-plan.json` and `review-report.json` for traceability.

The combined scene duration must cover the entire audio. The renderer will not loop clips, freeze frames, synthesize missing scenes, trim the audio or add an automatic soundtrack. Missing scenes or invalid duration must fail safely.

## Current implementation status

- Video acceptance test: a test clip was generated in the earlier isolated Kaggle video test; this confirms that the experimental video worker produced a clip, not that production-quality reference-consistent scenes are ready.
- Separate audio generation: HeartMuLa worker and acceptance workflow exist. A Bengali acceptance MP3 was generated, technically validated and listened to by the owner; feedback was usable, with vocal clarity still improvable. Per-track listening approval remains required.
- Final render/mux: implemented and contract-validated in GitHub Actions.
- Scene planning and reference asset/bible: documented.
- Production image/video generation and its artifact upload: **not yet connected**. The old 256x256 text-to-video test is not suitable.
- Full end-to-end MP4: **not yet produced and human-reviewed**.

Do not launch Kaggle GPU generation until a reference-capable visual model, compatible runtime, disk/VRAM budget and output artifact transfer have been verified. Do not mark the system production-ready until a real complete MP4 passes technical and human review.

## New controlled reference-conditioned video test

The isolated Kaggle video-test worker has been changed from the old unconditioned 256×256 text-to-video experiment to a single-clip Stable Video Diffusion XT image-to-video acceptance test.

- The approved `assets/Refferance Pic.png` is bundled as `kaggle/video-test/family_reference.png` and passed as the conditioning image.
- The worker preserves the full reference sheet (letterbox fit; no automatic character crop), creates one 25-frame silent clip, and exports a 720×1280 portrait MP4 with a blurred background fill.
- It records reference SHA-256, GPU name/VRAM, Python/PyTorch/Diffusers versions, elapsed time, MP4 SHA-256, FFprobe metadata and failure traceback.
- This is deliberately one isolated acceptance clip. It does not generate a 5–6-scene production batch, combine audio, or publish.
- The portrait export is a presentation compromise because the SVD-XT checkpoint is trained around 1024×576 landscape frames. The family may appear small in the vertical frame; inspect the result before deciding whether to continue with this model.
- The model card says clips are short (up to about 4 seconds), text prompts do not control generation, and faces/people may not render properly. It is therefore an experiment, not an approved production model.
- The model is under the Stability AI Community License. Commercial use is free only within the license's stated annual-revenue threshold; above that, a separate commercial license is required. Review the full current terms before monetized use.
- If Hugging Face denies model access, accept the model terms on its official page and optionally add an `HF_TOKEN` Kaggle Secret. Never put that token in GitHub source, Sheets or chat.

Official references: [SVD-XT model card](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt), [Diffusers SVD memory guidance](https://huggingface.co/docs/diffusers/main/using-diffusers/svd), [Stability AI Community License](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt/blob/main/LICENSE).

## Candidate model evaluation (not yet approved for production)

- **LTX-Video v0.9.x is now a legacy model family.** The official repository identifies LTX-2.5 (released 11 August 2026) as the current model and says v0.9.x is no longer under active development. LTX-2.5 is a 22B-class workflow and is not a realistic default for the project's Kaggle T4 GPU budget. Official references: [LTX-Video repository and model status](https://github.com/Lightricks/LTX-Video) and [LTX-2.5 documentation](https://docs.ltx.io/models/ltx-2-5).
- **Fallback research candidate only: LTX-Video 2B v0.9.6-distilled image-to-video.** The official repository lists an image-to-video workflow and an 8-step distilled configuration. However, the legacy model's weight license, T4 precision compatibility, VRAM peak, runtime, and output quality must be re-checked before commercial/monetized use. Do not assume the code repository's Apache-2.0 license also covers the model weights. Official reference: [LTX-Video v0.9.x model/config list](https://github.com/Lightricks/LTX-Video).
- **Kaggle T4 compatibility remains unverified.** Before production adoption, run one short, low-resolution reference-image test, record GPU model/count, peak VRAM, elapsed time, disk use and output quality, and verify that the family identity remains recognizable. A failed or OOM test must stop without starting a daily schedule.
- The acceptance test must use the actual `assets/Refferance Pic.png` reference, generate one short silent scene, save MP4 plus JSON report, and upload the artifact to GitHub. Human review and a separate model-weight license review are mandatory. No candidate is currently approved for monetized production.
