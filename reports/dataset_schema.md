# CricketIQ | PSL dataset schema

Step 02.2 · Introduction to Data Science · Dr. Muhammad Nadeem Majeed

**12 CSV files** · **1,378 rows across different record types** · **133 column positions**

[Assigned Kaggle dataset](https://www.kaggle.com/datasets/muhammadkhalid/pakistan-super-league-datasets) · Muhammad Khalid

A match can have several innings records, and a single career record can span many matches. The combined row count cannot be used as a match count. Repeated column names count once per table.

## File inventory

| ID | CSV | Rows | Columns | What one row represents |
| --- | --- | ---: | ---: | --- |
| B01 | Highest individual score.csv | 100 | 11 | One selected batting innings on the high-score list |
| B02 | Most runs by a player.csv | 150 | 14 | One listed batter across a reported career span |
| B03 | Most sixes in PSL history.csv | 100 | 15 | One listed batter across a career span on the sixes list |
| B04 | Most sixes in an innings.csv | 100 | 11 | One selected batting innings on the sixes list |
| W01 | Best bowling figures in an innings in PSL.csv | 100 | 11 | One selected bowling performance in an innings |
| W02 | Most wickets in PSL.csv | 100 | 15 | One listed bowler across a reported career span |
| F01 | Most catches in PSL.csv | 100 | 7 | One listed fielder across a reported career span |
| F02 | Most dismissals by a Wicket-keeper in PSL.csv | 44 | 9 | One listed wicketkeeper across a reported career span |
| T01 | Highest totals.csv | 100 | 9 | One team innings on the high-score list |
| T02 | Lowest totals.csv | 200 | 9 | One team innings on the low-score list |
| T03 | Result summary of teams.csv | 6 | 15 | One franchise across a reported span |
| L01 | Most match wins in PSL.csv | 278 | 7 | One numbered step with six cumulative team win counts |

## Reading the field tables

The two examples in each field table follow the first two source records in file order. They preserve stars, dashes, leading zeros and decimal precision. The source header column gives the exact CSV label. Pandas assigns a name to an empty header.

The type column groups pandas inference into integer, float or text. A separate text read preserves the evidence. Every source cell was compared to the standard CSV reader. Both reads retained literal tokens.

- **Batting.** A score such as `145*` has a marker that would be lost if forced to an integer. The same `Runs` heading may describe a career, one batting innings or runs charged to a bowler.
- **Bowling.** Pandas may infer a float for `Overs`. Cricket records the complete overs and then the remaining balls. For instance, `328.5` represents 328 overs plus five balls.
- **Teams.** An innings score such as `262/3` has two components. A career `Span` cannot be used as a single season.
- **Timeline.** The first source header is empty. Its values are numbered steps. The six city columns are cumulative counts, so adding the rows would repeatedly count wins.

This inspection assigns no replacement values, removes no records and creates no player or match IDs. The reported types are parsing observations. Each table needs its own interpretation.

## B01 · Highest individual score

One selected batting innings on the high-score list. **100 rows × 11 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Batting records/Highest individual score.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `JJ Roy` | `CA Ingram` |
| 2 | `Runs` | `Runs` | text | `145*` | `127*` |
| 3 | `Mins` | `Mins` | text | `90` | `-` |
| 4 | `Balls` | `Balls` | integer | `63` | `59` |
| 5 | `4s` | `4s` | integer | `20` | `12` |
| 6 | `6s` | `6s` | text | `5` | `8` |
| 7 | `SR` | `SR` | float | `230.15` | `215.25` |
| 8 | `Team` | `Team` | text | `Gladiators` | `Kings` |
| 9 | `Opposition` | `Opposition` | text | `v Zalmi` | `v Gladiators` |
| 10 | `Ground` | `Ground` | text | `Rawalpindi` | `Sharjah` |
| 11 | `Match Date` | `Match Date` | text | `08 Mar 2023` | `24 Feb 2019` |

## B02 · Most runs by a player

One listed batter across a reported career span. **150 rows × 14 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Batting records/Most runs by a player.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `Babar Azam (IU/KK/PZ)` | `Fakhar Zaman (LQ)` |
| 2 | `Span` | `Span` | text | `2016-2024` | `2017-2024` |
| 3 | `Mat` | `Mat` | integer | `90` | `84` |
| 4 | `Inns` | `Inns` | integer | `88` | `84` |
| 5 | `NO` | `NO` | text | `11` | `1` |
| 6 | `Runs` | `Runs` | integer | `3504` | `2525` |
| 7 | `HS` | `HS` | text | `115` | `115` |
| 8 | `Ave` | `Ave` | float | `45.50` | `30.42` |
| 9 | `BF` | `BF` | integer | `2750` | `1800` |
| 10 | `SR` | `SR` | float | `127.41` | `140.27` |
| 11 | `100` | `100` | text | `2` | `2` |
| 12 | `50` | `50` | text | `33` | `19` |
| 13 | `0` | `0` | text | `8` | `5` |
| 14 | `4s` | `4s` | integer | `386` | `237` |

## B03 · Most sixes in PSL history

One listed batter across a career span on the sixes list. **100 rows × 15 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Batting records/Most sixes in PSL history.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `Fakhar Zaman (LQ)` | `Asif Ali (IU/PZ)` |
| 2 | `Span` | `Span` | text | `2017-2024` | `2016-2024` |
| 3 | `Mat` | `Mat` | integer | `84` | `82` |
| 4 | `Inns` | `Inns` | integer | `84` | `72` |
| 5 | `NO` | `NO` | text | `1` | `18` |
| 6 | `Runs` | `Runs` | integer | `2525` | `1202` |
| 7 | `HS` | `HS` | text | `115` | `75` |
| 8 | `Ave` | `Ave` | float | `30.42` | `22.25` |
| 9 | `BF` | `BF` | integer | `1800` | `768` |
| 10 | `SR` | `SR` | float | `140.27` | `156.51` |
| 11 | `100` | `100` | text | `2` | `-` |
| 12 | `50` | `50` | text | `19` | `3` |
| 13 | `0` | `0` | text | `5` | `3` |
| 14 | `4s` | `4s` | integer | `237` | `70` |
| 15 | `6s` | `6s` | integer | `104` | `90` |

## B04 · Most sixes in an innings

One selected batting innings on the sixes list. **100 rows × 11 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Batting records/Most sixes in an innings.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `BR Dunk` | `BR Dunk` |
| 2 | `Runs` | `Runs` | integer | `99` | `93` |
| 3 | `Mins` | `Mins` | text | `-` | `-` |
| 4 | `Balls` | `Balls` | integer | `40` | `43` |
| 5 | `4s` | `4s` | text | `3` | `3` |
| 6 | `6s` | `6s` | integer | `12` | `10` |
| 7 | `SR` | `SR` | float | `247.50` | `216.27` |
| 8 | `Team` | `Team` | text | `Qalandars` | `Qalandars` |
| 9 | `Opposition` | `Opposition` | text | `v Kings` | `v Gladiators` |
| 10 | `Ground` | `Ground` | text | `Lahore` | `Lahore` |
| 11 | `Match Date` | `Match Date` | text | `08 Mar 2020` | `03 Mar 2020` |

## W01 · Best bowling figures in an innings in PSL

One selected bowling performance in an innings. **100 rows × 11 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Bowling records/Best bowling figures in an innings in PSL.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `RS Bopara` | `Faheem Ashraf` |
| 2 | `Overs` | `Overs` | float | `4.0` | `4.0` |
| 3 | `Mdns` | `Mdns` | text | `-` | `-` |
| 4 | `Runs` | `Runs` | integer | `16` | `19` |
| 5 | `Wkts` | `Wkts` | integer | `6` | `6` |
| 6 | `Econ` | `Econ` | float | `4.00` | `4.75` |
| 7 | `Team` | `Team` | text | `Kings` | `United` |
| 8 | `Inns` | `Inns` | integer | `2` | `2` |
| 9 | `Opposition` | `Opposition` | text | `v Qalandars` | `v Qalandars` |
| 10 | `Ground` | `Ground` | text | `Sharjah` | `Karachi` |
| 11 | `Match Date` | `Match Date` | text | `12 Feb 2016` | `09 Mar 2019` |

## W02 · Most wickets in PSL

One listed bowler across a reported career span. **100 rows × 15 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Bowling records/Most wickets in PSL.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `Wahab Riaz (PZ)` | `Hasan Ali (IU/KK/PZ)` |
| 2 | `Span` | `Span` | text | `2016-2023` | `2016-2024` |
| 3 | `Mat` | `Mat` | integer | `88` | `82` |
| 4 | `Inns` | `Inns` | integer | `87` | `81` |
| 5 | `Balls` | `Balls` | integer | `1973` | `1852` |
| 6 | `Overs` | `Overs` | float | `328.5` | `308.4` |
| 7 | `Mdns` | `Mdns` | text | `3` | `2` |
| 8 | `Runs` | `Runs` | integer | `2563` | `2480` |
| 9 | `Wkts` | `Wkts` | integer | `113` | `108` |
| 10 | `BBI` | `BBI` | text | `4/17` | `4/15` |
| 11 | `Ave` | `Ave` | float | `22.68` | `22.96` |
| 12 | `Econ` | `Econ` | float | `7.79` | `8.03` |
| 13 | `SR` | `SR` | float | `17.46` | `17.14` |
| 14 | `4` | `4` | text | `1` | `4` |
| 15 | `5` | `5` | text | `-` | `-` |

## F01 · Most catches in PSL

One listed fielder across a reported career span. **100 rows × 7 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Fielding records/Most catches in PSL.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `Babar Azam (IU/KK/PZ)` | `KA Pollard (KK/MS/PZ)` |
| 2 | `Span` | `Span` | text | `2016-2024` | `2017-2024` |
| 3 | `Mat` | `Mat` | integer | `90` | `53` |
| 4 | `Inns` | `Inns` | integer | `89` | `52` |
| 5 | `Ct` | `Ct` | integer | `47` | `42` |
| 6 | `Max` | `Max` | integer | `4` | `4` |
| 7 | `Ct/Inn` | `Ct/Inn` | float | `0.528` | `0.807` |

## F02 · Most dismissals by a Wicket-keeper in PSL

One listed wicketkeeper across a reported career span. **44 rows × 9 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Fielding records/Most dismissals by a Wicket-keeper in PSL.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Player` | `Player` | text | `Mohammad Rizwan (KK/LQ/MS)` | `Kamran Akmal (PZ)` |
| 2 | `Span` | `Span` | text | `2016-2024` | `2016-2022` |
| 3 | `Mat` | `Mat` | integer | `83` | `75` |
| 4 | `Inns` | `Inns` | integer | `80` | `72` |
| 5 | `Dis` | `Dis` | text | `83` | `62` |
| 6 | `Ct` | `Ct` | text | `68` | `53` |
| 7 | `St` | `St` | text | `15` | `9` |
| 8 | `Max Dis Inns` | `Max Dis Inns` | text | `4 (3ct 1st)` | `4 (4ct 0st)` |
| 9 | `Dis/Inn` | `Dis/Inn` | text | `1.037` | `0.861` |

## T01 · Highest totals

One team innings on the high-score list. **100 rows × 9 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Team records/Highest totals.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Team` | `Team` | text | `Sultans` | `Gladiators` |
| 2 | `Score` | `Score` | text | `262/3` | `253/8` |
| 3 | `Overs` | `Overs` | float | `20.0` | `20.0` |
| 4 | `RR` | `RR` | float | `13.10` | `12.65` |
| 5 | `Inns` | `Inns` | integer | `1` | `2` |
| 6 | `Opposition` | `Opposition` | text | `v Gladiators` | `v Sultans` |
| 7 | `Ground` | `Ground` | text | `Rawalpindi` | `Rawalpindi` |
| 8 | `Result` | `Result` | text | `won` | `lost` |
| 9 | `Match Date` | `Match Date` | text | `11 Mar 2023` | `11 Mar 2023` |

## T02 · Lowest totals

One team innings on the low-score list. **200 rows × 9 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Team records/Lowest totals.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Team` | `Team` | text | `Qalandars` | `Gladiators` |
| 2 | `Score` | `Score` | text | `59` | `73` |
| 3 | `Overs` | `Overs` | float | `10.2` | `12.1` |
| 4 | `RR` | `RR` | float | `5.70` | `6.00` |
| 5 | `Inns` | `Inns` | integer | `1` | `2` |
| 6 | `Opposition` | `Opposition` | text | `v Zalmi` | `v Sultans` |
| 7 | `Ground` | `Ground` | text | `Dubai (DICS)` | `Abu Dhabi` |
| 8 | `Result` | `Result` | text | `lost` | `lost` |
| 9 | `Match Date` | `Match Date` | text | `12 Feb 2017` | `16 Jun 2021` |

## T03 · Result summary of teams

One franchise across a reported span. **6 rows × 15 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Team records/Result summary of teams.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `Team` | `Team` | text | `Islamabad United` | `Karachi Kings` |
| 2 | `Span` | `Span` | text | `2016-2024` | `2016-2024` |
| 3 | `Mat` | `Mat` | integer | `100` | `95` |
| 4 | `Won` | `Won` | integer | `55` | `36` |
| 5 | `Lost` | `Lost` | integer | `44` | `55` |
| 6 | `Draw` | `Draw` | integer | `0` | `0` |
| 7 | `Tied` | `Tied` | integer | `0` | `0` |
| 8 | `Tie+W` | `Tie+W` | integer | `1` | `1` |
| 9 | `Tie+L` | `Tie+L` | integer | `0` | `1` |
| 10 | `NR` | `NR` | integer | `0` | `2` |
| 11 | `W/L` | `W/L` | float | `1.25` | `0.654` |
| 12 | `%W` | `%W` | float | `55.00` | `37.89` |
| 13 | `%L` | `%L` | float | `44.00` | `57.89` |
| 14 | `%D` | `%D` | float | `0.00` | `0.00` |
| 15 | `%` | `%` | float | `55.50` | `39.78` |

## L01 · Most match wins in PSL

One numbered step with six cumulative team win counts. **278 rows × 7 columns** · UTF-8

`data/raw/Pakistan Super League Datasets/Timeline data/Most match wins in PSL.csv`

| # | Source header | Pandas header | Inferred type | Record 1 | Record 2 |
| ---: | --- | --- | --- | --- | --- |
| 1 | *(empty)* | `Unnamed: 0` | text | `Match # 1` | `Match # 2` |
| 2 | `Quetta` | `Quetta` | integer | `1` | `1` |
| 3 | `Karachi` | `Karachi` | integer | `0` | `1` |
| 4 | `Peshawar` | `Peshawar` | integer | `0` | `0` |
| 5 | `Islamabad` | `Islamabad` | integer | `0` | `0` |
| 6 | `Lahore` | `Lahore` | integer | `0` | `0` |
| 7 | `Multan` | `Multan` | integer | `0` | `0` |

## Reproduction

From the project root, run `python -m scripts.setup_dataset` to verify the assigned files, then `python -m analysis.inspect_dataset --check` to recompute the schema and compare it with both reports. Use the project's Python interpreter. Use `--write` to create absent reports. Conflicting files are preserved.

**Archive SHA-256**

`dd0d9aa53126932f36f1ed8d79ae856317f453482ef8c1f74c42474b34edfd59`
