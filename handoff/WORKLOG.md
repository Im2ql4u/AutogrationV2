# Work log – Alvheim Froskelår tie-in and bookings

Newest first. Run ids are on **test** unless marked; full ids are in the toolkit's
`data/projects/*/runs.json` and in [ISSUES.md](../ISSUES.md).

## 1 Dec 2026

- **Robustness of the best result, no new runs** ([ROBUSTNESS.md](ROBUSTNESS.md)).
  - Fetched the inputs (`/tasks/{id}/assumption-set`) of Kristoffer's 258 completed runs
    and our 41, digested them, and scored all of his on our basis (soften-w1 spec).
  - Repeats: three pairs have identical inputs; results match exactly until Apr–Oct 2028,
    then end 0.003, 0.013 and 0.176 M apart (new issue M8).
  - e014's +0.205 M is +0.195 M in the booking period (shared by every relaxing scheme,
    +0.186 to +0.204) and ±0.1 M of payback and noise later. The oscillation window costs −9 k.
  - Kristoffer's monthly weight and shut-in runs (+0.47 to +1.1 M) break the Boyla+Frosk
    liquid limit 3–14 % for 17–26 months and earn +0.62 to +0.81 M in those months (M4).
    His best run within limits is +0.15 M. Lead to test cleanly: late-life shut-ins
    (ops 17, M9).
- **PRs:** #172 and #173 merged 23 Nov (Kristoffer added "baseline must be a completed run");
  #192 (case against base) merged 1 Dec; #165 closed (registered models used instead).
  Copilot's 7 review findings on #192 were fixed by Kristoffer in #201 (merged 1 Dec):
  symlink escape, per-case local result URLs, asset fallback, focus-case settlement basis,
  Unassigned owner row, basis-only persistence, menu on untitled visuals.

- **Everyone better off? (pareto-w2, submitted 13:58).**
  - On the decided basis (PV, Sm3 oe, 8 %), soften e014 already leaves every company
    better off than M BASE, one of them only just; undiscounted (Results page, e013)
    that company is slightly worse off. Figures in the study report (not in git).
  - One licence (Skogul, well SK1) loses in every soften and outer case: SK1's weight is
    1.5 today and neutral weights drop it to 1, so it loses priority when the FPSO water
    limit binds. Pure booking plans
    (restructure-w1) can't fix that: bookings are caps, the water limit decides.
  - pareto-w2 runs e014 with SK1 protected (keep_sk1 e003, SK1 at 2.0 boost_sk1 e004,
    full release keep_sk1_release e005), monthly, `no_loss: "*"` against the base.
    Watcher logs to `studies/pareto-w2/watch.log`.
- **Everyone better off with a settlement, no new runs.** By booked capacity, e014's
  +205k makes Skogul's licence whole and leaves every licence at or above the base
  (`studies/soften-w1/report/settlement.csv`). Releasing every booking (settle e008/e009) gains the same
  in the booking period and gives it back later; half release (e014) keeps it.
- **Results page** (local, `feature/results-compare-landing`, not pushed): base vs case
  frame; the study's settings as ranking columns; each case's gain over time; who gains
  and loses at any level, discounted or as produced; sharing the gain by rule; limits
  against each run's applied bookings (map, drill-down); every input a case changed.
  Opens the toolkit's cached runs with `RESULTS_LOCAL_DIR` and `tiein results-view`
  (which writes changes, applied bookings, settlement basis and economics).

## 20–24 Nov 2026

- **Wave 1 finished** (settle, soften and restructure on 19 Nov late evening, outer
  loop on 20 Nov 15:25). Best case per study on the monthly grid, Sm3 oe against
  M BASE (21.94 M), split into the booking period (Jul 2026 – Sep 2027), the M3
  window (Oct 2030 – Apr 2031) and after it:

  | Study | Best case | Runs | Gain | Booking period | M3 window | After |
  |---|---|---|---|---|---|---|
  | soften-w1 | e014 α=0, β=0.5 | 7 of 14 | +205k (+0.9 %) | +195k | −9k | +59k |
  | outer-w1 | e021 α=0.25, β=0.5, γ=1.1 | 11 of 30 | +172k | +204k | −86k | +31k |
  | settle-w1 | e009 neutral weights + release | 6 of 8 | +74k | +186k | −12k | −35k |
  | restructure-w1 | e010 R3 cap at 50 % | 4 of 10 | +19k | 0 | −11k | +32k |

  - The value is in one lever: neutral weights and a partial booking release during
    the booking period. Soften e014 leaves every company better off, so it needs no
    settlement; full release (settle e009) leaves one company worse off.
  - MH overstated the gains two to three times (soften +429k, outer +660k on MH). MH
    is fine for ruling candidates out, not for ranking them (A3).
  - Restructuring adds nothing measurable; the outer loop's liquid scale gains in the
    booking period and loses it in the M3 window.
  - Gains of this size (~1 %) are the same order as M3/M4 effects, so settle those
    before more optimiser work.
- **Autogration.** Kristoffer merged AkerBP/autogration_frontend#172 and #173 (with
  `cf9c315`: the baseline must be a completed run) and #182 (Results post-processing:
  Aker BP OFU factors 6.293/35.383, SI/Field units, volume-based P10/P50/P90, sales
  profiles). His `feature/results-plot-readability` (zoom, auto-fit, legends) is open.
- **Next on Results** (local first, on top of the readability branch): a Summary tab
  that leads with every case against the baseline (gain, when, trust badges),
  plain-language explanations of every measure and unit, and linked interaction.

## 19 Nov 2026

- **Late: PRs for the picker and the unit fix.**
  - The picker shows its listing as a list or as cards (the old Results index's boxes;
    an expanded simulation shows its runs as tiles). Both views share the selection
    rules; the choice is remembered (`7db550a`).
  - A flaky picker test (the example study's `createdAt` came from the clock) now
    freezes the clock.
  - `development` merged into both branches (no conflicts). Opened
    AkerBP/autogration_frontend#172 (unit fix, 393 tests) and
    AkerBP/autogration_frontend#173 (run picker, stacked on #172, 493 tests). #173
    retargets to `development` once #172 merges; #165 closes once its visuals are on the
    picker.
  - Kristoffer merged the presets PRs (AkerBP/autogration#1102,
    AkerBP/autogration_frontend#166) and linked assumptions (AkerBP/autogration#1105,
    AkerBP/autogration_frontend#167). Test doesn't serve linked assumptions yet: no
    preview route in its OpenAPI at 17:30.
  - Studies at 17:20: outer-w1 has 8 screening points scored (best still e004, +660k);
    the other three are in monthly confirmation. The watcher (`study-watch-7`) is alive.
- **Evening: study fixes (T14–T16).**
  - The watcher survives an offline sign-in (T14).
  - The monthly base has Boyla+Frosk liquid over its booking in three months (M4), which
    made every monthly confirmation infeasible. A run's step over a limit no longer
    counts when the base has the same step over (T15). New `tiein optimise rescore`; the
    four w1 studies were rescored, and only the monthly base of restructure-w1 changed.
  - A shared MH run that found no OpenServer licence was followed again instead of run
    again, so settle-w1 e003 (neutral weights), soften-w1 e003 and outer-w1 e005 failed
    without a second run (T16). Fixed; licence failures no longer use up attempts. New
    `tiein optimise retry`. The three were retried at 16:07 as one new run (settle-w1
    e003 a3, the other two follow it). The confirm stages wait for it and confirm it if
    it ranks.
  - The toolkit has 238 tests. The watcher runs as `study-watch-7`.
- **Results run picker pushed** (`7d0dde6`, P11): the old index styles are removed. No
  PR yet.
- **Afternoon: projects dropped.**
  - The decision is to compare runs by picking them in Results, with a deliberate
    baseline, instead of keeping projects in Autogration.
  - AkerBP/autogration#1101 closed. AkerBP/autogration#1102 and
    AkerBP/autogration_frontend#166 set back to draft, as linked-assumptions presets
    store the whole spec.
  - #166 got its two round-2 Copilot fixes (`2efc4ba`) before the stop.
  - The other paused round-2 edits are stashed in the `be-projects`/`fe-projects`
    worktrees.
- **Results run picker** started on `feature/results-run-picker` (frontend, off
  `development`). See HANDOFF.
- **Unit bug found and fixed (P10).**
  - Alvheim results carry gas rates in `1000Sm3/d` (4.26 M rows). The Results page
    (`units.ts`) and the results workbench (`contract.py`) only knew `Sm3/d`, so they read
    gas rates 1000× too low.
  - Frontend fix `8078e56` on `fix/results-units`: 329 tests pass.
  - Workbench fix `1579d34` in this repo: 140 unit tests.
  - Not pushed yet.
  - The toolkit's own reader was right, so the study scores are unaffected.
- **Linked assumptions tested offline on Alvheim (T13, P12).**
  - New `alvheim_tiein.linked.combine` (9 tests).
  - Kristoffer's case builder was run locally on the fixed model's tree, on the
    project cases and on the restructure-w1 and soften-w1 waves: 19 of 19 cases equal
    their single runs, cell order aside.
  - A Froskelår off/on × scheme matrix with `exclude_cases` also builds correctly, once
    one overlap is removed (P12).
  - The toolkit has 231 tests.
- **PR review comments fixed.**
  - AkerBP/autogration#1101 (optional projects): all 6 Copilot comments fixed with tests and
    answered. HEAD `6c49d3b7`; 1563 backend tests pass. Marked ready, Copilot review
    re-requested. One comment was declined with a reason: the cursor value "a" already
    returns 422, and a test now pins that.
  - AkerBP/autogration_frontend#165 (Results project mode): all 5 comments fixed in
    `c0dd0d0`:
    - the view is keyed by project, so reference data doesn't leak between projects;
    - values that round to zero are neutral grey;
    - a bounds-checked hover hit-test;
    - keyboard-operable company selection;
    - runs without results keep their status badges.
  - Also on #165, Sm3 oe is the default value basis without prices (`bb0fa0f`). 365 tests,
    typecheck and lint pass. Marked ready, Copilot review re-requested.
- **Froskelår switch as a preset.** Presets store only `assumptions`, so the switch's 10
  DataObject cells can't be saved with it (P9). Presets now carry `dataobject_tables` in
  AkerBP/autogration#1102 (backend: migration 0023, API, simulate with a preset applies its
  table edits) and AkerBP/autogration_frontend#166 (save/load on the simulate page). Both
  are ready for review with Copilot's review requested; backend CI passes. Merge order:
  #1101 also adds migration 0023, so whichever merges second renumbers to 0024. Deploy the
  backend first. No preset has been saved on any deployment.
- **Settlement by booked capacity (T12).** Study scores now record each run's booked
  capacity r_l, and `tiein optimise report` settles by proportional (the decided rule,
  default), minimal and equal. Comparisons against the Froskelår-off baseline are marked
  as the tie-in and not split by these rules. The watcher was restarted at 10:11 so wave
  1's scores carry the basis. 222 toolkit tests pass.
- **Relative value (T9).** `value_basis: oe` (default): value in Sm3 oil equivalent,
  pre-tax, discounted 8 % to 1 Jan 2027; prices optional. The toolkit has 220 tests.
- **Run sharing (T10).** Studies in one project reuse identical runs instead of starting
  copies. It saved 6 MH runs today.
- **Optimisation wave 1 started, 09:17.**
  - settle-w1 submitted e001 (MH base, task `01a1f2e2-1afb-76a6-9667-d3d67809cd75`) and e002
    (MH reference, FL off, task `01a1f2e2-2085-7430-8bb8-13384b841d8f`).
  - restructure-w1, soften-w1 and outer-w1 share both runs.
  - One watcher steps all four every 15 min and logs to
    `data/projects/froskelaar-fixed/studies/watch.log`.
- **Handoff.** This folder; ISSUES.md updated (T9–T12, P5, P9, 19 Nov runs); toolkit README
  has an optimisation section.

## 18 Nov 2026

- **Your fixed model's 31 runs re-checked.** Findings A1–A7 and M1–M7. Errata went at the
  top of REPORT.md, compare.md and comparison.md.
- **Decisions** (recorded in research/22):
  - a booking is an economic entitlement;
  - transfers are allowed and shown;
  - settlement is proportional to booked capacity;
  - placeholder economics;
  - the FL-off fix is ours;
  - build all phases.
- **Runs, all completed and analysed by 21:30:**
  - `booking-release`: four monthly single lifts and a booking-period-only release
    (groups c532f78f, 82cc6dfa, f4167826, 9110322b, 6a552c6e);
  - `froskelaar-fixed` baseline, FL off (`01a1edfd-73d5-76d9-8f5b-d5f7c8533dfc`, group
    51d747e6);
  - two probes on weights and lift gas (948cc9da, a226f4e2).
- **Toolkit.**
  - Projects are optional, imported runs are allowed, and environments are named.
  - Submits are idempotent.
  - Bookings report with violations.
  - Row-range cell edits.
  - Then phase 1: levers, feasibility checks, ledgers and settlement, booking
    restructuring (R1/R3/R4), the MH grid with remapped cells, the study driver,
    `tiein optimise`, and `export-reference` for the Results page.
- **Design.** [research/22](../research/22-optimisation-schemes-and-projects.md): four
  selectable schemes (total then settle, soften bookings, restructure bookings, an outer
  loop), optional projects in Autogration, the Results visuals, and phases 0–4.
- **Draft PRs opened:** AkerBP/autogration#1101 and AkerBP/autogration_frontend#165.

## 17 Nov 2026

- Fixed booking model registered on test as `01a1e49f…` ("ALV_NM_BC_Oct2026 updated
  Bookings"). 31 runs, and the handoff files REPORT.md, compare.md and comparison.md.
- Platform fixes on test: #1094 (no per-task model copy), #1095 (licence requeue),
  #1096/#1098 (Idempotency-Key), #1084 (ISO schedule dates, `GAP.` tracked variables),
  #1085 (step dating).

## 12–15 Nov 2026

- AkerBP/autogration#1076 (archive names with brackets) and #1077 (fetch missing files
  before validation, cancellation-aware waits), #1079, and AkerBP/autogration_frontend#138
  (Results section, four Copilot review rounds). All merged on 15 Nov.
- Toolkit started: access, registration, models, projects with an on/off switch,
  notebooks 00–03.
