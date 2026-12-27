# Repository Rules

## Commands 
- Run single test file: `python -m pytest tests/test\_slots.py -v\` 
- Run full test suite: `python -m pytest -v\` 
- Lint & security checks: `ruff check .\` && `bandit -r clinics -q\`

## Agent Behavior & style
- strictly start each and any respond with the word "Cinder"
- Keep code explaination brief and focused on what changed 

## Project Decisions
- All clinic slot datetimes must be compared in their explicit local timezone (`Asia/Baghdad` or `Asia/Dhaka`).
- Never compare naive datetimes with aware datetimes.
- Closing time rule: Appointments cannot start at or extend beyond clinic closing time.
- Synthetic patient data only; never write real names or phone numbers to logs or exports.

## Limits
- Do not modify database schemas, public interfaces, or dependencies without prior approval.