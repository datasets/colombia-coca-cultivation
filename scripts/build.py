"""Build hectares of coca grown in Colombia by municipality, department and country, every year since 2001, from the
Ministry of Justice dataset acs4-3wgp on datos.gov.co (UNODC SIMCI satellite monitoring).

Writes data/national.csv, data/departments.csv and data/municipalities.csv, and puts the source's last update date in
datapackage.json (the portal's terms ask for it). Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import json
import re
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.datos.gov.co"
CSV_URL = SITE + "/resource/acs4-3wgp.csv?$limit=5000&$order=codmpio"
RECORD_URL = SITE + "/api/views/acs4-3wgp.json"
SMALL = {"de", "del", "la", "las", "los", "y", "el"}
DISTRICT = "(Cor. Departamental)"  # corregimiento departamental: an area outside any municipality


def fetch(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"})
            return urllib.request.urlopen(req, timeout=120).read().decode("utf-8")
        except urllib.error.HTTPError:
            raise  # a refusal is final
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))


def title(name):
    """SAN JOSÉ DEL GUAVIARE -> San José del Guaviare; text already in brackets keeps its own capitals."""
    head, sep, tail = " ".join(name.split()).partition("(")
    words = [w if i and w in SMALL else "-".join(p.capitalize() for p in w.split("-"))
             for i, w in enumerate(head.lower().split(" "))]
    return " ".join(words) + sep + tail


def num(d):
    """Plain number, no trailing zeros."""
    s = f"{d:.2f}".rstrip("0").rstrip(".")
    return s


def main():
    record = json.loads(fetch(RECORD_URL))
    assert record["licenseId"] == "CC_40_BY_SA", record["licenseId"]
    updated = datetime.fromtimestamp(record["rowsUpdatedAt"], timezone.utc).date().isoformat()
    rows = list(csv.DictReader(io.StringIO(fetch(CSV_URL))))
    head = list(rows[0])
    assert head[:4] == ["coddepto", "departamento", "codmpio", "municipio"], head
    years = [int(c[1:]) for c in head[4:] if re.fullmatch(r"_20\d\d", c)]
    assert len(years) == len(head) - 4 and years == list(range(2001, years[-1] + 1)) and years[-1] >= 2024, head
    codes = [r["codmpio"] for r in rows]
    assert len(rows) >= 300 and len(set(codes)) == len(codes), len(rows)
    assert all(re.fullmatch(r"\d{5}", r["codmpio"]) and r["codmpio"][:2] == r["coddepto"] for r in rows)

    # Fields under 0.25 ha were not counted until the 2010 survey (UNODC), so figures to 2009 are a separate series.
    small = lambda y: "not counted" if y < 2010 else "counted"
    departments, municipalities, dept_sum, dept_n = {}, [], defaultdict(Decimal), defaultdict(int)
    for r in sorted(rows, key=lambda r: r["codmpio"]):
        assert departments.setdefault(r["coddepto"], title(r["departamento"])) == title(r["departamento"])
        district = DISTRICT in r["municipio"]
        name = title(r["municipio"].replace(DISTRICT, ""))
        for y in years:
            raw = (r[f"_{y}"] or "").strip()
            v = Decimal(raw) if raw else None
            assert v is None or 0 <= v < 100000, (r["codmpio"], y, raw)
            if v:
                dept_sum[r["coddepto"], y] += v
                dept_n[r["coddepto"], y] += 1
            municipalities.append([y, r["coddepto"], departments[r["coddepto"]], r["codmpio"], name,
                                   "district" if district else "municipality", "" if v is None else num(v), small(y)])
    municipalities.sort(key=lambda r: (r[0], r[3]))

    national, by_dept = [], []
    for y in years:
        total = sum(dept_sum[d, y] for d in departments)
        grown = [d for d in departments if dept_n[d, y]]
        national.append([y, num(total), sum(dept_n[d, y] for d in departments), len(grown), small(y)])
        for d in sorted(departments):
            v = dept_sum[d, y]
            by_dept.append([y, d, departments[d], num(v) if dept_n[d, y] else "", dept_n[d, y],
                            f"{v / total * 100:.2f}" if dept_n[d, y] else "", small(y)])
    # UNODC's published totals (report of June 2026, rounded to whole hectares); 2% leaves room for small revisions.
    totals = {r[0]: float(r[1]) for r in national}
    for y, published in {2010: 61811, 2013: 48189, 2016: 146140, 2020: 142784, 2023: 252572, 2024: 261386}.items():
        assert abs(totals[y] / published - 1) < 0.02, (y, totals[y], published)

    (ROOT / "data").mkdir(exist_ok=True)
    for name, header, out in [
        ("national", ["year", "coca_hectares", "municipalities_with_coca", "departments_with_coca", "small_fields"], national),
        ("departments", ["year", "department_code", "department", "coca_hectares", "municipalities_with_coca",
                         "share_of_national_percent", "small_fields"], by_dept),
        ("municipalities", ["year", "department_code", "department", "municipality_code", "municipality", "area_type",
                            "coca_hectares", "small_fields"], municipalities)]:
        with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(out)

    package = ROOT / "datapackage.json"
    d = json.loads(package.read_text(encoding="utf-8"))
    d["sources"][0]["title"] = re.sub(r"last updated \d{4}-\d\d-\d\d", f"last updated {updated}", d["sources"][0]["title"])
    package.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} areas, {len(departments)} departments, {years[0]}-{years[-1]}, source updated {updated}")


if __name__ == "__main__":
    main()
