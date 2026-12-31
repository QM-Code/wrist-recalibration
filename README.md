# When a wrist camera slips

**Can a robot use its own fingers to notice that its view has shifted?** We tested an [878-byte image correction](align.py) on [Brian’s 2265 controller](https://github.com/brian-muen/2265/tree/b1e4271737ced929d0bee74a064f362596ab4372). In two simulated letter tasks, one-time calibration passed **44 of 200** layouts after the cameras moved. Checking the fingers in each image passed **200 of 200**.

[![Side-by-side replay. On the same starting layout the one-time calibration misses the E. The robot that checks the gripper in each image spells JEPA.](media/preview.gif)](https://raw.githubusercontent.com/QM-Code/wrist-recalibration/main/media/wrist-slip.mp4)

[Full resolution video](https://raw.githubusercontent.com/QM-Code/wrist-recalibration/main/media/wrist-slip.mp4) · [One-page research note](media/wrist-note.pdf) · [All paired outcomes](follow/pairs.csv) · [Run the experiment](follow/README.md)

## What changed

The two dark fingers at the bottom of a wrist image provide a reference. Even as the gripper opens, the midpoint between its inner edges should stay near the center. The fingertips also give a reference height. Our wrapper estimates the offset and shifts the image by about half the measured error because the fingers are closer to the camera than the objects. This approximation depends on the camera geometry and working distance.

Brian’s policy requests the same types of RGB images and generates all the joint commands. The wrapper uses no additional camera requests, model, task ID or simulator state. Brian’s packed policy is 2,265 bytes. The two source files together are 3,143 bytes, excluding dependencies and the simulator.

## When does rechecking help?

Each camera moves 5 mm independently in its mount plane, either before the run or just after it returns its first image. The controller receives no notification. We used 100 layouts of the letter arrangement task and 100 of the variant in which a simulated hand moves a letter twice. Both tasks request repeated views. Each of the 200 layouts was tested under each condition.

| Camera movement | Original | Calibrate once per wrist | Recheck each image |
|---|---:|---:|---:|
| Before the task | 43/200 | 200/200 | 200/200 |
| After the first image | 44/200 | 44/200 | 200/200 |

A single estimate was sufficient when the mount stayed put. Once the cameras moved during play, rechecking recovered **156** failures and lost **zero** successes relative to one-time calibration. This is an exploratory comparison. The clip shows a selected failure and recovery on seed `3790672741548000954`. [Replay the same pair](publish/README.md).

## How far does this extend?

The primary test was a fixed 5 mm displacement across **five** tasks. This added cube turning, marker placement and earbud insertion. The same 500 layouts were reused across these settings. The original controller already passed every nominal layout in this sample.

| Camera setting | Original | Recheck | Failures rescued | Successes lost |
|---|---:|---:|---:|---:|
| Nominal jitter | 500/500 | 500/500 | 0 | 0 |
| 2 mm shift | 471/500 | 500/500 | 29 | 0 |
| **5 mm shift** | **262/500** | **494/500** | **232** | **0** |
| 8 mm shift | 110/500 | 489/500 | 380 | 1 |
| 1.25° tilt alone | 239/500 | 429/500 | 192 | 2 |

The primary improvement was **46.4 percentage points** (95% paired bootstrap interval, 43.0 to 49.8 points). All six remaining 5 mm failures involved the cube. Rotation was harder. With tilt alone, the correction passed only 70 of 100 earbud trials. This experiment uses one MuJoCo reconstruction, visible fingers and fixed camera optics. We have yet to test physical hardware or another simulator.

## Check the numbers

Run this from the repository root with Python 3. No external packages are needed to recount the saved results.

```bash
python3 follow/count.py
```

- [Design fixed locally before evaluation](follow/plan.md) and [file hashes](follow/frozen.sha)
- [5,800 scored executions](follow/confirm.jsonl), including all 326 timeouts, and [results by task](follow/summary.json)
- [58 repeat executions on another machine](follow/second.jsonl) matched success, observation counts and step counts. These are internal repeats and are excluded from the main totals.
- [Reproduction instructions](follow/README.md) include a new-seed test. The simulator, assets and base policy come separately from Brian’s repository.

## Credit and invitation

[Jiayi Weng’s challenge](https://x.com/Trinkle23897/status/2137792253796175998) inspired this experiment. [Brian (@brianmuen)](https://x.com/brianmuen/status/2137909978983747622) built the policy, simulation and scorer. [GrueBox](https://gruebox.ai/) contributed the image correction, controlled camera changes and paired evaluation. The results describe Brian’s reconstruction of the demonstrations. They do not establish performance on the original hardware.

We welcome [independent tests](https://github.com/QM-Code/wrist-recalibration/issues) with unseen mount changes. Please include the seed, camera change, sample size and failures so others can replay them.
