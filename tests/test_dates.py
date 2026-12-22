from datetime import date

import pytest

from fmi.dates import resolve_run_date

# A fixed "today" so the tests give the same answer on any day.
TODAY = date(2026, 12, 15)


def test_empty_means_yesterday():
    assert resolve_run_date("", TODAY) == "2026-12-14"


def test_spaces_are_ignored():
    # The real bug: " 2026-12-14" reached the API and got 400 Bad Request.
    assert resolve_run_date(" 2026-12-14 ", TODAY) == "2026-12-14"


def test_only_spaces_means_yesterday():
    assert resolve_run_date("   ", TODAY) == "2026-12-14"


def test_yesterday_across_new_year():
    assert resolve_run_date("", date(2027, 1, 1)) == "2026-12-31"


def test_bad_date_fails():
    # Better to fail here with a clear error than to get a 400 from the API later.
    with pytest.raises(ValueError):
        resolve_run_date("2026-13-01", TODAY)

def test_days_back_2_means_day_before_yesterday():
    # The lookback run reloads the day before yesterday, once late arrival times are in.
    assert resolve_run_date("", TODAY, days_back=2) == "2026-12-13"


def test_days_back_ignored_when_date_given():
    # An explicit date always wins, so backfill and manual reruns stay exact.
    assert resolve_run_date("2026-12-01", TODAY, days_back=2) == "2026-12-01"


def test_days_back_below_1_fails():
    # 0 would load today, which hasn't finished yet.
    with pytest.raises(ValueError):
        resolve_run_date("", TODAY, days_back=0)
