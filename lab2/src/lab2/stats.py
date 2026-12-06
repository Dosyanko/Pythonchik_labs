from __future__ import annotations


def round_tenths_float(n: float) -> float:
    if n >= 0:
        return int(n * 10 + 0.5) / 10
    return int(n * 10 - 0.5) / 10


def rounding(total: int, count: int) -> int:
    return (2 * total + count) // (2 * count)


class StationStats:
    __slots__ = ("_min", "_max", "_sum", "_count")

    def __init__(self) -> None:
        self._min: float | int | None = None
        self._max: float | int | None = None
        self._sum: float | int = 0
        self._count: int = 0

    def update(self, value: float | int) -> None:
        if self._count == 0:
            self._min = value
            self._max = value
            self._sum = value
            self._count = 1
        else:
            if value < self._min:
                self._min = value
            if value > self._max:
                self._max = value
            self._sum += value
            self._count += 1

    def merge(self, other: StationStats) -> None:
        if other._count == 0:
            return

        if self._count == 0:
            self._min = other._min
            self._max = other._max
            self._sum = other._sum
            self._count = other._count
            return

        if other._min is not None and (self._min is None or other._min < self._min):
            self._min = other._min
        if other._max is not None and (self._max is None or other._max > self._max):
            self._max = other._max

        self._sum += other._sum
        self._count += other._count

    @property
    def min(self) -> float | int | None:
        return self._min

    @property
    def max(self) -> float | int | None:
        return self._max

    @property
    def count(self) -> int:
        return self._count

    @property
    def mean(self) -> float:
        if self._count == 0:
            return 0.0
        if isinstance(self._sum, int) and not isinstance(self._sum, bool):
            return rounding(self._sum, self._count)
        return round_tenths_float(self._sum / self._count)

    def format_tenths(self) -> str:
        min_v = 0 if self._min is None else self._min
        max_v = 0 if self._max is None else self._max
        mean_v = int(self.mean)
        return f"{min_v / 10:.1f};{mean_v / 10:.1f};{max_v / 10:.1f}"

    def __repr__(self) -> str:
        min_v = 0.0 if self._min is None else self._min
        max_v = 0.0 if self._max is None else self._max
        return f"{min_v};{self.mean};{max_v}"
