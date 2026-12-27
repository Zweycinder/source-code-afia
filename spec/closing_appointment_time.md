# Spec: Fix Appointment Slot Availability at Closing Time and for Past Hours

## Goal
Fix slot generation logic so patients are never offered slots at or after clinic closing time, nor slots that have already passed on the current day.

## Context
* Slot availability calculation modules in Alfi clinics/slots.py
* Existing slot unit tests in `tests/`.
* All time comparisons must handle local clinic timezones properly.

## Behaviour
* **Closing Time Rule:** If Duhok clinic hours are 09:00 to 16:00 with 30-minute slots, the last valid slot must be 15:30. A slot at 16:00 must **not** be offered.
* **Past Time Rule:** If the current local time is 14:15 on 2026-12-27, any slot before 14:15 (e.g., 09:00, 10:00, 14:00) on 2026-12-27 must be excluded.
* **Future Dates:** Retain all valid operating slots up to closing time.

## Limits
* Do not modify existing appointment database tables or models.
* Do not change clinic configuration structure unless necessary.
* Ask before adding external date/time libraries.

## Acceptance Criteria
- [ ] No slot starts at or after clinic closing time.
- [ ] No slot prior to the current execution timestamp is offered for today's date.
- [ ] Existing valid booking tests continue to pass without regression.

## Checks
Run: `pytest`