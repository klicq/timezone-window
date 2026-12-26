"""Find consecutive working minutes shared across a UTC date."""

import argparse
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def minute(value):
    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value):
        raise ValueError(f"Expected a 24-hour clock, got {value}")
    return int(value[:2]) * 60 + int(value[-2:])


@dataclass(frozen=True)
class Shift:
    zone: ZoneInfo
    start: int
    end: int

    @classmethod
    def parse(cls, value):
        name, clocks = value.rsplit("@", 1)
        a, b = clocks.split("-")
        if a == b:
            raise ValueError("Start and end must differ")
        return cls(ZoneInfo(name), minute(a), minute(b))

    def includes(self, instant):
        local = instant.astimezone(self.zone)
        m = 60 * local.hour + local.minute
        if self.start < self.end:
            return self.start <= m < self.end
        return m >= self.start or m < self.end


def windows(day, shifts, duration=1):
    if duration <= 0 or not shifts:
        raise ValueError("Provide working hours and a positive meeting length")
    midnight = datetime.combine(day, time(), tzinfo=timezone.utc)
    start = None
    for step in range(1441):
        instant = midnight + timedelta(minutes=step)
        if step < 1440 and all(s.includes(instant) for s in shifts):
            if start is None:
                start = instant
        elif start is not None:
            if instant - start >= timedelta(minutes=duration):
                yield start, instant
            start = None


def display(t):
    return t.strftime("%a %H:%M %Z")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date", type=date.fromisoformat)
    parser.add_argument("shift", nargs="+", help="Zone@HH:MM-HH:MM")
    parser.add_argument("--minutes", type=int, default=30)
    args = parser.parse_args()
    try:
        shifts = [Shift.parse(value) for value in args.shift]
        available = list(windows(args.date, shifts, args.minutes))
    except (ValueError, ZoneInfoNotFoundError) as exc:
        parser.error(str(exc))
    if not available:
        print("No shared window on this UTC day.")
    for a, b in available:
        print(display(a), "to", display(b))
        for shift in shifts:
            print(" ", shift.zone.key, display(a.astimezone(shift.zone)), "to",
                  display(b.astimezone(shift.zone)))
