# Data and source record

## Kaggle
The pasted brief contains the title “Pakistan Super League Datasets”. The following listing is a candidate until the instructor's link or download is confirmed.

- [Muhammad Khalid · Pakistan Super League Datasets](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets)
- [Matching catalogue reference](https://opendata.com.pk/dataset/pakistan-super-league-datasets)

Use the link embedded in the original course document if it differs. Keep the extracted directory structure under data/raw/. Do not infer the contents or a license from a similarly named mirror.

| Item | Evidence |
| --- | --- |
| Confirmed URL, author, version, download date, license and redistribution conditions | Pending |
| Archive fingerprint, extracted paths, formats and encoding | Pending |
| Observed seasons, dates, coverage, record grain and keys | Pending |
| Missing, conflicting or aggregate-only information | Pending |
| Supplemental source, permission, overlap and reconciliation, if needed | Pending |

## Capability check
For each capability record **supported / partial / missing / uncertain**, the exact file and columns, join keys, valid period and a reproducible check. Do not confuse a list of high scores with all innings.

| Capability | Evidence to seek |
| --- | --- |
| Overview and team trends | Distinct fixtures, season and team identities, full coverage |
| Match explorer and result | An unambiguous match key, competing teams, result status, winner where decided, venue if present |
| Time-aware modeling | Trustworthy match order or season order, team identities known in advance and labels. Season-only order permits prior-season features only |
| Batting and consistency | Stable player identity, runs, balls faced, dismissal status, repeated observations for variation |
| Bowling | Credited wickets, runs charged and legal balls, or trustworthy reported rates with clear scope |
| Conditions | Toss, innings, venue, extras, shortened matches and other context where present |

## Knowledge sources to inspect later
These are research leads, not an indexed corpus. Record exact sections and check use permissions before including text. Align documents to the question's season. A rules document does not expand the match data.

- [PCB · PSL 8 playing conditions (2023)](https://www.pcb.com.pk/downloads/PSL-8-Playing-Conditions-2023.pdf) — check section 16.10 for standings.
- [PCB · PSL 11 playing conditions update](https://www.pcb.com.pk/press-release-detail/update-on-hbl-psl-11-playing-conditions.html) — example of a season-specific change.
- [Official PSL · qualifier report, 14 March 2024](https://psl-t20.com/sultans-qualify-for-fourth-successive-hbl-psl-final-as-zalmi-fall-flat-in-qualifier/) — example match account, not a full tournament summary.
- Add permitted season summaries, team and player profiles and the project's reviewed data dictionary. Give each document a stable ID, publisher, source URL or repository path, edition, date, locator and usage note.
