"""Results-page manifests for runs whose results are cached locally.

The Autogration Results page can open a local folder on the dev server
(``RESULTS_LOCAL_DIR``). Each ``<name>.study.json`` there lists cases with the
path of their parquet results and the CSVs (groups, limits, named periods) the
page loads as its study data. Nothing leaves the machine.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from alvheim_tiein.optimise.study import Evaluation

COMPLETED = "Completed"

#: The export-reference files the page reads as study data.
REFERENCE_FILES = (
    "entities.csv",
    "booking_members.csv",
    "bookings.csv",
    "facility_limits.csv",
    "licence_shares.csv",
    "economics.yaml",
    "applied_bookings.csv",
    "changes.csv",
    "settlement_basis.csv",
)


@dataclass(frozen=True)
class StudyRuns:
    """One study's evaluations, as read from its study.json."""

    name: str
    scheme: str
    evaluations: list[Evaluation]


def _num(v: float) -> str:
    return f"{v:g}"


def case_name(study: StudyRuns, ev: Evaluation) -> str:
    if ev.base:
        return "Base (Froskelår on)"
    if ev.reference:
        return "Froskelår off"
    what = ev.candidate or ", ".join(f"{k}={_num(v)}" for k, v in sorted((ev.theta or {}).items()))
    return f"{study.name} {ev.id}" + (f": {what}" if what else "")


def base_theta(studies: Iterable[StudyRuns]) -> dict[str, float]:
    """Every lever's value in the base runs: what a run that leaves a lever out uses."""
    out: dict[str, float] = {}
    for s in studies:
        for ev in s.evaluations:
            if ev.base:
                out.update(ev.theta or {})
    return out


def case_axes(ev: Evaluation, defaults: Mapping[str, float]) -> dict[str, str]:
    """Froskelår, every lever and the candidate, so cases differ only where they do.
    A lever a run leaves out keeps the base value; the reference run differs only in
    the switch."""
    theta = {**defaults, **({} if ev.reference else ev.theta or {})}
    axes = {"Froskelår": "off" if ev.reference else "on"}
    for k in sorted(theta):
        axes[k] = _num(theta[k])
    axes["Candidate"] = (None if ev.reference else ev.candidate) or "none"
    return axes


def manifest(
    name: str,
    studies: list[StudyRuns],
    *,
    results_dir: Path,
    out_dir: Path,
    files: list[str],
    asset: str,
    fidelity: str = "monthly",
) -> dict[str, Any]:
    """Every completed run at ``fidelity`` with cached results, each task once, base first."""
    defaults = base_theta(studies)
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for s in studies:
        for ev in s.evaluations:
            if ev.fidelity != fidelity or not ev.task_id or ev.task_id in seen:
                continue
            if ev.task_status != COMPLETED:
                continue
            parquet = results_dir / f"{ev.task_id}.parquet"
            if not parquet.exists():
                continue
            seen.add(ev.task_id)
            rows.append(
                {
                    "name": case_name(s, ev),
                    "taskId": ev.task_id,
                    "status": COMPLETED,
                    "isBaseline": ev.base,
                    "axes": case_axes(ev, defaults),
                    "results": _relative(parquet, out_dir),
                    "order": (0 if ev.base else 1 if ev.reference else 2),
                }
            )
    rows.sort(key=lambda r: r["order"])
    cases = [
        {k: v for k, v in r.items() if k != "order"} | {"run": i + 1} for i, r in enumerate(rows)
    ]
    return {
        "name": name,
        "asset": asset,
        "description": f"{len(cases)} {fidelity} runs from {', '.join(s.name for s in studies)}",
        "cases": cases,
        "files": files,
    }


def _relative(path: Path, start: Path) -> str:
    import os

    return Path(os.path.relpath(path, start)).as_posix()


def applied_bookings(steps: pd.DataFrame, task_id: str) -> pd.DataFrame:
    """The group limits a run applied (its tracked steps), as booking change points for
    the page: ``group, period, phase, booked_sm3d, case`` with ``case`` the task id. An
    unset limit (empty value) ends the booking."""
    from alvheim_tiein import bookings as bk

    booked = bk.booked_from_steps(steps)
    rows: list[dict[str, Any]] = []
    for (group, phase), g in booked.sort_values("period").groupby(["group", "phase"]):
        prev: float | None = None
        first = True
        for r in g.itertuples(index=False):
            v = None if pd.isna(r.booked_sm3d) else round(float(r.booked_sm3d), 3)
            if not first and v == prev:
                continue
            if first and v is None:
                continue
            rows.append(
                {
                    "group": group,
                    "period": pd.Timestamp(r.period).strftime("%Y-%m-%d"),
                    "phase": phase,
                    "booked_sm3d": "" if v is None else v,
                    "case": task_id,
                }
            )
            prev, first = v, False
    return pd.DataFrame(rows, columns=["group", "period", "phase", "booked_sm3d", "case"])


LABEL_COLUMNS = ("Well", "Booking", "Group", "Name")


def cell_changes(
    cells: Iterable[Mapping[str, Any]],
    tables: Any,
    steps: list[pd.Timestamp],
    step_columns: set[tuple[str, str]],
    task_id: str,
) -> list[dict[str, Any]]:
    """Every input cell a run changed: ``case, object, property, item, base, value``.
    ``item`` names the row: the table's well or group, else the month a step-indexed
    row stands for, else the row number. Cells equal to the model's are left out."""
    out = []
    for c in cells:
        alias, column, row = str(c["object_alias"]), str(c["table_name"]), int(c["index"])
        value = float(c["values"][0])
        base = tables.value(alias, column, row) if tables.has(alias) else float("nan")
        if not pd.isna(base) and abs(base - value) <= 1e-9 * max(1.0, abs(base)):
            continue
        item = f"row {row}"
        cols = tables.columns(alias) if tables.has(alias) else {}
        label = next((k for k in LABEL_COLUMNS if k in cols), None)
        if label and row < len(cols[label]) and cols[label][row] not in (None, ""):
            item = str(cols[label][row])
        elif (alias, column) in step_columns and row < len(steps):
            item = steps[row].strftime("%Y-%m")
        out.append(
            {
                "case": task_id,
                "object": alias,
                "property": column,
                "item": item,
                "base": "" if pd.isna(base) else round(base, 6),
                "value": round(value, 6),
            }
        )
    return out


def merge_csv(sources: Iterable[Path], target: Path) -> None:
    """Concatenate CSVs with the same header, keeping each row once."""
    header: list[str] | None = None
    rows: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for src in sources:
        with src.open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            head = next(reader, None)
            if head is None:
                continue
            if header is None:
                header = head
            elif head != header:
                raise ValueError(f"{src}: header {head} differs from {header}")
            for row in reader:
                if tuple(row) not in seen:
                    seen.add(tuple(row))
                    rows.append(row)
    if header is None:
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def write_manifest(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
