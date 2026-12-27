from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import clinics.slots as slots_module
from clinics.slots import Clinic, available_slots, day_slots

DUHOK = Clinic("DUH-1", "Afia Duhok", "Asia/Baghdad", time(8, 0), time(12, 0))
COXS_BAZAR = Clinic("CXB-2", "Afia Camp 2", "Asia/Dhaka", time(9, 0), time(13, 0))

MONDAY = date(2026, 11, 16)
FRIDAY = date(2026, 11, 20)


def test_first_slot_is_opening_time():
    slots = day_slots(DUHOK, MONDAY)
    assert slots[0].hour == 8 and slots[0].minute == 0


def test_slots_are_20_minutes_apart():
    slots = day_slots(DUHOK, MONDAY)
    assert (slots[1] - slots[0]).seconds == 20 * 60


def test_closed_on_friday():
    assert day_slots(DUHOK, FRIDAY) == []


def test_booked_slot_is_not_available():
    first = day_slots(DUHOK, MONDAY)[0]
    early_morning = datetime(2026, 11, 16, 6, 0)  # 06:00 local, before opening
    free = available_slots(DUHOK, MONDAY, booked={first}, now=early_morning)
    assert first not in free


# ---------------------------------------------------------------
# YOUR TESTS: add your three unusual inputs below.
# Example ideas: count the slots in one morning, a clinic in
# Bangladesh, or calling available_slots without `now`.
# Run with:  python -m pytest tests/test_slots.py -v
# ---------------------------------------------------------------


def local_times(slots):
    return [slot.time() for slot in slots]


def test_last_slot_finishes_at_closing_time():
    times = local_times(day_slots(DUHOK, MONDAY))
    assert times[-1] == time(11, 40)
    assert time(12, 0) not in times


def test_no_slot_runs_past_closing_when_hours_do_not_divide_evenly():
    clinic = Clinic("TST-1", "Test", "Asia/Baghdad", time(8, 0), time(9, 10))
    assert local_times(day_slots(clinic, MONDAY)) == [time(8, 0), time(8, 20), time(8, 40)]


def test_passed_slots_today_are_not_offered():
    clinic = Clinic("TST-2", "Test", "Asia/Baghdad", time(9, 0), time(16, 0))
    today = date(2026, 12, 27)
    now = datetime(2026, 12, 27, 14, 15, tzinfo=ZoneInfo("Asia/Baghdad"))
    times = local_times(available_slots(clinic, today, booked=set(), now=now))
    assert times[0] == time(14, 20)
    assert times[-1] == time(15, 40)


def test_now_from_another_timezone_is_converted_to_clinic_time():
    # The same moment, 11:10 in Dhaka, written in two other timezones.
    for now in (
        datetime(2026, 11, 16, 8, 10, tzinfo=ZoneInfo("Asia/Baghdad")),
        datetime(2026, 11, 16, 5, 10, tzinfo=timezone.utc),
    ):
        free = available_slots(COXS_BAZAR, MONDAY, booked=set(), now=now)
        assert local_times(free)[0] == time(11, 20)


def test_without_now_the_clinic_timezone_is_used(monkeypatch):
    class FixedClock(datetime):
        @classmethod
        def now(cls, tz=None):
            # 11:10 in Dhaka; without a timezone, a server in Baghdad sees 08:10.
            moment = datetime(2026, 11, 16, 5, 10, tzinfo=timezone.utc)
            if tz is None:
                return moment.astimezone(ZoneInfo("Asia/Baghdad")).replace(tzinfo=None)
            return moment.astimezone(tz)

    monkeypatch.setattr(slots_module, "datetime", FixedClock)
    free = available_slots(COXS_BAZAR, MONDAY, booked=set())
    assert local_times(free)[0] == time(11, 20)


def test_future_day_keeps_all_slots():
    now = datetime(2026, 11, 15, 23, 0, tzinfo=ZoneInfo("Asia/Baghdad"))
    free = available_slots(DUHOK, MONDAY, booked=set(), now=now)
    assert free == day_slots(DUHOK, MONDAY)


def test_slot_starting_exactly_now_is_kept_until_the_next_second():
    slot = day_slots(DUHOK, MONDAY)[3]
    assert slot in available_slots(DUHOK, MONDAY, booked=set(), now=slot)
    later = slot + timedelta(seconds=1)
    assert slot not in available_slots(DUHOK, MONDAY, booked=set(), now=later)
