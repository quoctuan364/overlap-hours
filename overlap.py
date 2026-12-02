"""Find a meeting slot across availability windows in local time."""
import argparse
from datetime import datetime, time, timedelta, timezone
import json
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

UTC = timezone.utc
STEP = timedelta(minutes=15)


def solve(spec):
    start = datetime.fromisoformat(spec["start_utc"])
    if start.utcoffset() != timedelta(0) or start.second or start.microsecond or start.minute % 15:
        raise ValueError("start_utc must be a UTC timestamp on a 15-minute boundary")
    duration = spec["duration_minutes"]
    if type(duration) is not int or not 15 <= duration <= 480 or duration % 15:
        raise ValueError("duration_minutes must be 15–480 in 15-minute increments")
    people = []
    names = set()
    for row in spec["people"]:
        name = row["name"].strip()
        begin = time.fromisoformat(row["from"])
        end = time.fromisoformat(row["to"])
        weekdays = set(row.get("weekdays", [0, 1, 2, 3, 4]))
        if not name or name in names or begin.tzinfo or end.tzinfo or begin >= end:
            raise ValueError("Use unique names and local, same-day availability windows")
        if not weekdays or weekdays - set(range(7)):
            raise ValueError("Weekdays must use Monday=0 through Sunday=6")
        if end.second or begin.second or end.microsecond or begin.microsecond or end.minute % 15 or begin.minute % 15:
            raise ValueError("Availability must use 15-minute boundaries")
        names.add(name)
        people.append((name, ZoneInfo(row["timezone"]), begin, end, weekdays))
    if not people:
        raise ValueError("Add at least one participant")
    slots = []
    for n in range(7 * 24 * 4 - duration // 15 + 1):
        instant = start.astimezone(UTC) + n * STEP
        finish = instant + timedelta(minutes=duration)
        rows = []
        for name, zone, begin, end, weekdays in people:
            local = instant.astimezone(zone)
            local_end = finish.astimezone(zone)
            # Check the entire interval, including the minutes on either side of a DST change.
            available = all(
                (current := (instant + timedelta(minutes=i)).astimezone(zone)).weekday() in weekdays
                and begin <= current.time() < end
                for i in range(duration)
            )
            rows.append((name, local, local_end, available))
        slots.append((sum(row[3] for row in rows), instant, rows))
    return max(slots, key=lambda slot: slot[0]), len(people)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path)
    args = parser.parse_args()
    try:
        (count, instant, rows), total = solve(json.loads(args.schedule.read_text(encoding="utf-8-sig")))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, OverflowError, ZoneInfoNotFoundError) as error:
        parser.exit(2, f"Invalid schedule: {error}\n")
    if count == total:
        print("Everyone is available.")
    else:
        print(f"No unanimous slot in the next seven days. Best coverage: {count}/{total}.")
    print(f"Proposed start: {instant:%a %d %b %H:%M UTC}")
    for name, begin, end, available in rows:
        print(f"{name:12} {begin:%a %d %b %H:%M %z} -> {end:%a %d %b %H:%M %z}  "
              f"{'available' if available else 'outside availability'}")


if __name__ == "__main__":
    main()

