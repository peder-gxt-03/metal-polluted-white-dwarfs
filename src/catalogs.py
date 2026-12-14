"""Read the four archival CSVs without an astronomy or data-frame dependency.

From the project directory, run ``python -m src.catalogs``.
"""

import csv
from collections import Counter
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_table(filename: str) -> list[dict[str, str]]:
    """Load a table as strings, preserving identifiers, order and legacy labels.

    Give the unnamed SDSS export index a useful label in memory. The file on
    disk still has its original header, quoting, row numbering and encoding.
    """
    with (DATA_DIR / filename).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames and reader.fieldnames[0] == "":
            reader.fieldnames[0] = "row_id"
        return list(reader)


def sdss_key(row: dict[str, str]) -> tuple[int, int, int]:
    """Read (plate, MJD, fiber) from either of the two historical SDSS formats."""
    if "P-M-F" in row:
        plate, mjd, fiber = row["P-M-F"].split("-")
    else:
        plate, mjd, fiber = row["plate"], row["mjd"], row["fiberID"]
    return int(plate), int(mjd), int(fiber)


def lamost_counts(rows: list[dict[str, str]]) -> tuple[int, int, int]:
    """Count associations, distinct observations and distinct WDJ names."""
    return len(rows), len({r["obsid"] for r in rows}), len({r["WDJ_name"] for r in rows})


def main() -> None:
    """Summarize saved rows. No spectra are downloaded or reclassified."""
    for name in ("lamost_preliminary", "lamost_candidates"):
        rows, observations, names = lamost_counts(read_table(name + ".csv"))
        print(f"{name}: {rows:,} rows / {observations:,} obsids / {names:,} WDJ names")

    candidates = read_table("sdss_candidates.csv")
    print(f"sdss_candidates: {len(candidates)} rows / {len(set(map(sdss_key, candidates)))} spectra")
    reference = read_table("sdss_reference.csv")
    counts = Counter(row["type"] for row in reference)
    print(f"sdss_reference: {len(reference)} spectra (separate literature sample)")
    for label, count in counts.most_common():
        meaning = " (fit failed)" if label == "False1" else ""
        print(f"  {label}: {count}{meaning}")


if __name__ == "__main__":
    main()
