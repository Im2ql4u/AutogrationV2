import csv
from pathlib import Path

from alvheim_tiein import results_view as rv
from alvheim_tiein.optimise.study import Evaluation


def ev(id: str, task: str, **kw) -> Evaluation:
    base = {"stage": "confirm", "fidelity": "monthly", "case": "tie_in", "proposed_at": "x"}
    return Evaluation(id=id, task_id=task, task_status="Completed", **(base | kw))


def test_manifest_lists_cached_runs_once_base_first(tmp_path: Path) -> None:
    results = tmp_path / "results"
    results.mkdir()
    for t in ("tb", "tr", "t1", "t2"):
        (results / f"{t}.parquet").write_text("x")
    a = rv.StudyRuns(
        "soften",
        "soften",
        [
            ev("e2", "t1", theta={"alpha": 0.0, "beta": 0.5}),
            ev("e1", "tb", base=True, theta={"alpha": 1.0, "beta": 0.0}),
            ev("e0", "tm", fidelity="mh", base=True),
            ev("e3", "tr", reference="baseline"),
        ],
    )
    b = rv.StudyRuns(
        "restructure",
        "restructure",
        [ev("e1", "tb", base=True), ev("e4", "t2", candidate="r3"), ev("e5", "t9")],
    )
    out = tmp_path / "view"
    m = rv.manifest("All", [a, b], results_dir=results, out_dir=out, files=["p.csv"], asset="A")
    names = [c["name"] for c in m["cases"]]
    assert names == [
        "Base (Froskelår on)",
        "Froskelår off",
        "soften e2: alpha=0, beta=0.5",
        "restructure e4: r3",
    ]
    assert [c["run"] for c in m["cases"]] == [1, 2, 3, 4]
    assert m["cases"][0]["isBaseline"] and not m["cases"][1]["isBaseline"]
    assert m["cases"][0]["results"] == "../results/tb.parquet"
    # Levers a run leaves out keep the base value; the reference differs only in the switch.
    assert m["cases"][3]["axes"] == {
        "Froskelår": "on",
        "alpha": "1",
        "beta": "0",
        "Candidate": "r3",
    }
    assert m["cases"][1]["axes"] == {
        "Froskelår": "off",
        "alpha": "1",
        "beta": "0",
        "Candidate": "none",
    }
    assert m["files"] == ["p.csv"]


def test_merge_csv_keeps_rows_once(tmp_path: Path) -> None:
    for name, rows in (("a", [["1", ""], ["2", "x"]]), ("b", [["1", ""], ["3", "y"]])):
        with (tmp_path / f"{name}.csv").open("w", newline="") as f:
            csv.writer(f).writerows([["v", "case"], *rows])
    rv.merge_csv([tmp_path / "a.csv", tmp_path / "b.csv"], tmp_path / "out" / "m.csv")
    lines = (tmp_path / "out" / "m.csv").read_text().splitlines()
    assert lines == ["v,case", "1,", "2,x", "3,y"]
