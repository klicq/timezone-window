from datetime import date
import unittest
from overlap import Shift, windows


class OverlapTests(unittest.TestCase):
    def test_half_hour_offset(self):
        shifts = [Shift.parse("Asia/Kolkata@09:00-18:00"), Shift.parse("Europe/London@09:00-17:00")]
        [(a,b)] = windows(date(2026, 1, 5), shifts)
        self.assertEqual((a.hour, b.hour, b.minute), (9,12,30))

    def test_night(self):
        shift = Shift.parse("UTC@22:00-04:00")
        self.assertEqual(len(list(windows(date(2026,6,1), [shift], 180))), 1)

    def test_dst(self):
        shift = Shift.parse("America/New_York@01:00-03:00")
        for day, hours in [(date(2026,3,8), 1), (date(2026,11,1), 3)]:
            [(a,b)] = windows(day, [shift])
            self.assertEqual((b-a).total_seconds(), 3600*hours)
