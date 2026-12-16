#!/usr/bin/env python3
"""Headless replication demo for tudelft/loihi (ICRA 2021).

Copies the bundled logs to a work directory, runs the authors' analysis
scripts there (they read and write relative to their own folder) and checks:

1. the regenerated statistics are identical to the bundled output.txt files;
2. they agree with Table III / Sec. IV of the paper (PySNN vs Loihi spike
   matching, infill, thrust RMSE, real-flight output infill);
3. the 20 OptiTrack landings start near 4 m and take roughly 6-8 s.

The work directory is $LOIHI_OUT_DIR if set, otherwise a new temporary one.
"""
import csv
import os
import re
import shutil
import subprocess  # nosec B404
import sys
import tempfile

SRC = os.environ.get("LOIHI_SRC", "/opt/loihi/Loihi_Landing")

# (folder, script) run in this order
SCRIPTS = [
    ("simulation", "process_benchmark.py"),
    ("simulation", "fig_6.py"),
    ("drone-tests", "process_loihi.py"),
    ("drone-tests", "plot_optitrack_raw_results.py"),
]
FIGS = ["simulation/stats.png", "simulation/example_sample_67.svg",
        "simulation/fig_6.svg", "drone-tests/optitrack_output.svg"]
if os.environ.get("LOIHI_ALL_PLOTS") == "1":
    SCRIPTS += [("simulation", "plot_benchmark_data.py"),
                ("drone-tests", "plot_loihi_raw_results.py")]

checks = []


def check(name, ok, detail=""):
    checks.append(ok)
    print("[demo] %-58s %s %s" % (name, "OK  " if ok else "FAIL", detail))


def run(work, folder, script):
    cwd = os.path.join(work, folder)
    print("[demo] running %s/%s" % (folder, script), flush=True)
    res = subprocess.run([sys.executable, script], cwd=cwd,  # nosec B603
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         universal_newlines=True, check=False)
    print(res.stdout)
    check("%s/%s exit status" % (folder, script), res.returncode == 0,
          str(res.returncode))
    return res.stdout


def numbers(text):
    return [float(x) for x in re.findall(r"-?\d+\.\d+", text)]


def section(text, title):
    """Return the numeric rows of the table that follows `title`."""
    block = text.split(title, 1)[1].split("------------------------------------------\n\n", 1)[0]
    rows = {}
    for line in block.splitlines():
        parts = line.split()
        if parts and parts[0] in ("Average", "Median", "Standard", "Max", "Min"):
            rows[parts[0]] = numbers(line)
    return rows


def landing_durations(folder):
    out = []
    for i in range(20):
        with open(os.path.join(folder, "run%d.csv" % i), newline="") as f:
            rows = list(csv.reader(f))[1:]
        t = [float(r[0]) for r in rows]
        alt = [-float(r[1]) for r in rows]
        out.append((t[-1] - t[0], alt[0], alt[-1]))
    return out


def main():
    work_root = os.environ.get("LOIHI_OUT_DIR") or tempfile.mkdtemp(prefix="loihi_demo_")
    work = os.path.join(work_root, "Loihi_Landing")
    if os.path.exists(work):
        shutil.rmtree(work)
    shutil.copytree(SRC, work)
    # remove the authors' pre-rendered figures so that they must be regenerated
    for fig in FIGS:
        os.remove(os.path.join(work, fig))
    reference = {}
    for folder in ("simulation", "drone-tests"):
        with open(os.path.join(work, folder, "output.txt")) as f:
            reference[folder] = f.read()

    outputs = {}
    for folder, script in SCRIPTS:
        outputs.setdefault(folder, "")
        outputs[folder] += run(work, folder, script)

    # 1. identical to the authors' bundled output.txt
    for folder in ("simulation", "drone-tests"):
        same = numbers(outputs[folder]) == numbers(reference[folder])
        check("%s statistics == bundled output.txt" % folder, same)

    # 2. paper Table III and Sec. IV-B/C
    sim = outputs["simulation"]
    hid = section(sim, "Hidden spikes sequence - Matching scores")
    outm = section(sim, "Output spikes sequence - Matching scores")
    hinf = section(sim, "Hidden infill")
    oinf = section(sim, "Output infill")
    check("hidden match mean 99.8% +- 0.3% (paper)",
          abs(hid["Average"][0] - 99.8) < 0.05 and abs(hid["Standard"][0] - 0.3) < 0.05,
          "%.2f%% +- %.2f%%" % (hid["Average"][0], hid["Standard"][0]))
    check("output match mean 99.7% +- 0.7% (paper)",
          abs(outm["Average"][0] - 99.7) < 0.06 and abs(outm["Standard"][0] - 0.7) < 0.05,
          "%.2f%% +- %.2f%%" % (outm["Average"][0], outm["Standard"][0]))
    check("match min hidden 97.9% / output 95.7% (paper)",
          abs(hid["Min"][0] - 97.9) < 0.05 and abs(outm["Min"][0] - 95.7) < 0.05,
          "%.2f%% / %.2f%%" % (hid["Min"][0], outm["Min"][0]))
    check("hidden infill mean 6.0% Loihi and PySNN (paper)",
          all(abs(v - 6.0) < 0.05 for v in hinf["Average"]),
          "Loihi %.2f%% PySNN %.2f%%" % tuple(hinf["Average"]))
    check("output infill mean 10.6-10.7% (paper)",
          all(10.55 <= v < 10.75 for v in oinf["Average"]),
          "Loihi %.2f%% PySNN %.2f%%" % tuple(oinf["Average"]))
    m = re.search(r"Average RMSE: ([\d.]+)\s+STD RMSE: ([\d.]+)", sim)
    rmse = (float(m.group(1)), float(m.group(2))) if m else (-1.0, -1.0)
    check("thrust RMSE 0.0050 +- 0.0069 g (paper)",
          rmse == (0.0050, 0.0069), "%.4f +- %.4f g" % rmse)
    pvals = re.findall(r"between infill distributions: ([\d.]+)", sim)
    check("two-sample KS p = 1.00 for both layers (paper)",
          pvals == ["1.00", "1.00"], ", ".join(pvals))
    fl = section(outputs["drone-tests"], "Output infill\t Loihi")
    check("flight output infill 13.6% +- 0.9% (paper)",
          abs(fl["Average"][0] - 13.6) < 0.05 and abs(fl["Standard"][0] - 0.9) < 0.05,
          "%.2f%% +- %.2f%% (19 runs, run 5 excluded by the script)"
          % (fl["Average"][0], fl["Standard"][0]))

    # 3. OptiTrack landings
    lands = landing_durations(os.path.join(work, "drone-tests", "optitrack_paparazzi_logs"))
    durs = sorted(d for d, _, _ in lands)
    in_range = sum(1 for d in durs if 6.0 <= d <= 8.0)
    print("[demo] landing durations [s]: " + " ".join("%.2f" % d for d in durs))
    check("20 landings from ~4 m, all end below 0.25 m",
          all(3.7 < a0 < 4.2 and a1 < 0.25 for _, a0, a1 in lands),
          "start %.2f-%.2f m" % (min(a for _, a, _ in lands), max(a for _, a, _ in lands)))
    check("median landing time within 6-8 s (paper: 'roughly 6-8 s')",
          6.0 <= durs[len(durs) // 2] <= 8.0,
          "median %.2f s, %d/20 in 6-8 s, range %.2f-%.2f s"
          % (durs[len(durs) // 2], in_range, durs[0], durs[-1]))

    check("figures regenerated (Fig. 5/6/7 sources, stats.png)",
          all(os.path.isfile(os.path.join(work, p))
              and os.path.getsize(os.path.join(work, p)) > 10000 for p in FIGS))
    print("[demo] outputs written to %s" % work)
    ok = all(checks)
    print("[demo] %d/%d checks passed" % (sum(checks), len(checks)))
    print("[demo] RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
