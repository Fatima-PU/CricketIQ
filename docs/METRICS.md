# Metric candidates | verify after inspection

These are formula proposals, not claims about the files. Confirm grain, exclusions, numerator, denominator, filter scope, source columns and units before implementing any metric. Keep a stable metric ID in the Python layer. The API exposes values, availability and definitions. The UI rounds only for display.

| Quantity | Computation if supported | Pitfall to test |
| --- | --- | --- |
| Matches | Count distinct eligible match keys | Two innings do not mean two matches |
| Team win percentage | 100 × wins / decided matches for that team | State how ties, official tie-break wins, abandoned games and no-results are treated |
| Batting strike rate | 100 × total batter runs / total balls faced | Do not average innings strike rates |
| Batting average | Total batter runs / dismissals | A not-out innings adds runs without adding a dismissal |
| Economy | 6 × runs charged to bowler / legal balls bowled | Overs notation is not a decimal. Check what runs were charged |
| Team run rate | 6 × team runs / legal balls | Different from net run rate. Decide treatment of shortened games |
| Wickets | Separate team wickets lost and bowler-credited wickets | A run-out is not a wicket credited to the bowler |
| Consistency | Median and IQR of repeated innings scores plus sample size | A career total alone cannot show variation |

Undefined or unsupported rates should be explicit, for example null with a reason. A measured zero is different. Document a minimum sample rule before ranking and show it on screen. Confirm extra runs, innings coverage and tie-break exclusions before adding tournament totals.

## Hand checks for tests only
- Innings A has 30 runs off 20 balls, out. Innings B has 10 off 10, not out. Combined strike rate is 100 × 40 / 30 = 133.33 to two decimals. The average is 40 / 1 = 40. The unweighted mean of the two strike rates would be 125.
- For standard six-ball over notation, 3.4 overs represent 22 legal balls. If 22 runs were charged, economy is 6.00. Reject inconsistent notation according to the audited format.
- With no dismissals, show an undefined average. With missing coverage, do not report a zero.

References to check against source definitions: [MCC Law 17](https://www.lords.org/getattachment/MCC/All-Laws/2nd-Edition-of-the-2017-code-2019.pdf?lang=en-US#page=27) and the relevant season's playing conditions.
