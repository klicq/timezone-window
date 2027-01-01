# Timezone Window

Find shared working hours across time zones, with daylight saving and overnight shifts.

Open the [two-week meeting guide](meetings.md) for four pairs of cities.
Each row translates a shared weekday window into both local times.
GitHub Actions refreshes the guide on selected days. Run `python maintenance.py`
to rebuild it for today or edit `TEAMS` for your own daytime shifts.

Find time for a 45-minute meeting between London and Bengaluru.

```sh
python overlap.py 2026-01-05 Europe/London@09:00-17:00 Asia/Kolkata@09:00-18:00 --minutes 45
```

The shared window runs from 09:00 to 12:30 UTC that day. Add more shifts to
include other participants. An end earlier than the start means an overnight shift.

The search scans real UTC minutes and checks each local wall clock. This handles
both missing and repeated hours. Windows stop at the UTC day boundary.
Shifts repeat every day, including weekends. On machines without an IANA time zone
database, install one using `python -m pip install tzdata`.

## Tests

Run `python3 -m unittest -v` in the project directory with Python 3.11+.
