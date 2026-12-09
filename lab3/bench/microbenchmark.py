import os
import sys
import timeit

LAB3_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LAB3_ROOT not in sys.path:
    sys.path.insert(0, LAB3_ROOT)

from versions_stats.stats import StationStats as StatsPlain
from versions_stats.stats_slots import StationStats as StatsSlots


def bench_update(cls, n=1_000_000):
    s = cls(15)
    values = [10, -5, 20, 0, 30, -10, 5, 15, 25, -3] * (n // 10 + 1)

    def run():
        for v in values[:n]:
            s.update(v)

    run()
    s = cls(15)

    times = timeit.repeat(
        lambda: [s.update(v) for v in values[:n]],
        repeat=7,
        number=1,
    )
    return min(times) / n * 1e9


def main():
    print("Microbenchmark: StationStats update() (ns per call)")
    print("=" * 50)
    ns_plain = bench_update(StatsPlain)
    ns_slots = bench_update(StatsSlots)
    print(f"{'StationStats (no __slots__)':35s} {ns_plain:8.2f} ns/call")
    print(f"{'StationStats (__slots__)':35s} {ns_slots:8.2f} ns/call")
    diff = ns_slots - ns_plain
    pct = 100 * diff / ns_plain
    print()
    print(f"Difference (__slots__ - plain): {diff:+.2f} ns/call ({pct:+.2f}%)")


if __name__ == "__main__":
    main()
