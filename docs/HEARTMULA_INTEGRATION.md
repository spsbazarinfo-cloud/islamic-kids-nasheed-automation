# HeartMuLa OSS 3B — primary nasheed model candidate

Decision (2026-12-11): HeartMuLa OSS 3B is the primary self-hosted audio-generation candidate for original Bengali children's nasheeds. It is not production-approved until the one controlled Kaggle acceptance run succeeds and the resulting audio passes human review.

## Checkpoints

Use the upstream-recommended release:
- Song model: HeartMuLa/HeartMuLa-oss-3B-happy-new-year
- Codec decoder: HeartMuLa/HeartCodec-oss-20260123
- Shared config/tokenizer: HeartMuLa/HeartMuLaGen

Official implementation: https://github.com/HeartMuLa/heartlib
Official model card: https://huggingface.co/HeartMuLa/HeartMuLa-oss-3B

The official README recommends Python 3.10, describes the checkpoint directory structure, and documents separate devices for HeartMuLa and HeartCodec. The current worker follows that layout and uses cuda:0 for HeartMuLa and cuda:1 for HeartCodec.

## License and monetization

The upstream HeartMuLa project states that its released code and related weights were updated to Apache 2.0 on 2026-01-20. Verify the exact license file and model-card metadata for each checkpoint revision used in production. Do not use MuLaCover in monetized production; its separate weights are non-commercial. Apache 2.0 does not guarantee copyright protection, exclusivity or YouTube monetization approval. Use original lyrics and prompts; do not imitate existing songs, nasheeds, singers or voice identities.

## Bengali and vocal-only limitations

The upstream README describes broad multilingual lyric-conditioned generation, but Bengali pronunciation, syllable timing and lyric fidelity have not been tested in this project. These are acceptance gates, not assumptions.

HeartMuLa generates full songs from lyrics and style tags. A cappella/vocal-only/no-instruments tags are requests, not a hard stem-isolation guarantee. Reject outputs containing unwanted instruments or unclear vocals.

## Current Kaggle worker design

The current one-shot worker:
1. Requires two visible CUDA GPUs and at least 34 GiB free in /tmp.
2. Creates an isolated Python 3.10 environment; it does not replace Kaggle's system Python or PyTorch.
3. Installs a pinned CUDA PyTorch 2.6.0 + cu124 stack and the official HeartMuLa source.
4. Uses the existing private checkpoint dataset if attached; otherwise downloads the three official checkpoint components to /tmp.
5. On first setup, publishes the checkpoints to the private Kaggle dataset spsbazar/heartmula-oss-3b-checkpoints using the separate private credential input dataset.
6. Generates one original Bengali sample (maximum 30 seconds), with HeartMuLa on GPU 0 and HeartCodec on GPU 1.
7. Checks MP3 existence, file size and ffprobe metadata, calculates SHA-256, writes a JSON report and cleans temporary model/runtime files.

The worker does not use NFS/FUSE for model loading. The older NFS probe remains diagnostic only. The first model download/cache publication can take a long time and depends on Kaggle scheduling, available disk, network throughput and private dataset quota. If a gate fails, the worker records the error and stops rather than retrying blindly.

## One controlled acceptance run

1. Run the read-only Kaggle status workflow and confirm no existing QUEUED/RUNNING/CANCEL_REQUESTED session.
2. Confirm the private Kaggle credentials dataset contains a non-empty root-level access_token file and the GitHub Actions secret KAGGLE_API_TOKEN exists.
3. Run the guarded HeartMuLa generation workflow once.
4. If the Kaggle kernel remains QUEUED, do not submit another run. Recheck later.
5. Once terminal, use the status workflow to collect the audio, report and logs.
6. A human reviewer checks Bengali pronunciation, exact lyric delivery, vocal quality, unwanted instruments, clipping and child-appropriateness.
7. If the run fails, inspect the exact report/traceback and make one targeted correction before considering another attempt.

A generated MP3 with a successful ffprobe check is still pending human listening review. Until the acceptance sample passes, HeartMuLa remains a candidate, not a verified production audio engine.
