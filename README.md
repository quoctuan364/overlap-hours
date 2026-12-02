# Overlap Hours

Find the earliest seven-day meeting slot that fits everyone's local availability. If none fits, see the earliest slot with maximum attendance and who would be outside their window.

Run with Python 3.10 or newer.

```
python -m pip install -r requirements.txt
python overlap.py sample.json
```

The input sets a UTC search start, meeting duration in minutes, and a name, IANA time zone, and same-day availability window for each person. Optional `weekdays` uses Monday = 0 through Sunday = 6 and defaults to weekdays. Times and duration use 15-minute increments. The planner checks the actual elapsed meeting interval minute by minute in each time zone. It ranks by maximum availability, then earliest UTC time. The output is a suggestion and does not create invitations.

The demo uses fictional participants. It supports one recurring window per person. It does not connect to any calendar and does not account for preferences inside an available window.

OpenAI Codex generated this project and demo materials. Python and IANA time-zone data power the planner. No models are called at runtime.

