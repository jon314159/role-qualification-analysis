# Role Qualification Analysis

Priya’s degree met the minimum requirements for three New Jersey analyst trainee jobs. Why did only one make her initial shortlist?

My shortlist rule also required evidence that the candidate had done work relevant to the assignment. This Python and SQLite demo replays both decisions for three fictional candidates and shows what changed after one simulated reply from each person.

[Try the three examples](https://jonathancapalbo.me/qualification-analysis.html#demo) · [Read the evidence for each decision](examples.csv)

## What the gap analysis showed

Priya explained how licensing staff used her address lookup to correct records. That gave me the evidence I needed to add Revenue and Enterprise Services. For Fiscal Policy and Planning, she described checking row counts and rejected database keys. I still needed an example of financial reporting.

| Fictional candidate | Roles meeting minimums | Shortlisted roles | Role added |
| --- | ---: | ---: | --- |
| Luz Rivera | 1 to 2 | 1 to 2 | Employer Accounts |
| Priya Sethi | 3 to 3 | 1 to 2 | Revenue and Enterprise Services |
| Evan Mercer | 0 to 0 | 0 to 0 | None |

Luz’s résumé mentioned missing pages in a sample of 250 scans. Her reply explained how she traced the problem to a scanner feeder and changed the review process. I counted her two years of process review alongside 60 college credits for Employer Accounts. Evan’s reply clarified two gaps without adding a role.

## Replay the comparison

The [Python script](compare.py) loads nine recorded judgments from the CSV into an in-memory SQLite database. It uses only the Python 3 standard library. Run these commands from this folder.

```sh
python compare.py
python compare.py --details
python compare.py --details --withhold Evan
python -m unittest -v
```

Use `--withhold` with Evan, Luz or Priya to restore that person’s original decisions. Withhold Evan’s reply and two gaps return to open questions. His shortlist stays empty. Withhold Luz’s reply and her shortlist returns to one role.

In `--details`, look for Priya (`C05`) and Fiscal Policy and Planning (`U46`, notice `DOE-041-26`). Her minimum stays at `met` while her shortlist decision changes from `question` to `gap`.

- **Minimum requirements.** I used `unknown` when the evidence was incomplete and `unmet` when the recorded facts ruled out a requirement.
- **Shortlist.** A `question` asks about a minimum or a duty. A `gap` means the reply still left evidence missing. Only `match` counts toward the shortlist.

SQLite checks candidate and role keys and rejects duplicate pairs. A `CROSS JOIN` builds the nine expected pairs and `EXCEPT` identifies any missing review. The [tests](test_compare.py) check all nine decisions, the effect of withholding each reply and invalid inputs. The allowed transitions apply only to these examples.

## Two separate studies

I built the larger Python and SQLite tool with AI assistance. In December 2026, I ran two offline comparisons using the same 20 fictional profiles. Each shortlist entry represents one candidate paired with one job.

**[Follow-up questions](https://jonathancapalbo.me/qualification-analysis.html#study).** I checked the profiles against 165 postings and held the rules fixed. After 81 simulated replies, shortlist entries rose from 23 to 35. Seven candidates gained entries. I knew the questions and requirements when I prepared the replies.

**[Job title filters](https://jonathancapalbo.me/qualification-analysis.html#title-test).** I tested the profiles against 31 different postings, changing only the title filter. For example, a search for “Registered Nurse” could miss “RN”. I reviewed related titles for similar duties and seniority. Including them raised shortlist entries from 6 to 36 across the 620 pairs. All 4,480 qualification findings stayed the same.

The repository replays the nine example decisions only. It does not interpret résumés or reproduce either full study. The comparisons cannot establish decision accuracy or predict hiring outcomes. The [case study](https://jonathancapalbo.me/qualification-analysis.html#demo) explains the criteria and links to the New Jersey agency notices.
