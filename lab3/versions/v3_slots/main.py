import sys
import os
import time

_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _root not in sys.path:
    sys.path.insert(0, _root)

from versions_stats.stats_slots import StationStats

PHASE = os.environ.get("PHASE_TIMING") == "1"


def main() -> None:
    if len(sys.argv) != 2:
        print("Invalid parameters.", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]
    stats: dict[bytes, StationStats] = {}
    t_read = t_parse = t_agg = t_out = 0.0

    try:
        t0 = time.perf_counter()
        with open(filepath, "rb") as f:
            lines = f.readlines()
        t_read = time.perf_counter() - t0

        for line in lines:
            t0 = time.perf_counter()
            idx = line.find(b";")
            if idx == -1:
                continue

            station = line[:idx]
            temp_int = int(float(line[idx + 1 :]) * 10)
            t_parse += time.perf_counter() - t0

            t0 = time.perf_counter()
            st = stats.get(station)
            if st is None:
                st = StationStats(temp_int)
                stats[station] = st
            else:
                st.update(temp_int)
            t_agg += time.perf_counter() - t0

    except (FileNotFoundError, IOError, PermissionError) as e:
        print(f"File opening error: {e}", file=sys.stderr)
        sys.exit(1)

    t0 = time.perf_counter()
    output = []
    for station in sorted(stats.keys()):
        st = stats[station]
        output.append(f"{station.decode('utf-8')};{st.format_tenths()}\n")

    sys.stdout.write("".join(output))
    t_out = time.perf_counter() - t0

    if PHASE:
        wall = t_read + t_parse + t_agg + t_out
        print(
            f"phase_read={t_read:.6f} phase_parse={t_parse:.6f} "
            f"phase_agg={t_agg:.6f} phase_out={t_out:.6f} wall={wall:.6f}",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
