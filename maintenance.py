"""Build a dated planning guide for distributed teams."""
from datetime import date, timedelta
from pathlib import Path

from overlap import Shift, windows

TEAMS = (
    ("London and Bengaluru", "Europe/London@09:00-17:00", "Asia/Kolkata@09:00-18:00"),
    ("New York and London", "America/New_York@09:00-17:00", "Europe/London@09:00-17:00"),
    ("San Francisco and New York", "America/Los_Angeles@09:00-17:00", "America/New_York@09:00-17:00"),
    ("Tokyo and Sydney", "Asia/Tokyo@09:00-17:00", "Australia/Sydney@09:00-17:00"),
)


def local_range(a, b, shift):
    start, end = a.astimezone(shift.zone), b.astimezone(shift.zone)
    return f"{start:%a %d %b %H:%M} – {end:%H:%M %Z}"


def forecast(day, shifts, horizon=14):
    """Ignore windows falling on a weekend for any participant."""
    for offset in range(horizon):
        for start, end in windows(day + timedelta(days=offset), shifts, duration=30):
            if all(start.astimezone(s.zone).weekday() < 5 for s in shifts):
                yield start, end


def update(day: date):
    last = day + timedelta(days=13)
    lines = [
        "# Shared meeting hours", "",
        f"UTC dates from {day} through {last}. Each table shows the same shared block "
        "on both local clocks. Weekends are excluded. Public holidays are not modeled.",
    ]
    total = 0
    for title, first, second in TEAMS:
        pair = [Shift.parse(first), Shift.parse(second)]
        lines += ["", "## " + title, "", f"Working hours: {first} and {second}.", "",
                  f"| {pair[0].zone.key} | {pair[1].zone.key} | Minutes |", "| --- | --- | ---: |"]
        for a, b in forecast(day, pair):
            minutes = int((b-a).total_seconds() // 60)
            lines.append(f"| {local_range(a,b,pair[0])} | {local_range(a,b,pair[1])} | {minutes} |")
            total += 1
    Path("meetings.md").write_bytes(("\n".join(lines) + "\n").encode())
    return ["meetings.md"], f"Map {total} shared working windows across four teams through {last}"


if __name__ == "__main__":
    update(date.today())
