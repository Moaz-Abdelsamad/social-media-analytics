# Social Media Analytics Dashboard

Four platforms, 52 weeks, one page: how each channel grows, how far it reaches, and how much of that reach turns into engagement. Built in Excel on 208 weekly rows of metrics.

![Dashboard](assets/dashboard.png)

## What it does

- One chart comparing impressions for Facebook, LinkedIn, Instagram and X across the 52 weeks.
- A card per platform: impressions, current fans, new fans, post reach, likes, average response rate, average engagement rate.
- Audience growth bars per platform, so the weekly shape of follower growth is visible next to the totals.
- Every figure is a formula over the data sheet, so changing a week updates the page; nothing is typed in by hand.

## Data

| Metric | Meaning |
| --- | --- |
| Impressions | Times posts were displayed |
| Engagement Rate | Engagements divided by impressions |
| Audience Growth Rate | New followers in the week |
| Response Rate | Share of messages or comments answered |
| Post Reach | People who saw the content |
| Likes | Likes in the week |

Four platforms (Facebook, LinkedIn, Instagram, X), 52 weeks each, six metrics per week, plus a KPI block per platform.

## Results

Total impressions across the four channels: **2,341,079**.

| Platform | Impressions | Share | Avg engagement | Avg new fans / week | Impressions Q1 to Q4 | Likes per 100 reach |
| --- | --- | --- | --- | --- | --- | --- |
| X | 737,589 | 31.5% | 2.69% | 25.2 | +23.9% | 17.8 |
| Instagram | 612,149 | 26.1% | 2.36% | 22.9 | +20.3% | 14.5 |
| Facebook | 525,047 | 22.4% | 2.22% | 16.2 | +11.6% | 5.7 |
| LinkedIn | 466,294 | 19.9% | 2.13% | 16.3 | +15.4% | 14.6 |

**1. X leads on every measure.** The most impressions (31.5% of the total), the highest average engagement rate (2.69%) and the fastest quarter-on-quarter growth (+23.9% from Q1 to Q4).

**2. Facebook is the weak link.** It holds 22.4% of impressions but turns only 5.7 of every 100 people reached into a like, against 14.5 to 17.8 on the other three. The reach is there; the engagement is not.

**3. Instagram drives audience growth.** 22.9 new followers a week on average, and impressions grew 20.3% from Q1 to Q4, nearly double Facebook's 11.6%.

**4. Response rate is flat at 84 to 85% on all four channels,** so the difference between them is content and format, not how quickly messages get answered.

**What it means:** keep the posting weight on X and Instagram, and review what Facebook is publishing and when. LinkedIn is worth keeping for the professional audience, where it engages better than Facebook on half the impressions.

## How it was built

- One data sheet holding 52 weekly rows per platform, with the KPI block calculated from those rows.
- A dashboard sheet with a shared impressions chart, per-platform cards and per-platform growth bars.
- Platform icons and cards are grouped so the page can be extended to a fifth channel without rebuilding it.

## What I'd do next

- Add follower totals over time, so growth can be read as a line rather than a weekly bar.
- Split engagement rate by post type (image, video, link) to find what actually drives the difference on Facebook.

## Files

- `dashboard/Social Media Metrics.xlsx`: the workbook.
- `assets/dashboard.png`: the dashboard as it opens.
- [report-social-media-analytics-dashboard.pdf](report-social-media-analytics-dashboard.pdf): the written analysis, 4 pages. Which of the four channels earns the posting weight, with the method and the limits.
- `analysis-social-media-analytics-dashboard.py`: recomputes every figure in the report from the workbook.
