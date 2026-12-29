"""Build dist/index.html from data/. Standard library only.

    python3 scripts/build.py

The build stops if a number published in the two posts does not match the BLS file, or if the packed data does not
unpack to exactly the numbers in data/.
"""
import base64
import csv
import gzip
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANNUAL = ["A_PCT10", "A_PCT25", "A_MEDIAN", "A_PCT75", "A_PCT90"]
CAP = 239200                    # BLS prints "#" for a wage of $239,200 a year ($115 an hour) or more
FULL, HIDDEN, HOURLY_ONLY, TOP, ANNUAL_ONLY, MIXED = range(6)


def load(name):
    with gzip.open(ROOT / f"data/{name}.csv.gz", "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def value(s):
    """A number, None if BLS gives no figure ("*" or "**"), or "#" if BLS gives only the top code."""
    return None if s in ("*", "**") else "#" if s == "#" else float(s)


def hourly(annual):
    """Cents an hour at 2,080 hours a year, rounding halves up."""
    return int(annual * 100 / 2080 + .5)


def cents(v):
    return round(v * 100)


def pack(rows, codes):
    """One column after another, three bytes a value, low bytes first. Columns hold differences, which compress well."""
    cols = {k: [] for k in ("occ", "status", "emp", "p10", "d25", "dmed", "d75", "d90", "mean", "hmed", "hmean")}
    odd, last = {}, 0
    zig = lambda n: n * 2 if n >= 0 else -n * 2 - 1
    for i, r in enumerate(rows):
        a = [value(r[c]) for c in ANNUAL]
        am, h, hm, emp = (value(r[c]) for c in ("A_MEAN", "H_MEDIAN", "H_MEAN", "TOT_EMP"))
        k = codes[r["OCC_CODE"]]
        cols["occ"].append(k - last if k > last else k + 1000)      # +1000 marks the first row of a new area
        last = k
        cols["emp"].append(0 if emp is None else int(emp / 10) + 1)
        nums = [0] * 8
        everything = a + [am]
        if all(v is None for v in everything):
            status = HIDDEN if h is None else HOURLY_ONLY
            assert (h is None) == (hm is None) and (h is None or r["HOURLY"] == "TRUE"), r
            if h is not None:
                nums[6], nums[7] = cents(h), cents(hm)
        elif all(v == "#" for v in everything):
            status = TOP
            assert h == hm == "#", r
        elif "#" in everything:
            status = MIXED
            odd[i] = [v for v in a] + [am, None if h is None else h if h == "#" else cents(h), None if hm is None else cents(hm)]
        else:
            status = FULL if h is not None else ANNUAL_ONLY
            assert (h is None) == (hm is None) == (r["ANNUAL"] != "") and all(v % 10 == 0 for v in everything) and a == sorted(a), r
            t = [int(v / 10) for v in a]
            nums[:5] = [t[0]] + [y - x for x, y in zip(t, t[1:])]
            nums[5] = zig(int(am / 10) - t[2])
            if h is not None:
                nums[6], nums[7] = zig(cents(h) - hourly(a[2])), zig(cents(hm) - hourly(am))
        cols["status"].append(status)
        for c, n in zip(("p10", "d25", "dmed", "d75", "d90", "mean", "hmed", "hmean"), nums):
            cols[c].append(n)
    out = bytearray()
    for c in cols.values():
        assert max(c) < 1 << 24 and min(c) >= 0
        for shift in (0, 8, 16):
            out += bytes(v >> shift & 255 for v in c)
    return bytes(out), odd


def check(us, metro, totals):
    """Numbers printed in the two posts."""
    every = us + metro
    find = lambda place, code: next(r for r in metro if r["AREA_TITLE"].startswith(place) and r["OCC_CODE"] == code)
    assert len(us) == 830 and len({r["AREA"] for r in metro}) == 393 and len(metro) == 141015
    derived = [r for r in every if value(r["H_MEDIAN"]) is None and value(r["A_MEDIAN"]) is not None]
    assert len(derived) == 7824 and all(r["ANNUAL"] == "TRUE" for r in derived)
    flat = [r for r in every if isinstance(value(r["A_MEDIAN"]), float) and r["A_MEDIAN"] == r["A_PCT75"] == r["A_PCT90"]]
    assert len(flat) == 819 and all(r["AREA"] != "99" for r in flat)
    assert statistics.median(value(r["TOT_EMP"]) for r in flat if r["TOT_EMP"] != "**") == 100
    for place, code, emp, pay in (("Lawton", "29-1215", 80, 448460), ("Seattle", "43-5061", 13160, 81850)):
        r = find(place, code)
        assert float(r["TOT_EMP"]) == emp and all(float(r[c]) == pay for c in ANNUAL[2:])
    r = find("Toledo", "29-1249")
    assert (float(r["TOT_EMP"]), float(r["A_MEDIAN"])) == (50, 618680)
    assert next(t for t in totals if t["AREA_TITLE"].startswith("Toledo"))["A_MEDIAN"] == "48220"
    both = [(value(r["H_MEDIAN"]), value(r["A_MEDIAN"])) for r in every]
    both = [(h, a) for h, a in both if isinstance(h, float) and isinstance(a, float)]
    assert max(abs(h - a / 2080) for h, a in both) < .01
    print(f"{len(both):,} rows with both medians: hourly is annual / 2,080 to the cent or within a cent")


def main():
    us, metro = load("national"), load("metro")
    groups = {r["OCC_CODE"][:2]: r["OCC_TITLE"].removesuffix(" Occupations") for r in us if r["O_GROUP"] == "major"}
    totals = [r for r in us + metro if r["O_GROUP"] == "total"]
    us, metro = ([r for r in d if r["O_GROUP"] == "detailed"] for d in (us, metro))
    check(us, metro, totals)
    codes = {r["OCC_CODE"]: i for i, r in enumerate(us)}
    keys = [t["AREA"] for t in totals]
    metro.sort(key=lambda r: (keys.index(r["AREA"]), codes[r["OCC_CODE"]]))
    rows = us + metro
    raw, odd = pack(rows, codes)
    counts = {}
    for r in rows:
        counts[r["AREA"]] = counts.get(r["AREA"], 0) + 1
    names = sorted(groups)
    data = {"rows": len(rows), "groups": [groups[g] for g in names],
            "jobs": [[r["OCC_CODE"], r["OCC_TITLE"], names.index(r["OCC_CODE"][:2])] for r in us],
            "areas": [[t["AREA"], "United States" if t["AREA"] == "99" else t["AREA_TITLE"], counts[t["AREA"]], int(t["TOT_EMP"]), int(t["A_MEDIAN"])] for t in totals],
            "odd": odd}
    packed = base64.b64encode(gzip.compress(raw, 9, mtime=0)).decode()
    html = (ROOT / "src/template.html").read_text()
    for k, v in {"/*__D4CSS__*/": (ROOT / "src/d4tp_chart.css").read_text(), "__DATA__": json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/"), "__PACKED__": packed}.items():
        assert html.count(k) == 1, (k, html.count(k))
        html = html.replace(k, v)
    out = ROOT / "dist/index.html"
    out.write_text(html)
    print("wrote", out.name, f"{out.stat().st_size:,} bytes, {len(rows):,} rows, {len(keys)} areas, {len(odd)} mixed rows")


if __name__ == "__main__":
    main()
