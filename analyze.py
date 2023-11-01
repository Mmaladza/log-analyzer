import re, sys, json, argparse
from collections import Counter
from pathlib import Path

LOG_RE = re.compile(
    r'(?P<ip>[\d.]+) - - \[(?P<time>[^\]]+)\] "(?P<method>\w+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\d+|-)'
)

def parse(filepath):
    records = []
    for line in Path(filepath).read_text(errors="replace").splitlines():
        m = LOG_RE.match(line)
        if m:
            r = m.groupdict()
            r["status"] = int(r["status"]); r["size"] = int(r["size"]) if r["size"] != "-" else 0
            records.append(r)
    return records

def human_bytes(n):
    for u in ("B","KB","MB","GB"):
        if n < 1024: return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"

def summarize(records, top=10):
    total_bytes = sum(r["size"] for r in records)
    errors = sum(1 for r in records if r["status"] >= 400)
    return {
        "total_requests": len(records),
        "total_bandwidth": total_bytes,
        "error_count": errors,
        "error_rate": round(100*errors/len(records), 2) if records else 0,
        "status_codes": dict(sorted(Counter(r["status"] for r in records).items())),
        "top_ips": [{"ip": ip, "requests": cnt} for ip, cnt in Counter(r["ip"] for r in records).most_common(top)],
        "top_paths": [{"path": p, "requests": cnt} for p, cnt in Counter(r["path"] for r in records).most_common(top)],
    }

def report_text(s, top=10):
    print(f"Requests : {s['total_requests']}")
    print(f"Bandwidth: {human_bytes(s['total_bandwidth'])}")
    print(f"Errors   : {s['error_rate']}%")
    print("\nStatus codes:")
    for code, cnt in s["status_codes"].items(): print(f"  {code}: {cnt}")
    print(f"\nTop IPs:")
    for e in s["top_ips"]: print(f"  {e['ip']:20s} {e['requests']}")
    print(f"\nTop paths:")
    for e in s["top_paths"]: print(f"  {e['path']:50s} {e['requests']}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--errors", action="store_true")
    p.add_argument("--format", choices=["text","json"], default="text")
    args = p.parse_args()
    records = parse(args.file)
    if args.errors: records = [r for r in records if r["status"] >= 400]
    s = summarize(records, args.top)
    if args.format == "json": print(json.dumps(s, indent=2))
    else: report_text(s)

if __name__ == "__main__": main()
