import sys
from line_profiler import profile

from .stats import StationStats


@profile
def main() -> None:
    if len(sys.argv) != 2:
        print("Invalid parameters.", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]
    stats: dict[bytes, StationStats] = {}

    try:
        with open(filepath, "rb") as f:
            for line in f:
                idx = line.find(b";")
                if idx == -1:
                    continue

                station = line[:idx]
                temp_int = int(float(line[idx + 1 :]) * 10)

                st = stats.get(station)
                if st is None:
                    st = StationStats()
                    st.update(temp_int)
                    stats[station] = st
                else:
                    st.update(temp_int)

    except (FileNotFoundError, IOError, PermissionError) as e:
        print(f"File opening error: {e}", file=sys.stderr)
        sys.exit(1)

    output = []
    for station in sorted(stats.keys()):
        st = stats[station]
        output.append(f"{station.decode('utf-8')};{st.format_tenths()}\n")

    sys.stdout.write("".join(output))


if __name__ == "__main__":
    main()
