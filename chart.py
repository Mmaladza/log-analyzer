import re
from collections import Counter

TIME_RE = re.compile(r"\[(\d{2})/\w+/\d{4}:(\d{2}):")

def hourly_chart(records):
    hours = Counter()
    for r in records:
        m = TIME_RE.search(r.get("time",""))
        if m: hours[int(m.group(2))] += 1
    if not hours: return
    peak = max(hours.values())
    width = 40
    print("\nHourly traffic:")
    for h in range(24):
        cnt = hours.get(h, 0)
        bar = "#" * int(cnt / peak * width) if peak else ""
        print(f"  {h:02d}:00  {bar:<40} {cnt}")
