# When does a follow-up answer change a job shortlist?

Luz found missing pages in a sample of 250 scans. Did she also improve the review process? Her simulated reply described two years of process review and a change to catch missing pages before release. I counted those two years alongside 60 college credits for a New Jersey analyst trainee role.

[Try the three examples](https://jonathancapalbo.me/qualification-analysis.html#demo) · [Read the evidence for each decision](examples.csv)

## What changed

I checked the minimum requirements separately from my shortlist rule, which also asked for evidence of the assignment’s duties. Each row covers the same three postings.

| Fictional candidate | Roles meeting minimums | Shortlisted roles | Role added |
| --- | ---: | ---: | --- |
| Luz Rivera | 1 to 2 | 1 to 2 | Employer Accounts |
| Priya Sethi | 3 to 3 | 1 to 2 | Revenue and Enterprise Services |
| Evan Mercer | 0 to 0 | 0 to 0 | None |

Priya’s degree already satisfied the education route for all three jobs. She explained how licensing staff used her address history to correct records. That answered my question about records management. Her database checks still gave no example of financial reporting. Evan’s answer clarified two gaps without adding a role.

## Replay the comparison

The [Python script](compare.py) replays nine recorded judgments in SQLite. It uses the Python 3 standard library and an in-memory database. Run these commands from this folder.

```sh
python compare.py
python compare.py --details
python compare.py --details --withhold Evan
python -m unittest -v
```

Use `--withhold` with Evan, Luz or Priya to restore that person’s original decisions. Withhold Evan’s reply and two gaps return to open questions. His shortlist stays empty. Withhold Luz’s reply and her shortlist returns to one role.

The detail view links each pair to its study IDs and agency notice. One reply can cover several roles. For minimums, `unknown` means the evidence was insufficient and `unmet` means the recorded facts ruled out a requirement. Only `match` counts toward the shortlist. A `question` asks about a minimum or a duty. A `gap` means the reply still left evidence missing. Priya’s fiscal role shows how a gap can coexist with `met`.

SQLite checks the candidate and role keys, rejects duplicate pairs and compares the reviews with the full three-by-three grid. The allowed transitions describe these examples only. The tests check all nine decisions and the effect of withholding each reply.

## How this relates to the larger study

In the [December 2026 study](https://jonathancapalbo.me/qualification-analysis.html#study), I compared 20 fictional profiles with 165 postings. After 81 simulated replies, the number of shortlist entries rose from 23 to 35. Seven candidates gained at least one match.

I knew the questions and requirements when I prepared the replies. These examples illustrate the rules. They cannot establish decision accuracy or predict hiring outcomes. This repository does not interpret résumés or reproduce the full study. The [case study](https://jonathancapalbo.me/qualification-analysis.html#demo) explains the criteria and links to the New Jersey notices.
