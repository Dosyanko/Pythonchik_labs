import csv
import os
import subprocess
import sys

LAB3_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LAB3_ROOT not in sys.path:
    sys.path.insert(0, LAB3_ROOT)

VERSIONS = [
    ("v1-dict", "versions/v1_dict/main.py"),
    ("v2-class", "versions/v2_class/main.py"),
    ("v3-slots", "versions/v3_slots/main.py"),
    ("v4-chunks", "versions/v4_chunks/main.py"),
]
FILES = [
    ("m1m", 1_000_000),
    ("m10m", 10_000_000),
]
DATA_DIR = os.path.join(LAB3_ROOT, "data")
RESULTS_CSV = os.path.join(LAB3_ROOT, "bench", "results", "phases.csv")
PROF_DIR = os.path.join(LAB3_ROOT, "bench", "results")
RUNNER = os.path.join(LAB3_ROOT, "bench", "runner.py")


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(PROF_DIR, exist_ok=True)

    env = {**os.environ, "PYTHONPATH": LAB3_ROOT, "PHASE_TIMING": "1"}

    write_header = not os.path.exists(RESULTS_CSV)
    with open(RESULTS_CSV, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(
                [
                    "version",
                    "file",
                    "rows",
                    "run",
                    "phase_read_s",
                    "phase_parse_s",
                    "phase_agg_s",
                    "phase_out_s",
                    "wall_s",
                ]
            )

        for version_name, version_script in VERSIONS:
            script = os.path.join(LAB3_ROOT, version_script)
            prof_path = os.path.join(PROF_DIR, f"{version_name}.prof")

            for file_name, rows in FILES:
                data_path = os.path.join(DATA_DIR, f"{file_name}.txt")

                subprocess.run(
                    [sys.executable, script, data_path],
                    capture_output=True,
                    text=True,
                    timeout=600,
                    env=env,
                )

                for run in range(1, 6):
                    r = subprocess.run(
                        [sys.executable, script, data_path],
                        capture_output=True,
                        text=True,
                        timeout=600,
                        env=env,
                    )
                    if r.returncode != 0:
                        print(
                            f"ERROR {version_name} {file_name} run {run}: exit {r.returncode}",
                            flush=True,
                        )
                        continue

                    phases = {}
                    for token in r.stderr.strip().split():
                        if "=" in token:
                            k, v = token.split("=", 1)
                            phases[k] = float(v)

                    writer.writerow(
                        [
                            version_name,
                            file_name,
                            rows,
                            run,
                            phases.get("phase_read", ""),
                            phases.get("phase_parse", ""),
                            phases.get("phase_agg", ""),
                            phases.get("phase_out", ""),
                            phases.get("wall", ""),
                        ]
                    )
                    f.flush()
                    print(
                        f"{version_name} {file_name} run {run}: "
                        f"read={phases.get('phase_read', '?'):.3f}s "
                        f"parse={phases.get('phase_parse', '?'):.3f}s "
                        f"agg={phases.get('phase_agg', '?'):.3f}s "
                        f"out={phases.get('phase_out', '?'):.3f}s",
                        flush=True,
                    )

            data_path = os.path.join(DATA_DIR, "m10m.txt")
            print(f"cProfile {version_name} on m10m ...", flush=True)
            subprocess.run(
                [sys.executable, "-m", "cProfile", "-o", prof_path, script, data_path],
                capture_output=True,
                text=True,
                timeout=600,
                env=env,
            )
            print(f"  profile -> {prof_path}", flush=True)

    print(f"\nPhase results -> {RESULTS_CSV}")


if __name__ == "__main__":
    main()
