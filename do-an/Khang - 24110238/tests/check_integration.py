"""Exercise TV3 with TV1 HashTable, TV2 Heap, and TV4 CLI, storage, and RecentBuffer.

By default, load the modules and CSVs from the sibling team directories.
Use --tv2-src to point to the Heap source in a tv2-heap checkout if needed.
"""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def check_csv(csv_path, row_count, *, cli, storage, engine, patient_type):
    rows = storage.load(csv_path)
    by_id = {row["id"]: row for row in rows}
    assert len(rows) == len(by_id) == row_count
    assert {row["urgency"] for row in rows} == set(range(1, 6))
    assert [row["seq"] for row in rows] == list(range(1, row_count + 1))
    assert cli.nap_du_lieu(engine, csv_path) == row_count

    first = rows[0]
    assert engine.find(first["id"]) == patient_type(**first)
    assert engine.find("TV3-NOT-FOUND") is None
    assert engine.add(patient_type(**first)) is False

    new_row = {"id": "TV3-CHECK", "name": "Integration check", "urgency": 1,
               "seq": row_count + 1}
    assert engine.add(patient_type(**new_row))
    new_row["urgency"] = 5
    assert engine.update_urgency(new_row["id"], 5) == patient_type(**new_row)
    assert engine.find(new_row["id"]) == patient_type(**new_row)
    by_id[new_row["id"]] = new_row

    leaving = by_id.pop(rows[-1]["id"])
    assert engine.leave(leaving["id"]) == patient_type(**leaving)
    assert engine.find(leaving["id"]) is None
    assert engine.latest() == []

    expected_calls = sorted(by_id.values(), key=lambda row: (-row["urgency"], row["seq"]))[:12]
    for expected in expected_calls:
        assert engine.call_next() == patient_type(**expected)
        assert engine.find(expected["id"]) is None
        del by_id[expected["id"]]
    assert engine.latest(20) == [patient_type(**row) for row in reversed(expected_calls[-10:])]

    snapshots = [cli.sang_dict(patient) for patient in engine.waiting_records()]
    assert len(snapshots) == len(by_id) == row_count - 12
    assert {row["id"]: row for row in snapshots} == by_id

    with TemporaryDirectory() as workdir:
        output = Path(workdir) / "waiting.csv"
        storage.save(output, snapshots)
        reloaded = storage.load(output)
        assert reloaded == snapshots

    print(f"{csv_path.name}: PASS ({row_count:,} loaded, {len(snapshots):,} saved and reloaded)")


def main():
    tv3_root = Path(__file__).resolve().parents[1]
    project_dir = tv3_root.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tv1-src", type=Path, default=project_dir / "Hau - 24110209" / "src",
                        help="Directory with hash_table.py")
    parser.add_argument("--tv2-src", type=Path, default=project_dir / "Thinh - 24110338" / "src",
                        help="Directory with the real heap.py")
    parser.add_argument("--tv4-root", type=Path, default=project_dir / "Lê Quang Duy - 24110181",
                        help="Directory with src/ and data/")
    args = parser.parse_args()
    tv1_src = args.tv1_src.resolve(strict=True)
    tv2_src = args.tv2_src.resolve()
    if not (tv2_src / "heap.py").is_file():
        parser.error(f"heap.py not found in {tv2_src}. Pass --tv2-src from tv2-heap.")
    tv4_root = args.tv4_root.resolve(strict=True)
    sys.path[:0] = [str(tv3_root / "src"), str(tv1_src), str(tv2_src), str(tv4_root / "src")]

    import cli
    import storage
    from engine import Engine
    from hash_table import HashTable
    from heap import Heap
    from patient import Patient
    from recent import RecentBuffer

    for name, count in [("patients_10k.csv", 10_000), ("patients_100k.csv", 100_000)]:
        heap = Heap()
        check_csv(tv4_root / "data" / name, count, cli=cli, storage=storage,
                  engine=Engine(HashTable(), heap, RecentBuffer(10)), patient_type=Patient)
        heap.check_invariants()


if __name__ == "__main__":
    main()
