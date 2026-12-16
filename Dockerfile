# Replication image for "Neuromorphic control for optic-flow-based landing of
# MAVs using the Loihi processor" (Dupeyroux et al., ICRA 2021).
#
# The repository holds the recorded logs (Loihi spikes/thrust, PySNN reference
# runs, OptiTrack/Paparazzi flight logs) and the Python scripts that turn them
# into the paper's Table III, Fig. 5-7 and the flight-test statistics. The SNN
# itself ran on Intel Loihi (NxSDK), which is not public; this image re-runs the
# analysis on the bundled logs, CPU only.
#
# Build:  docker build -t osrr/tudelft__loihi:demo .
# Run:    docker run --rm osrr/tudelft__loihi:demo
#         (add -e NVIDIA_VISIBLE_DEVICES=void on hosts whose default runtime is nvidia)
# Keep the regenerated figures and text outputs:
#         docker run --rm -e LOIHI_OUT_DIR=/out -v "$PWD/out:/out" \
#             osrr/tudelft__loihi:demo
#         (the /out folder must be writable by uid 1000)
#
# The demo prints "[demo] RESULT: PASS" when the regenerated statistics equal
# the bundled output.txt files and agree with the paper's numbers.
FROM python:3.8-slim-bullseye

# Era-appropriate versions: the scripts use np.float (removed in NumPy 1.24)
# and `import scipy` followed by scipy.stats (loaded via seaborn).
RUN pip install --no-cache-dir \
        numpy==1.19.5 scipy==1.5.4 pandas==1.1.5 \
        matplotlib==3.3.4 seaborn==0.11.0

ENV MPLBACKEND=Agg
WORKDIR /opt/loihi
COPY Loihi_Landing /opt/loihi/Loihi_Landing
COPY docker /opt/loihi/docker

RUN useradd -m -u 1000 demo
USER demo
CMD ["python3", "/opt/loihi/docker/run_demo.py"]
