#!/usr/bin/env python3
"""
analysis-social-media-analytics-dashboard.py

Recomputes the headline numbers of the Social Media Analytics Dashboard report
from the workbook: impressions by platform and share, average engagement rate,
average new followers per week, quarter-on-quarter impression growth, likes per
100 people reached and average response rate.

WHICH FILE TO POINT IT AT
-------------------------
The workbook `dashboard/social-media-dashboard.xlsx` is in this repository, so
the script runs with no arguments:

    python analysis-social-media-analytics-dashboard.py

HOW THE SHEET IS LAID OUT
-------------------------
Sheet `Data` holds four side-by-side blocks, one per platform, each seven columns
wide: Week, Impressions, Engagement Rate, Audience Growth Rate, Response Rate,
Post Reach, Likes. The blocks start on the row whose first cell reads `Week`,
with the platform name one row above. Above the blocks sits a KPI block per
platform (starting fans, new fans, current fans, post reach, likes, average
engagement rate, average response rate, impressions).

The script finds the blocks by header, not by fixed column letters, so moving a
block one column to the right does not break it.

TWO THINGS TO KNOW ABOUT THE COLUMNS
------------------------------------
1. `Audience Growth Rate` holds a count of new followers for the week, not a
   rate. The 52 weekly values add up to the `New Fans` figure in the platform
   KPI block (Facebook: 842), which is how the column is read here.
2. `Engagement Rate` and `Response Rate` are weekly rates. Averages in the
   report are simple means of the 52 weekly values, not weighted by impressions.

The 52 weeks carry no calendar dates, so the report's quarters are 13-week
blocks: Q1 = weeks 1 to 13, Q4 = weeks 40 to 52.

Output: a printed report. No files are written.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

CANONICAL_NAMES = {"facebook": "Facebook", "linkedin": "LinkedIn",
                   "instagram": "Instagram", "x": "X"}

BLOCK_COLUMNS = ["week", "impressions", "engagement_rate", "audience_growth",
                 "response_rate", "post_reach", "likes"]

# Figures quoted in the report, from the workbook as it stands.
EXPECTED = {
    "total impressions": 2_341_079,
    "X impressions": 737_589,
    "Instagram impressions": 612_149,
    "Facebook impressions": 525_047,
    "LinkedIn impressions": 466_294,
    "X share (%)": 31.5,
    "Instagram share (%)": 26.1,
    "Facebook share (%)": 22.4,
    "LinkedIn share (%)": 19.9,
    "X average engagement (%)": 2.69,
    "Facebook average engagement (%)": 2.22,
    "X quarter growth (%)": 23.9,
    "Instagram quarter growth (%)": 20.3,
    "Facebook quarter growth (%)": 11.6,
    "Facebook likes per 100 reach": 5.7,
    "X likes per 100 reach": 17.8,
    "X average new fans per week": 25.2,
    "Instagram average new fans per week": 22.9,
}


def read_blocks(path: Path, sheet: str = "Data") -> dict[str, pd.DataFrame]:
    """Find the per-platform blocks in the data sheet and return tidy frames."""
    raw = pd.read_excel(path, sheet_name=sheet, header=None)
    blocks: dict[str, pd.DataFrame] = {}

    for r in range(len(raw)):
        for c in range(raw.shape[1]):
            cell = raw.iat[r, c]
            if not isinstance(cell, str) or cell.strip().lower() != "week":
                continue
            if c + len(BLOCK_COLUMNS) > raw.shape[1]:
                continue

            name = None
            if r > 0:
                for cc in range(c, c + len(BLOCK_COLUMNS)):
                    above = raw.iat[r - 1, cc]
                    if isinstance(above, str) and above.strip():
                        name = above.strip().title()
                        break
            if name is None:
                name = f"platform at column {c + 1}"
            else:
                name = CANONICAL_NAMES.get(name.lower(), name)

            body = raw.iloc[r + 1: r + 1 + 60, c: c + len(BLOCK_COLUMNS)].copy()
            body.columns = BLOCK_COLUMNS
            body = body[pd.to_numeric(body["week"], errors="coerce").notna()]
            for col in BLOCK_COLUMNS:
                body[col] = pd.to_numeric(body[col], errors="coerce")
            body = body.dropna(subset=["impressions"]).reset_index(drop=True)
            blocks[name] = body

    if not blocks:
        raise SystemExit(
            "No platform blocks found in sheet %r of %s. Expected a row whose "
            "first cell reads 'Week' above each block of weekly data." % (sheet, path.name)
        )
    return blocks


def summarise(blocks: dict[str, pd.DataFrame]) -> pd.DataFrame:
    total = sum(b["impressions"].sum() for b in blocks.values())
    rows = []
    for name, b in blocks.items():
        weeks = len(b)
        q1 = b.loc[b["week"].between(1, 13), "impressions"].sum()
        q4 = b.loc[b["week"].between(40, 52), "impressions"].sum()
        rows.append({
            "platform": name,
            "weeks": weeks,
            "impressions": int(b["impressions"].sum()),
            "share_pct": b["impressions"].sum() / total * 100,
            "avg_engagement_pct": b["engagement_rate"].mean() * 100,
            "avg_new_fans_per_week": b["audience_growth"].mean(),
            "new_fans_total": int(b["audience_growth"].sum()),
            "q1_impressions": int(q1),
            "q4_impressions": int(q4),
            "quarter_growth_pct": (q4 / q1 - 1) * 100 if q1 else float("nan"),
            "likes_per_100_reach": b["likes"].sum() / b["post_reach"].sum() * 100,
            "avg_response_pct": b["response_rate"].mean() * 100,
        })
    out = pd.DataFrame(rows).sort_values("impressions", ascending=False)
    return out


def print_report(summary: pd.DataFrame, blocks: dict[str, pd.DataFrame]) -> dict:
    total = summary["impressions"].sum()
    print("=" * 78)
    print("SOCIAL MEDIA, FOUR PLATFORMS, %d WEEKS EACH" % summary["weeks"].iloc[0])
    print("=" * 78)
    print("Total impressions across the four channels: %s" % f"{total:,}")
    print()
    print("%-12s %10s %8s %8s %8s %8s %8s %8s"
          % ("Platform", "Impress.", "Share", "Engag.", "Fans/wk", "Q1>Q4", "L/100R", "Resp."))
    for _, r in summary.iterrows():
        print("%-12s %10s %7.1f%% %7.2f%% %8.1f %7.1f%% %8.1f %7.1f%%"
              % (r["platform"], f"{r['impressions']:,}", r["share_pct"],
                 r["avg_engagement_pct"], r["avg_new_fans_per_week"],
                 r["quarter_growth_pct"], r["likes_per_100_reach"],
                 r["avg_response_pct"]))
    print()
    print("Q1 = weeks 1-13, Q4 = weeks 40-52. Fans/wk = average new followers per")
    print("week. L/100R = likes per 100 people reached, summed over 52 weeks.")
    print()

    results = {"total impressions": int(total)}
    for _, r in summary.iterrows():
        results["%s impressions" % r["platform"]] = int(r["impressions"])
        results["%s share (%%)" % r["platform"]] = round(r["share_pct"], 1)
        results["%s average engagement (%%)" % r["platform"]] = round(r["avg_engagement_pct"], 2)
        results["%s quarter growth (%%)" % r["platform"]] = round(r["quarter_growth_pct"], 1)
        results["%s likes per 100 reach" % r["platform"]] = round(r["likes_per_100_reach"], 1)
        results["%s average new fans per week" % r["platform"]] = round(r["avg_new_fans_per_week"], 1)

    print("=" * 78)
    print("WHAT THE REPORT CLAIMS")
    print("=" * 78)
    print("X leads on every measure: most impressions, highest engagement, fastest")
    print("growth. Facebook holds 22.4% of impressions but turns only 5.7 of every")
    print("100 people reached into a like. Instagram grows the audience fastest.")
    print("Response rate is flat at 84 to 85% on all four channels.")
    return results


def check(results: dict) -> int:
    print()
    print("=" * 78)
    print("CHECK AGAINST THE REPORT")
    print("=" * 78)
    failures = 0
    for key, expected in EXPECTED.items():
        actual = results.get(key)
        if actual is None:
            print("  SKIP  %-38s not computed" % key)
            continue
        ok = abs(actual - expected) <= 0.05 + abs(expected) * 0.0005
        print("  %s  %-38s report %-12s computed %s"
              % ("OK  " if ok else "FAIL", key,
                 f"{expected:,}" if isinstance(expected, int) else f"{expected:.2f}",
                 f"{actual:,}" if isinstance(actual, int) else f"{actual:.2f}"))
        failures += 0 if ok else 1
    print()
    print("%d of %d figures differ." % (failures, len(EXPECTED)))
    return failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--xlsx", default="dashboard/social-media-dashboard.xlsx",
                        help="path to the workbook")
    parser.add_argument("--sheet", default="Data", help="sheet holding the weekly data")
    parser.add_argument("--check", action="store_true",
                        help="compare the computed figures with the report's")
    args = parser.parse_args(argv)

    path = Path(args.xlsx)
    if not path.exists():
        print("Cannot find %s." % path, file=sys.stderr)
        print("Pass the workbook with --xlsx, for example:", file=sys.stderr)
        print("  python analysis-social-media-analytics-dashboard.py "
              "--xlsx dashboard/social-media-dashboard.xlsx", file=sys.stderr)
        return 2

    blocks = read_blocks(path, args.sheet)
    summary = summarise(blocks)
    results = print_report(summary, blocks)
    if args.check:
        return 1 if check(results) else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
