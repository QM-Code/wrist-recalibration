# Replay the featured trial

From the repository root, complete the [dependency setup and hash check](../follow/README.md). The recorded example uses the standard letter task, seed `3790672741548000954`. We selected a pair where the final error is easy to see. The aggregate 44/200 and 200/200 figures also include the second letter task with two hand interventions.

```bash
source follow/settings
venv/bin/python -m pip install pillow
venv/bin/python publish/capture.py 3790672741548000954 publish/3790672741548000954
```

This replays the frozen evaluator twice with observers that log the returned images and joint positions. The checks compare both outcomes and the full set of recorded diagnostics to the archived trials. Differences in rendering, CPU and libraries can cause small numerical differences. The first left wrist image was taken at step 396 in both runs. The second wrist first returned an image at step 2577 with one-time calibration and 2572 with rechecking. Each camera moved just after its own first image. The movements are triggered by image requests, so the clocks can differ slightly.

To regenerate the media, use FFmpeg with libx264 and the Lato fonts in the Ubuntu fonts-lato package. These commands overwrite local copies of the preview and MP4.

```bash
venv/bin/python publish/render_all.py
venv/bin/python publish/film.py
bash publish/preview.sh
```

The opening stills are the first two actual left wrist images from the one-time controller. The circles are annotations. The side-by-side overhead camera is a separate view rendered from recorded MuJoCo poses at 2.5× speed. The robot never saw that view. After each controller ends, its last position is held on screen. The displayed completion times come from the full 500 Hz trials. The two renderings share the same simulated time axis.

Both videos and the note use views rendered with Brian's benchmark. The [PiPER model license and credit](https://github.com/brian-muen/2265/blob/b1e4271737ced929d0bee74a064f362596ab4372/benchmark/assets/agilex_piper/LICENSE) are in the simulator repository. No third-party model files are included here.
