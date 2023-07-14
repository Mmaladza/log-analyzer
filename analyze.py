import re, sys, argparse
from collections import Counter, defaultdict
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
            r["status"] = int(r["status"])
            r["size"]   = int(r["size"]) if r["size"] != "-" else 0
            records.append(r)
    return records

def human_bytes(n):
    for unit in ("B","KB","MB","GB"):
        if n < 1024: return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

def report(records, top=10, errors_only=False):
    if errors_only:
        records = [r for r in records if r["status"] >= 400]
    if not records:
        print("No records."); return
    total_bytes = sum(r["size"] for r in records)
    errors = sum(1 for r in records if r["status"] >= 400)
    print(f"Total requests : {len(records)}")
    print(f"Total bandwidth: {human_bytes(total_bytes)}")
    print(f"Error rate     : {100*errors/len(records):.1f}% ({errors})")
    status_c = Counter(r["status"] for r in records)
    print("\nStatus codes:")
    for code, cnt in sorted(status_c.items()):
        print(f"  {code}: {cnt}")
    ip_c = Counter(r["ip"] for r in records)
    print(f"\nTop {top} IPs:")
    for ip, cnt in ip_c.most_common(top):
        bw = human_bytes(sum(r["size"] for r in records if r["ip"] == ip))
        print(f"  {ip:20s} {cnt:6d} req  {bw}")
    path_c = Counter(r["path"] for r in records)
    print(f"\nTop {top} paths:")
    for path, cnt in path_c.most_common(top):
        print(f"  {path:50s} {cnt}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--errors", action="store_true")
    args = p.parse_args()
    records = parse(args.file)
    report(records, args.top, args.errors)

if __name__ == "__main__": main()
