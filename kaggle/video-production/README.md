# Six-scene batch worker (gated)

This separate Kaggle worker creates six silent scene clips from six individually approved still images. It does not use the family collage as a scene.

Required files: `assets/scenes/scene-manifest.json` and `scene-01.png` … `scene-06.png`. Each PNG must show one coherent landscape scene (16:9 preferred), minimum 768x432. The manifest and every scene must explicitly set `approved: true`. The worker validates all references before loading the GPU model.

Outputs: six approximately 7-second MP4 clips and `scene_generation_report.json`. The existing renderer still needs the complete HeartMuLa MP3 and human-reviewed clips to make the 30–50 second final Short. SVD-XT may distort faces; technical success is not approval.

No scene stills have been committed yet. The starter manifest is intentionally unapproved. Do not run this worker or enable daily scheduling until real scene stills are uploaded, reviewed, and approved, and the model/license and Kaggle usage policy are checked.
