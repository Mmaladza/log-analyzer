import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import tempfile
from pathlib import Path
from analyze import parse, summarize

SAMPLE = '''127.0.0.1 - - [01/Jan/2023:12:00:01 +0000] "GET /index.html HTTP/1.1" 200 1234
10.0.0.1 - - [01/Jan/2023:12:00:02 +0000] "POST /api/data HTTP/1.1" 404 56
127.0.0.1 - - [01/Jan/2023:12:00:03 +0000] "GET /about.html HTTP/1.1" 200 890
'''

def make_log():
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False)
    tmp.write(SAMPLE); tmp.close()
    return tmp.name

def test_parse():
    path = make_log()
    records = parse(path)
    assert len(records) == 3
    assert records[0]["ip"] == "127.0.0.1"
    assert records[1]["status"] == 404
    os.unlink(path)

def test_summarize():
    path = make_log()
    records = parse(path)
    s = summarize(records)
    assert s["total_requests"] == 3
    assert s["error_count"] == 1
    assert round(s["error_rate"]) == 33
    os.unlink(path)

if __name__ == "__main__":
    test_parse(); test_summarize()
    print("All tests passed.")
