# Reproduce a wrist camera stress test

Can the gripper itself act as a calibration reference when a camera moves?

This package tests an 878-byte image wrapper around [Brian's 2265 controller and MuJoCo benchmark](https://github.com/brian-muen/2265/tree/b1e4271737ced929d0bee74a064f362596ab4372). Brian supplied the entire base controller, simulator, geometry and task evaluator. The new contributions are the image alignment wrapper, interventions and matched evaluation. The [challenge results](https://x.com/Trinkle23897/status/2138156935421755597) describe several independent simulations. These results apply to this reconstruction only.

## Quick inspection

Run from the parent of this folder, where align.py lives. The compact CSV is one row per layout and camera condition. Blank cells denote an arm outside the design. The JSONL file contains all trial outcomes and measured camera changes. Treat seed fields as 64-bit integers. The short list in second.jsonl repeats every arm on one layout per task on a different machine. These repeats never enter the primary statistics.

To regenerate the table using only the Python standard library, run the following command.

```bash
python3 follow/count.py
```

## Full replay

Ubuntu 24.04 with Python 3.12 and OSMesa was used. Install libosmesa6, libgl1 and python3-venv if missing. The upstream code and assets are separate downloads. Pull this revision into a new directory called ref. No keys, model downloads, room server, GPU, API access or training are needed for the experiment.

```bash
git clone https://github.com/brian-muen/2265.git ref
git -C ref checkout --detach b1e4271737ced929d0bee74a064f362596ab4372
python3 -m venv venv
venv/bin/python -m pip install mujoco==4.2.0 numpy==2.6.0
source follow/settings
sha256sum --quiet -c follow/frozen.sha
venv/bin/python follow/analyze.py
venv/bin/python follow/crosscheck.py
```

The analysis validates the 5,800 expected keys, camera angles, measured displacements, observation counts and outcomes before regenerating summary.json and pairs.csv. The crosscheck script compares the included 58 repeat outcomes with the main run. To independently rerun just those episodes, first move follow/second.jsonl aside, then repeat the crosscheck command. It needs four workers. For the full experiment, choose a worker count suitable for available memory and compute. The original ran on 180 processes. Four is a conservative local starting point for a 16 GB Linux host.

```bash
venv/bin/python follow/study.py repeat 4
venv/bin/python follow/count.py repeat.jsonl
```

The study refuses to overwrite existing results. Restore the initial directory layout before using the commands in a new shell. Output order depends on worker scheduling. Match by seed, mode and policy. Do not assume every floating-point diagnostic will agree across platforms.

## Protocol

Each layout comes from the upstream generator with a new master seed. Its training split label is a generator convention. No training was performed. The pilot and confirmation have disjoint layouts. Every arm starts with a fresh policy, original physics randomization and identical nominal camera jitter. Freezing was local, without external preregistration. See [the design](plan.md) and [hash manifest](frozen.sha).

* In nominal runs the simulator is unmodified. Additional radial translations move both wrist cameras independently, with directions fixed for a layout. Tilt rotates each camera about a random axis in its own image plane. The overhead camera stays unchanged. No translation and tilt are applied together.
* In the slip condition each camera moves immediately after returning its own first image. The next image from that wrist reflects the change. This is a controlled change in the extrinsics. There is no force on the arm. Only the letter tasks use repeated views. The held condition estimates the image correction once for each wrist, then reuses it. The aligned condition estimates it anew for each image.
* The 5 mm comparison is primary. Other comparisons are exploratory. Report every trial. The 95% percentile interval for the change in percentage points comes from 20,000 paired bootstrap resamples within each task. The two-sided exact McNemar calculation conditions on discordant pairs. These statistics describe layout variability within this particular task mix. The benchmark has only five task families.
* The simulator exposes each controller to RGB and its own command history. The camera intervention runs in the evaluator. The analysis checks the physical camera changes through MuJoCo's forward kinematics. Only the wrapper and underlying policy are counted toward policy size. This is ordinary trusted Python with no sandbox preventing introspection. The source is small enough to audit.

## Ask a third party to choose the next cases

For a separate challenge, agree on an integer master seed after the wrapper is frozen. Keep the supplied confirm.jsonl unchanged. This example uses 10 layouts per task (580 episodes) and writes a new file. The full-study recount script requires 100 per task. Use 100 instead of 10 if an identical sample size is desired.

```bash
source follow/settings
venv/bin/python - 8675309 <<'PY'
from follow.study import layouts,cases,run,get_context
import json,sys
jobs=cases(layouts(int(sys.argv[1]),10))
with open("challenge.jsonl","x") as out,get_context("fork").Pool(4) as pool:
    for r in pool.imap_unordered(run,jobs):
        print(json.dumps(r),file=out,flush=True)
PY
```

The upstream simulator has been checked out separately for testing. The archive contains only the new wrapper, experiment, records and analysis. It contains no GrueBox school components or account data. The upstream source remains with its authors.
