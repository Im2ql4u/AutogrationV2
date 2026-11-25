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


def test_applied_bookings_are_change_points_per_group_and_phase() -> None:
    import pandas as pd

    tag = "resolve.module[0].MOD[{PROD}].GROUP[{Volund}].MaxQoil"
    gas = "resolve.module[0].MOD[{PROD}].GROUP[{Volund}].MaxQTotGas"
    steps = pd.DataFrame(
        {
            "time": pd.to_datetime(["2026-07-01", "2026-08-01", "2026-09-01", "2026-10-01"] * 2),
            "variable": [tag] * 4 + [gas] * 4,
            "value": [100.0, 100.0, 150.0, 1e35, 400.0, 400.0, 400.0, 400.0],
        }
    )
    out = rv.applied_bookings(steps, "t1")
    oil = out[out.phase == "oil"]
    assert oil.period.tolist() == ["2026-07-01", "2026-09-01", "2026-10-01"]
    # An unset limit (GAP's huge value) ends the booking.
    assert oil.booked_sm3d.tolist() == [100.0, 150.0, ""]
    gas_rows = out[out.phase == "gas"]
    assert gas_rows.booked_sm3d.tolist() == [400000.0]
    assert set(out.case) == {"t1"}


def test_cell_changes_name_rows_and_skip_unchanged() -> None:
    import pandas as pd

    from alvheim_tiein.levers import ModelTables, cell

    tables = ModelTables(
        {
            "tables": [
                {"object_alias": "Weightings", "table_name": "Well", "values": ["NT1", "SK1"]},
                {"object_alias": "Weightings", "table_name": "Weight", "values": [3.0, 1.5]},
                {"object_alias": "Bookings_oil", "table_name": "Volund", "values": [100.0, 120.0]},
            ]
        }
    )
    steps = [pd.Timestamp("2026-07-01"), pd.Timestamp("2026-08-01")]
    cells = [
        cell("Weightings", "Weight", 1, 1.0),
        cell("Weightings", "Weight", 0, 3.0),  # as in the model: left out
        cell("Bookings_oil", "Volund", 1, 200.0),
        cell("Wells_constraints", "MaxLiquidRate", 42, 793.1),  # not in the tables
    ]
    out = rv.cell_changes(cells, tables, steps, {("Bookings_oil", "Volund")}, "t1")
    assert [(r["object"], r["item"], r["base"], r["value"]) for r in out] == [
        ("Weightings", "SK1", 1.5, 1.0),
        ("Bookings_oil", "2026-08", 120.0, 200.0),
        ("Wells_constraints", "row 42", "", 793.1),
    ]


def test_check_notes_say_why_a_run_failed_in_words() -> None:
    from alvheim_tiein.optimise.study import Score

    def scored(feasible: bool, steps: list[dict], reasons: tuple[str, ...] = ()) -> Evaluation:
        e = ev("e9", "t9")
        e.score = Score(
            feasible=feasible, objective=1.0, reasons=list(reasons), violation_steps=steps
        )
        return e

    over = [{"group": "Volund", "phase": "liquid", "period": "2030-09-01", "utilisation": 1.148}]
    base = scored(True, [{"group": "Volund", "phase": "liquid", "period": "2030-10-01"}])
    notes = rv.check_notes(scored(False, over, ("1 step(s) above a group limit",)), base)
    assert notes == [
        "Over the Volund liquid booking in Sep 2030 (up to +15 %); "
        "the base is over it too, in Oct 2030"
    ]
    assert rv.check_notes(scored(True, []), base) == []
    loses = rv.check_notes(scored(True, []), base, {"203": 126656.0, "919": 1837.0})
    assert loses == ["Breaks the study's rule that no licence may lose: 203 −127k, 919 −2k"]


def test_axis_notes_describe_levers_in_words() -> None:
    from alvheim_tiein.levers import LeverDef

    notes = rv.axis_notes(
        [
            LeverDef(name="alpha", kind="weights", lower=0, upper=1),
            LeverDef(name="alpha_sk1", kind="weights", lower=0, upper=2, wells=["SK1"]),
            LeverDef(name="beta", kind="release", lower=0, upper=1),
        ]
    )
    assert notes["alpha"].startswith("Well weights: 1 = today, 0 = all equal")
    assert notes["alpha_sk1"].startswith("Weight of SK1:")
    assert "booking period" in notes["beta"]
    assert notes["Froskelår"] == "The new reservoir on or off"
