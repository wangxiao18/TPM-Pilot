"""Factory calendar utilities"""
from datetime import date, timedelta
from typing import Optional


class FactoryCalendar:
    """Manages factory working days, shifts, and holidays"""

    def __init__(
        self,
        holidays: Optional[set[str]] = None,
        workdays_per_week: int = 5,
        extra_workdays: Optional[set[str]] = None,
    ):
        self.holidays = holidays or set()
        self.extra_workdays = extra_workdays or set()
        self.workdays_per_week = workdays_per_week

    def is_workday(self, d: date) -> bool:
        iso = d.isoformat()
        if iso in self.extra_workdays:
            return True
        if iso in self.holidays:
            return False
        if self.workdays_per_week == 5:
            return d.weekday() < 5  # Mon-Fri
        elif self.workdays_per_week == 6:
            return d.weekday() < 6  # Mon-Sat
        return True

    def count_workdays(self, start: date, end: date) -> int:
        """Count workdays between two dates (inclusive)"""
        count = 0
        current = start
        while current <= end:
            if self.is_workday(current):
                count += 1
            current += timedelta(days=1)
        return count

    def add_workdays(self, start: date, days: int) -> date:
        """Add N workdays to a date"""
        current = start
        remaining = days
        while remaining > 0:
            current += timedelta(days=1)
            if self.is_workday(current):
                remaining -= 1
        return current

    def subtract_workdays(self, end: date, days: int) -> date:
        """Subtract N workdays from a date"""
        current = end
        remaining = days
        while remaining > 0:
            current -= timedelta(days=1)
            if self.is_workday(current):
                remaining -= 1
        return current

    def get_year_summary(self, year: int) -> dict:
        """Return a summary of working days for a year"""
        start = date(year, 1, 1)
        end = date(year, 12, 31)
        total_workdays = self.count_workdays(start, end)
        total_holidays = sum(
            1 for m in range(1, 13)
            for d in range(1, 32)
            if date(year, m, d).isoformat() in self.holidays
        )
        return {
            "year": year,
            "total_workdays": total_workdays,
            "total_holidays": total_holidays,
            "total_calendar_days": (end - start).days + 1,
        }
