# Automated scene generation worker

The dedicated Kaggle worker now generates the six scene stills itself, then animates each still into a silent MP4 clip. Manual PNG creation/upload is no longer a prerequisite.

## What the worker does
1. Reads the approved lyric-led six-scene manifest.
2. Requires the nasheed audio and storyboard to be approved before using GPU time.
3. Downloads the approved family reference image from the repository.
4. Uses SDXL Base 1.0 with IP-Adapter reference conditioning to create six separate 1024×576 stills from each scene's lyric anchor, meaning and action.
5. Uses Stable Video Diffusion XT to animate each generated still.
6. Exports six silent scene MP4s and a JSON report with checksums, timings and technical validation.

## Run gate
The manual workflow `.github/workflows/kaggle-scene-batch.yml` checks `approved: true`, `nasheed.audio_approved: true`, six lyric anchors/actions, the family reference file, Kaggle credentials and no duplicate active GPU session. The current first-nasheed manifest is still unapproved, so the workflow correctly refuses GPU submission until approval fields are deliberately updated.

## Output and review
Kaggle output includes six PNG stills, six silent MP4 clips and `scene_generation_report.json`. The GitHub workflow downloads and preserves the output as a 30-day artifact. Generated scenes remain pending human visual review; the worker never marks them approved automatically.

## Model and runtime caveats
- SDXL/IP-Adapter and SVD-XT are large models; Kaggle T4 memory, disk, model access and runtime must be validated on the first run.
- SVD-XT is image-conditioned, not lyric-aware. The storyboard and SDXL still establish lyric meaning before animation.
- Character reference conditioning improves consistency but cannot guarantee identical faces.
- Check current model licenses, access requirements and monetization terms before production use.
- A valid MP4 is not proof of creative quality or publishing readiness.

The next production stage combines reviewed clips with the approved complete nasheed MP3 using the existing FFmpeg renderer, validates the final 1080×1920 MP4, and backs it up as a GitHub Release.
