"""Cut the BLS workbook down to the rows this project uses. Standard library only; takes a few minutes.

BLS publishes the file at https://www.bls.gov/oes/tables.htm ("All data", May 2025). Unzip it and run:

    python3 scripts/extract.py path/to/all_data_M_2025.xlsx

Writes the rows as BLS published them, flags included (nothing is changed or filled in):
    data/national.csv.gz   all jobs, the major groups, and every detailed occupation, for the United States
    data/metro.csv.gz      all jobs and every detailed occupation for every metropolitan area
"""
import csv
import gzip
import io
import re
import sys
import zipfile
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = ["AREA", "AREA_TITLE", "OCC_CODE", "OCC_TITLE", "O_GROUP", "TOT_EMP", "EMP_PRSE", "H_MEAN", "A_MEAN", "MEAN_PRSE",
        "H_PCT10", "H_PCT25", "H_MEDIAN", "H_PCT75", "H_PCT90", "A_PCT10", "A_PCT25", "A_MEDIAN", "A_PCT75", "A_PCT90", "ANNUAL", "HOURLY"]
CELL = re.compile(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', re.S)
VALUE = re.compile(r"<v>(.*?)</v>", re.S)


def tidy(v):
    """Excel stores 67.07 as 67.069999999999993. Write it the way BLS shows it."""
    return f"{round(float(v), 2):.10g}" if re.fullmatch(r"\d+\.\d{4,}(E-?\d+)?", v) else v


def rows(path):
    z = zipfile.ZipFile(path)
    text = z.read("xl/sharedStrings.xml").decode()
    strings = [unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", s, re.S))) for s in re.findall(r"<si>(.*?)</si>", text, re.S)]
    head, buf = None, ""
    with z.open("xl/worksheets/sheet1.xml") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            buf += chunk.decode("latin-1")          # the sheet itself is plain ASCII; words sit in sharedStrings
            parts = buf.split("</row>")
            buf = parts.pop()
            for part in parts:
                r = {}
                for col, attrs, body in CELL.findall(part):
                    v = VALUE.search(body or "")
                    if v:
                        r[col] = strings[int(v[1])] if 't="s"' in attrs else tidy(v[1])
                if head is None:
                    head = r
                else:
                    yield {name: r.get(col, "") for col, name in head.items()}


def main():
    out = {}
    for name in ("national", "metro"):
        f = io.TextIOWrapper(gzip.GzipFile(ROOT / f"data/{name}.csv.gz", "wb", mtime=0), encoding="utf-8", newline="")
        out[name] = (f, csv.DictWriter(f, KEEP, extrasaction="ignore"))
        out[name][1].writeheader()
    n = {"all": 0, "national": 0, "metro": 0}
    for r in rows(sys.argv[1]):
        n["all"] += 1
        if r["I_GROUP"] != "cross-industry" or r["O_GROUP"] not in ("total", "major", "detailed"):
            continue
        name = {"1": "national", "4": "metro"}.get(r["AREA_TYPE"])
        if name and r["OWN_CODE"] == "1235" and not (name == "metro" and r["O_GROUP"] == "major"):
            out[name][1].writerow(r)
            n[name] += 1
    for f, _ in out.values():
        f.close()
    print(n)


if __name__ == "__main__":
    main()
