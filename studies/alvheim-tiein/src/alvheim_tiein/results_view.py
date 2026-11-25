"""Results-page manifests for runs whose results are cached locally.

The Autogration Results page can open a local folder on the dev server
(``RESULTS_LOCAL_DIR``). Each ``<name>.study.json`` there lists cases with the
path of their parquet results and the CSVs (groups, limits, named periods) the
page loads as its study data. Nothing leaves the machine.
"""

from __future__ import annotations

import csv
import json
import re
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
    description: str = ""
    #: Candidate name -> its description.
    candidates: Mapping[str, str] | None = None
    levers: tuple[Any, ...] = ()
    #: Evaluation id -> licences worse off than the study's no-loss rule allows.
    shortfalls: Mapping[str, Mapping[str, float]] | None = None


def _num(v: float) -> str:
    return f"{v:g}"


#: What each scheme tests, in words, for the page's case groups.
SCHEME_TEXT = {
    "soften_bookings": "Soften the bookings: weights towards equal (alpha) and bookings "
    "partly released in the booking period (beta)",
    "total_then_settle": "Release the bookings and let GAP maximise, then share the gain "
    "between the licences",
    "restructure_bookings": "Restructure the bookings: new booking plans, or a cap on Froskelår",
    "outer": "Search over weights, booking release and future liquid bookings",
}
REFERENCE_GROUP = "Reference runs"
REFERENCE_TEXT = "Today's model with Froskelår on (the base), and with Froskelår off"


def _month(period: Any) -> str:
    return pd.Timestamp(period).strftime("%b %Y")


def _months(periods: Iterable[Any]) -> str:
    ms = [_month(p) for p in sorted(periods)]
    return ", ".join(ms) if len(ms) <= 4 else f"{', '.join(ms[:3])} and {len(ms) - 3} more"


def check_notes(
    ev: Evaluation,
    base: Evaluation | None,
    shortfalls: Mapping[str, float] | None = None,
) -> list[str]:
    """Why a run failed the toolkit's checks, in plain words; empty when it passed."""
    s = ev.score
    if s is None:
        return []
    out: list[str] = []
    if shortfalls:
        worse = ", ".join(f"{lic} −{v / 1e3:.0f}k" for lic, v in sorted(shortfalls.items()))
        out.append(f"Breaks the study's rule that no licence may lose: {worse}")
    if s.feasible:
        return out
    steps = s.violation_steps or []
    by: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for v in steps:
        by.setdefault((str(v.get("group")), str(v.get("phase"))), []).append(v)
    base_steps = (base.score.violation_steps if base and base.score else None) or []
    for (group, phase), vs in by.items():
        worst = max(float(v.get("utilisation") or 1) for v in vs)
        text = (
            f"Over the {group} {phase} booking in {_months(v['period'] for v in vs)} "
            f"(up to +{100 * (worst - 1):.0f} %)"
        )
        theirs = [b for b in base_steps if b.get("group") == group and b.get("phase") == phase]
        if theirs:
            text += f"; the base is over it too, in {_months(b['period'] for b in theirs)}"
        out.append(text)
    for r in s.reasons:
        if "loses" in r:
            amounts = re.sub(
                r"loses (\d[\d,]*)",
                lambda m: f"loses {int(m.group(1).replace(',', '')) / 1e3:.0f}k",
                r,
            )
            out.append(f"Some licences end worse off than in the base: {amounts}")
        elif "above a group limit" not in r:
            out.append(r)
    return out


def axis_notes(levers: Iterable[Any]) -> dict[str, str]:
    """Each setting in words, from the study's lever definitions."""
    out = {
        "Froskelår": "The new reservoir on or off",
        "Candidate": "A named booking plan or setting from the study (none: the levers only)",
    }
    for lv in levers:
        who = ", ".join(lv.wells) if lv.wells else None
        if lv.kind == "weights":
            out[lv.name] = (
                f"Weight of {who}: " if who and len(lv.wells) <= 3 else "Well weights: "
            ) + "1 = today, 0 = all equal (1.0), above 1 further from equal than today"
        elif lv.kind == "release":
            out[lv.name] = (
                f"Bookings released in the {lv.window} period: 0 = today, 1 = up to the FPSO limit"
            )
        elif lv.kind == "liquid_scale":
            out[lv.name] = "Future liquid bookings times this factor (1 = today)"
        elif lv.kind == "well_cell":
            out[lv.name] = f"{lv.column} of {who}"
    return out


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
            reference = ev.base or ev.reference is not None
            base_ev = next((e for e in s.evaluations if e.base and e.fidelity == fidelity), None)
            notes = check_notes(ev, base_ev, (s.shortfalls or {}).get(ev.id))
            rows.append(
                {
                    "name": case_name(s, ev),
                    "group": REFERENCE_GROUP if reference else s.name,
                    "description": (s.candidates or {}).get(ev.candidate or "", ""),
                    "checks": {"passed": not notes, "notes": notes}
                    if ev.score is not None
                    else None,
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
    groups = {REFERENCE_GROUP: REFERENCE_TEXT}
    for s in studies:
        text = SCHEME_TEXT.get(s.scheme, s.scheme)
        groups[s.name] = f"{text}. {s.description}" if s.description else text
    axes: dict[str, str] = {}
    for s in studies:
        axes.update(axis_notes(s.levers))
    return {
        "name": name,
        "asset": asset,
        "groups": groups,
        "axes": axes,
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
