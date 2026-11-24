# Results page review: case against base, bookings, owners, settlement (24 Nov 2026)

From Aleksander, for Kristoffer. This covers the Results work since your merges of
#183, #184 and #189, and how to review it. Context is in [HANDOFF.md](HANDOFF.md)
and [WORKLOG.md](WORKLOG.md) (24 Nov).

## What to review

| Where | What | State |
|---|---|---|
| AkerBP/autogration_frontend, branch `feature/results-case-against-base` → `development` | The Summary tab rebuilt around case against base; study data; local results folder | pushed, PR open; 900 tests, build passes; development merged in (a46e144) |
| This repo, `studies/alvheim-tiein` (`main`, commits `7494c9a..aa341f3`) | `tiein results-view`: writes a local folder the page opens (manifests, applied bookings, changed inputs, settlement basis, economics) | committed; 242 toolkit tests (one older test, `test_a_shared_run_that_failed_is_started_again_not_followed_again`, fails about one run in three; not touched here) |

## Why

You and the team understood what the studies were for, but not what the Results page
showed. The aim was a page that shows, with no explanatory text:
- what was run;
- what a case gains, and when;
- who gains and who loses;
- whether a case keeps within its bookings;
- how a gain could be shared so no one ends worse off.

Everything Alvheim-specific (bookings, licences, owners, periods, discounting) comes in
as CSV study data, so the page stays general.

## The page, top to bottom (Summary tab)

1. **Case against base.**
   - The change in oil equivalent, split by named period (booking period, M3 window, rest).
   - Months over limits, base → case.
   - Every model input the case changed against the base, one line per table, opening to the cells.
2. **Over time.** Base and case rates with the gap shaded green or red, and a case-minus-base strip on its own scale.
3. **Every case against the base.** Ranked by gain, with the study's settings (α, β, γ, candidate, Froskelår) as columns. Click a row to make it the case.
4. **How each case's gain builds up.** Running change per case. Full release gains in the booking period and gives it back later; half release keeps it.
5. **Who gains, who loses.** By owner, licence, group, field or well. A strip lists who loses in total and per period; a row opens its profile and its parts.
6. **Sharing the gain.** Each licence or owner before and after splitting the gain by a rule: booked capacity (decision 3), losers made whole, base value, or equal.
7. **Use against limits.** Use against each booking and facility limit, measured against the caps each run actually applied (released caps run along the top of the panel).
   - A map view: months × limits, coloured by how full each limit is, or by which of base and case goes over.
   - Click a holder for its wells stacked against the limit.

Across the page:
- **Base ⇄ Case** pickers;
- volumes **as produced or discounted** (8 %, mid-month, to 1 Jan 2027, as the study scores do);
- SI or field units.

## How to look at it

- **Example study (no data needed).** `npm run dev`, Results → Example study. It ships made-up limits, periods, owners and discounting.
- **Alvheim wave 1 (needs this repo's data folder, never committed):**
  ```powershell
  cd studies\alvheim-tiein
  uv run tiein results-view --project froskelaar-fixed --offline --name "Alvheim wave 1"
  # in autogration_frontend\frontend:
  $env:RESULTS_LOCAL_DIR = "C:\...\studies\alvheim-tiein\data\projects\froskelaar-fixed"
  npm run dev
  ```
  Results → **From a local folder** → Alvheim wave 1 (11 monthly runs), or one study at a time.
  The dev server then listens on localhost only.

## What the page now shows on Alvheim (wave 1, discounted, against M BASE)

Totals only here; licence and company figures are on the page and in the study reports
(`studies/*/report/`, not in git).

- **soften e014** (neutral weights, half the bookings released in the booking period) gains
  +205k Sm3 oe, and every company is better off, one of them only just.
- **One licence (Skogul, well SK1)** loses in every case that neutralises the weights:
  SK1 drops from weight 1.5 to 1 and loses priority while the FPSO water limit binds.
- **Sharing by booked capacity** makes that licence whole and leaves every licence at or
  above the base, with no new runs.
- **Releasing every booking** (settle e008/e009) gains as much as e014 in the booking period
  and gives most of it back later: GAP optimises month by month and doesn't value what
  producing now costs later.
- **Restructuring the bookings alone** (r4, r3) adds little: a booking is a cap, and after
  2027 the FPSO water limit decides.
- **pareto-w2** (submitted 24 Nov 13:58, three monthly runs): e014 with SK1's weight kept or
  raised. It tests whether everyone can be better off without a transfer. Results due that
  evening; rerun `tiein results-view` to see them on the page.

The page and the toolkit agree. Per company, discounted, the page matches the study
scores to rounding, and its settlement by booked capacity matches `settlement.csv`.

## Please check

- **Merge with development.**
  - I kept your page structure, the rename-stable legend, FIELD-row uploads and the new time axis.
  - The Reference data dialog became the Study data dialog. Its reference upload uses your `mergeUploadedReference`, after combining the files of one upload per well.
  - Sales factors are linked from Study data and from the Filters panel. Please try that flow.
- **Overlap.** Your Assumptions tab and my "Inputs changed" overlap. Mine reads DataObject cells from study data (the toolkit's `changes.csv`); yours reads the case assumptions from the backend. One should probably feed the other.
- **The booked capacity basis** comes from the toolkit's scores (`settlement_basis.csv`). Without it the page falls back to "losers made whole".
- **Months over limits** are counted on monthly mean rates against the cap with a 0.1 % tolerance. Steps above a limit within a month can hide in the mean.

## Not in this PR

- Shared, versioned reference data on the backend. Study data is per browser for now; the
  local folder ships it with the runs.
- A settlement profile over time, the Shapley rule, and owner transfers by dated shares.
  Owner transfers use the shares at the end of the view.
- Pushing the toolkit commits in this repo. They are on `main` locally.
