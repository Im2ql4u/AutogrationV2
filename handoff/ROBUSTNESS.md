# How far to trust the best result – Alvheim Froskelår, 1 Dec 2026

No new runs. Built from runs that already exist on test: our 41 study runs and the 258
completed runs from Kristoffer's big-study and ops waves (23–24 Nov), all on the fixed
model `01a1e49f…`. Every run is scored the same way: value of oil equivalent (Sm3 oe),
pre-tax, discounted 8 % to 1 Jan 2027, monthly runs against the monthly base with
Froskelår (21.94 M), group limits checked against each run's own applied bookings.

## Short answer

- The best scheme (neutral well weights, half the bookings released in Jul 2026 –
  Sep 2027; soften-w1 e014) gains **about +0.19 M Sm3 oe inside the booking period**, and
  that part is solid: it repeats exactly, and every scheme that relaxes bookings or
  weights lands there (+0.186 to +0.204 M).
- What happens **after 2028 is noise of up to about ±0.18 M**, so the headline +0.205 M
  should be read as +0.19 M ± 0.1–0.2 M. The ranking between our top schemes (+0.21,
  +0.17, +0.07 M) is decided by that noise, not by the schemes.
- Kristoffer's runs that look much better (+0.47 to +1.1 M) earn almost all of it in
  months where Boyla+Frosk runs **3–14 % above its liquid limit** for 15–18 months in a row.
    Within the limits, no monthly run beats e014; his best clean monthly run is +0.15 M.
    Late-life shut-ins are the one lead from his waves worth a clean test (section 4).

## 1. Run-to-run noise

Only three pairs of runs have byte-identical inputs (ops waves 12/14/14b/15; the
"replicas" and "NULL" waves each change a booking, so they are not repeats). In all
three, results are **identical to the last digit until Apr–Oct 2028** and then drift
apart; the pairs end 0.003, 0.013 and **0.176 M** apart.

A second check from our own runs: restructure-w1 e010 changes nothing that binds in the
booking period (gain there exactly 0), yet ends +0.019 M, with month-by-month swings
adding up to 0.23 M after Oct 2027.

So the solver is reproducible early and path-dependent later. Compare schemes on the
booking period, or on totals only when the difference is well above ~0.2 M.

## 2. Where the best gain comes from (monthly, k Sm3 oe vs base)

| Scheme | Total | Jul 26 – Sep 27 | Oct 27 – Sep 30 | Oct 30 – Apr 31 (oscillation) | After |
|---|---:|---:|---:|---:|---:|
| soften e014 (best) | +205 | +195 | −40 | −9 | +59 |
| outer e021 | +172 | +204 | +23 | −86 | +31 |
| settle e009 | +74 | +186 | −65 | −12 | −35 |
| restructure e010 | +19 | 0 | −3 | −11 | +32 |

The booking-period column is the effect of the scheme. The rest is mostly payback
(producing earlier leaves less for later) plus noise.

## 3. The two model issues

- **Oscillation, Oct 2030 – Apr 2031 (M3).** Moves e014 by only −9 k. Other runs swing up
  to ±90 k there. It adds noise but does not explain the result.
- **Group limits not honoured (M4).** In our best run this is limited to the base's own
  two months (Boyla+Frosk liquid +15 % in Oct and Dec 2030), where the gain is 0.
  In Kristoffer's high-weight runs it is systematic. Changing well weights lets GAP run
  Boyla+Frosk liquid 3–5 % over its limit from Jul 2029 to Sep 2030, and 9–14 % over around
    Nov 2030 – Jan 2031. Of their +0.47 to +1.1 M, **+0.62 to +0.81 M is earned in exactly those
  months**; outside them the same runs are at −0.15 to +0.31 M. This is the most important
  model fix: until GAP holds group limits, any scheme that changes weights can look
  better than it is.

## 4. Kristoffer's waves on our basis

| Group | Runs | Within limits? | Best gain |
|---|---:|---|---:|
| Monthly, weights and gas bookings (wave M) | 7 | 5 yes | +0.15 M (all companies at or above base) |
| Monthly, weights, shut-ins (M3, M8, M9) | 6 | no, 17–26 months over | +0.47 to +1.1 M |
| Monthly, minimum gas-lift (M5) | 3 | no, up to +56 % | — |
| Monthly, M2 and M4 | 2 | no, 1–2 months slightly over | +0.04 to +0.06 M |
| Fast grid (MH), waves 1–19 | 209 | 62 yes | +0.92 M (wave 1), +0.72 M (ops 17, shut-ins) |
| Short runs (S1, probes) | 29 | — | not comparable |

The fast-grid numbers are against our fast-grid base, but that grid overstated our own
gains about 2× (best soften settings: +0.43 M fast vs +0.205 M monthly), and the best wave-1
run loses 0.36 M in the booking period and gains it all back later, which is where the noise is.

One lead worth a clean test: **shutting wells late in life**. Ops wave 17 (fast grid, +0.72 M,
within limits, nothing in the booking period) and "never reopen" M9 (monthly, +0.30 M
outside its limit-break months, all after 2031) point the same way. Both are single runs
in the period where runs don't repeat, and the monthly versions break limits, so treat
it as a hypothesis, not a result.

## What would make the result firm (when runs are allowed)

1. Two or three repeats of the base and of e014, to measure the late noise on our own runs.
2. GAP holding group limits (M4); then re-run Kristoffer's weight and shut-in cases.
3. A fixed DPControl or hysteresis in Oct 2030 – Apr 2031 (M3).
4. If the late noise stays, judge schemes on the booking period plus a bounded payback
   window (e.g. to Sep 2028), where runs are reproducible.

Working files (scores, input digests, diffs) are in the session's `files/kd` folder and
the toolkit's git-ignored `data/kd_tasks.json`; company figures stay out of git.
