---
venue: ICRA
year: 2021
repo: tudelft__loihi
url: https://github.com/tudelft/loihi
commit: 4cbe97b
paper: Neuromorphic control for optic-flow-based landing of MAVs using the Loihi processor
languages: Python
ros: none
upstream_docker: none
replication_files: CLAUDE.md, Dockerfile, docker/run_demo.py
base_image: python:3.8-slim-bullseye
gpu_required: "no"
data: bundled (recorded PySNN/Loihi logs of 100 simulated landings, Loihi + OptiTrack logs of 20 real landings)
demo: reruns the authors' analysis scripts on the bundled Loihi/PySNN/OptiTrack logs, compares the regenerated statistics with the bundled output.txt and the paper's Table III / Sec. IV, checks landing times, regenerates Fig. 5-7
run_command: docker build -t osrr/tudelft__loihi:demo . && docker run --rm --cpus=3 -e NVIDIA_VISIBLE_DEVICES=void osrr/tudelft__loihi:demo
result: partial
result_detail: "analysis of the bundled logs only (no network, weights or Loihi/PySNN code released): 100 sim landings PySNN vs Loihi spike match hidden 99.83+-0.34% / output 99.65+-0.69% (paper 99.8+-0.3 / 99.7+-0.7), infill 6.02/10.69%, thrust RMSE 0.0050+-0.0069 g, KS p=1.00; 19 flights output infill 13.64+-0.94% (paper 13.6+-0.9); 20 OptiTrack landings from 3.8-4.2 m in 5.5-9.3 s (median 6.6 s); identical to bundled output.txt; 17/17 checks PASS"
fixes: pinned numpy 1.19.5 (scripts use np.float) with scipy 1.5.4/pandas 1.1.5/matplotlib 3.3.4/seaborn 0.11.0; scripts run in a temp copy because they write next to their inputs; Agg backend
image_size: 404 MB
build_minutes: 1
work_minutes: 35
date: "2026-12-16"
---

## Summary

The repository is the data and analysis companion of the ICRA 2021 Loihi landing paper. It contains no spiking network, no evolved parameters, no PySNN simulator code and no NxSDK/Loihi code, only the recorded logs (100 simulated landings run through both PySNN and Loihi, and 20 real landings with Loihi in the loop) and the Python scripts that compute the paper's Table III, the thrust RMSE, the flight-test infill and Fig. 5-7. A small Python 3.8 image re-runs these scripts headless on CPU; all statistics are reproduced exactly (byte-for-byte equal to the authors' bundled `output.txt` files) and agree with the paper. The paper's method itself (SNN control on Loihi, or even the PySNN controller in simulation) cannot be re-executed from this repository, so the result is `partial`.

## Repository

- `Loihi_Landing/simulation/`: `process_benchmark.py` (Table III, KS tests, RMSE, `stats.png`, `example_sample_67.svg` = Fig. 5), `fig_6.py`, `plot_benchmark_data.py` (100 per-run PNGs); logs in `loihi_logs/` (400 files) and `optitrack_paparazzi_logs/` (500 csv: PySNN input/thrust, input/hidden/output spikes, traces).
- `Loihi_Landing/drone-tests/`: `process_loihi.py` (flight output infill), `plot_optitrack_raw_results.py` (Fig. 7), `plot_loihi_raw_results.py`; 19 Loihi logs (run 5 missing, skipped by the scripts) and 20 OptiTrack/Paparazzi csv.
- No Dockerfile, no requirements file, no README instructions beyond the paper link. Paper PDF taken from arXiv 2011.00534 to compare numbers.

## Steps

1. Read all six scripts and both `output.txt` files; extracted Table III and Sec. IV-B/C numbers from the arXiv PDF (pdftotext).
2. Wrote `Dockerfile` (python:3.8-slim-bullseye; numpy 1.19.5 because the scripts use `np.float`, removed in NumPy 1.24; scipy 1.5.4, pandas 1.1.5, matplotlib 3.3.4, seaborn 0.11.0; `MPLBACKEND=Agg`; non-root user `demo`). Pure pip wheels, no compilation; build log in `/data/ecervera/replication_scratch/tudelft__loihi/build.log` (20 s). All runs with `--cpus=3` and `-e NVIDIA_VISIBLE_DEVICES=void`; no parallel build jobs were needed (nothing compiled).
3. Wrote `docker/run_demo.py`: copies `Loihi_Landing/` to a tempfile dir (or `$LOIHI_OUT_DIR`), deletes the pre-rendered figures, runs `process_benchmark.py`, `fig_6.py`, `process_loihi.py`, `plot_optitrack_raw_results.py` via `subprocess` in their folders (`LOIHI_ALL_PLOTS=1` adds the two per-run plotters), then checks: numbers equal the bundled `output.txt`; Table III / RMSE / KS / flight-infill vs the paper; OptiTrack landings start near 4 m, end below 0.25 m, median duration in the paper's "roughly 6-8 s"; figures regenerated.
4. First run: all scripts ran unmodified, PASS. Fixed cosmetic `%%` in check labels; the figure check was strengthened by deleting the bundled figures first. pyflakes clean; bandit clean (`# nosec B404/B603` on the subprocess call that runs the bundled scripts).
5. Run with `LOIHI_ALL_PLOTS=1` and a mounted output dir: 19/19 checks, 100 `results_*.png` regenerated; `stats.png` inspected visually (violin plots of PySNN vs Loihi infill, per-test thrust RMSE), matches the bundled one.

## Result

Default run (about 10 s):

```
Average            6.02%	 6.03%
Standard dev.      0.52%	 0.52%
Hidden spikes sequence - Matching scores
Average          99.83%
Standard dev.     0.34%
P-value for the two-sided Kolmogorov-Smirnov between infill distributions: 1.00
Average          10.69%		10.69%
Standard dev.     1.09%		 1.09%
Output spikes sequence - Matching scores
Average          99.65%
Standard dev.     0.69%
P-value for the two-sided Kolmogorov-Smirnov between infill distributions: 1.00
RMSE for test #67: 0.00
Average RMSE: 0.0050
STD RMSE: 0.0069
[demo] simulation/process_benchmark.py exit status                OK   0
[demo] simulation/fig_6.py exit status                            OK   0
Average          13.64%
Standard dev.     0.94%
[demo] drone-tests/process_loihi.py exit status                   OK   0
[demo] drone-tests/plot_optitrack_raw_results.py exit status      OK   0
[demo] simulation statistics == bundled output.txt                OK   
[demo] drone-tests statistics == bundled output.txt               OK   
[demo] hidden match mean 99.8% +- 0.3% (paper)                    OK   99.83% +- 0.34%
[demo] output match mean 99.7% +- 0.7% (paper)                    OK   99.65% +- 0.69%
[demo] match min hidden 97.9% / output 95.7% (paper)              OK   97.89% / 95.70%
[demo] hidden infill mean 6.0% Loihi and PySNN (paper)            OK   Loihi 6.02% PySNN 6.03%
[demo] output infill mean 10.6-10.7% (paper)                      OK   Loihi 10.69% PySNN 10.69%
[demo] thrust RMSE 0.0050 +- 0.0069 g (paper)                     OK   0.0050 +- 0.0069 g
[demo] two-sample KS p = 1.00 for both layers (paper)             OK   1.00, 1.00
[demo] flight output infill 13.6% +- 0.9% (paper)                 OK   13.64% +- 0.94% (19 runs, run 5 excluded by the script)
[demo] landing durations [s]: 5.48 5.80 5.92 5.94 6.10 6.10 6.34 6.36 6.60 6.62 6.64 6.66 6.80 7.04 7.08 7.28 7.44 7.65 7.74 9.27
[demo] 20 landings from ~4 m, all end below 0.25 m                OK   start 3.78-4.15 m
[demo] median landing time within 6-8 s (paper: 'roughly 6-8 s')  OK   median 6.64 s, 15/20 in 6-8 s, range 5.48-9.27 s
[demo] figures regenerated (Fig. 5/6/7 sources, stats.png)        OK   
[demo] outputs written to /tmp/loihi_demo_0zc2jdps/Loihi_Landing
[demo] 17/17 checks passed
[demo] RESULT: PASS
```

Comparison with the paper (Table III, Sec. IV):

| quantity | paper | regenerated |
|---|---|---|
| hidden match mean +- s.d. / min | 99.8 +- 0.3 % / 97.9 % | 99.83 +- 0.34 % / 97.89 % |
| output match mean +- s.d. / min | 99.7 +- 0.7 % / 95.7 % | 99.65 +- 0.69 % / 95.70 % |
| hidden infill PySNN / Loihi | 6.0 / 6.0 % | 6.03 / 6.02 % |
| output infill PySNN / Loihi (mean) | 10.7 / 10.6 % | 10.69 / 10.69 % |
| output infill min | 8.3 / 8.3 % | 8.39 / 8.39 % |
| thrust RMSE | 0.0050 +- 0.0069 g | 0.0050 +- 0.0069 g |
| two-sample KS p (both layers) | 1.00 | 1.00 |
| flight output infill (N=20 in paper) | 13.6 +- 0.9 % | 13.64 +- 0.94 % (19 runs) |
| landing time | roughly 6-8 s | median 6.64 s, 15/20 in 6-8 s, range 5.48-9.27 s |

## How to reproduce

```
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/tudelft__loihi.git
cd tudelft__loihi
docker build -t osrr/tudelft__loihi:demo .
docker run --rm osrr/tudelft__loihi:demo
# keep outputs and all per-run plots:
mkdir -p out && chmod 777 out
docker run --rm -e LOIHI_OUT_DIR=/out -e LOIHI_ALL_PLOTS=1 -v "$PWD/out:/out" osrr/tudelft__loihi:demo
```

## Limitations / notes

- Only the post-hoc analysis is reproducible. The SNN (35 LIF neurons), its evolved parameters, the PySNN simulation environment and the NxSDK deployment code are not in the repository, and Loihi access requires Intel's INRC membership (not attempted, by the rules of this project). Network training (evolution) is out of scope anyway.
- The small differences in Table III (output infill 10.7 vs 10.6 %, min 8.3 vs 8.39 %, medians 10.6/10.5 vs 10.60/10.60 %) look like rounding/truncation or transposed columns in the paper; the scripts' own `output.txt` matches our run exactly.
- The paper reports 20 real landings; the Loihi spike logs exist for 19 (run 5 missing and skipped by the scripts), the OptiTrack logs for all 20. One landing (run 16) took 9.3 s and five were slightly under 6 s.
- The scripts rely on `import scipy` exposing `scipy.stats` (it is loaded through seaborn) and on `np.float`; both work only with the pinned old versions.
- The repo contains a stray LibreOffice lock file (`simulation/optitrack_paparazzi_logs/.~lock.run2.csv#`); harmless.

## Reviewer note (main session, 2026-12-16)
Partial confirmed. The repo releases only recorded logs and the analysis scripts; the spiking network, its evolved parameters, PySNN and the NxSDK/Loihi code are not included, so the controller itself could not be run. The released analysis reproduces the paper's statistics from those logs: spike match 99.83/99.65% vs the paper's 99.8/99.7%, and output infill 13.64±0.94% vs 13.6±0.9 for the flights. Only 19 of the 20 flights have Loihi logs (run 5 is missing).
