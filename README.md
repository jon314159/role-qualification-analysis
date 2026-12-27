# When does a follow-up answer change a job shortlist?

Luz found missing pages while reviewing scanned records. Did she also change how her team checked the scans?

In this fictional example, Luz traced the problem to a scanner feeder and changed the checks before release. That answer gave her credit for two years of process review. Combined with 60 college credits, it put a second analyst trainee role on her shortlist.

[Try the three examples](https://jonathancapalbo.me/qualification-analysis.html#demo) · [Read the evidence for each decision](examples.csv)

## What changed

| Fictional candidate | Before | After | Role added |
| --- | ---: | ---: | --- |
| Luz Rivera | 1 | 2 | Employer Accounts |
| Priya Sethi | 1 | 2 | Revenue and Enterprise Services |
| Evan Mercer | 0 | 0 | None |

Priya explained how licensing staff used her address history to correct records. Evan confirmed that his legislative research didn’t include process reviews or financial reporting. His reply clarified the work without adding a match.

## Replay the comparison

The [Python script](compare.py) uses SQLite to compare each person’s shortlist before and after the follow-up. Run it from this folder with Python 3. It uses only the standard library and keeps the database in memory.

```sh
python compare.py
python compare.py --withhold Luz
python -m unittest -v
```

The second command leaves out Luz’s reply. Her shortlist returns to one role. Priya keeps both matches, and Evan’s list stays empty. You can also try `--withhold Priya` or `--withhold Evan`.

I counted only a `match`. A `question` calls for clarification. A `gap` means the reply still leaves evidence missing for the assignment. I used `minimum unmet` when the available facts ruled out a minimum requirement.

## How this relates to the larger study

In the [full study](https://jonathancapalbo.me/qualification-analysis.html#study), I compared 20 fictional profiles with 165 postings. After 81 simulated replies, the number of shortlisted matches rose from 23 to 35. Seven candidates gained at least one match. The study ended at the shortlist stage.

This repository replays the three published examples using my recorded judgments. It doesn’t evaluate résumés or reproduce the full study. The [case study](https://jonathancapalbo.me/qualification-analysis.html) explains the criteria and links to the New Jersey notices behind the examples.
