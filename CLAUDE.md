# CLAUDE.md

## What this is

Supporting material for the ICRA 2021 paper *Neuromorphic control for
optic-flow-based landings of MAVs using the Loihi processor* (Dupeyroux,
Hagenaars, Paredes-Vallés, de Croon; arXiv:2011.00534). A 35-neuron spiking
network (input encoding of the divergence error, 10 hidden and 5 output LIF
neurons, thrust decoded from output-spike traces) was evolved in PySNN and
deployed on Intel Loihi (Kapoho Bay) to land a quadrotor.

The repository does **not** contain the network, its parameters, the PySNN
simulator or the NxSDK code. It contains only recorded data and the analysis
scripts that produce the paper's statistics and figures:

- `Loihi_Landing/simulation/` - 100 simulated landings fed to both PySNN and
  Loihi. `optitrack_paparazzi_logs/run_raw*.csv` (PySNN input/thrust),
  `run_raw_{in,hid,out}_spikes*.csv`, `run_raw_out_traces*.csv`;
  `loihi_logs/*_rec_file_N.txt` (Loihi input, hidden/output spikes, thrust).
  - `process_benchmark.py` -> Table III (infill, matching score, KS tests),
    thrust RMSE, `stats.png`, `example_sample_67.svg` (Fig. 5); its stdout is
    `output.txt`.
  - `fig_6.py` -> `fig_6.svg`; `plot_benchmark_data.py` -> `images/results_*.png`.
- `Loihi_Landing/drone-tests/` - 20 real landings with Loihi in the loop.
  `loihi_logs/` (19 runs; run 5 missing), `optitrack_paparazzi_logs/run*.csv`
  (OptiTrack + Paparazzi telemetry).
  - `process_loihi.py` -> flight output infill (its stdout is `output.txt`);
  - `plot_optitrack_raw_results.py` -> `optitrack_output.svg` (Fig. 7);
  - `plot_loihi_raw_results.py` -> `images/loihi_raw_output_*.svg`.

All scripts read and write relative to their own folder (run them with that
folder as the working directory). They use `np.float`, so NumPy < 1.24.

## Build / run

No build step. Python 3 with numpy, scipy, pandas, matplotlib, seaborn.

## Docker

```
docker build -t osrr/tudelft__loihi:demo .
docker run --rm osrr/tudelft__loihi:demo
```

`docker/run_demo.py` copies `Loihi_Landing/` to a temporary folder (or
`$LOIHI_OUT_DIR`), deletes the pre-rendered figures, runs the four main
scripts (`LOIHI_ALL_PLOTS=1` also runs the two per-run plot scripts), checks
that the regenerated statistics equal the bundled `output.txt` files and the
numbers in the paper, and checks the 20 OptiTrack landings (start ~4 m,
duration ~6-8 s). Ends with `[demo] RESULT: PASS|FAIL`. CPU only, ~10 s.
Pinned: python:3.8-slim-bullseye, numpy 1.19.5, scipy 1.5.4, pandas 1.1.5,
matplotlib 3.3.4, seaborn 0.11.0. Runs as non-root user `demo` (uid 1000).
