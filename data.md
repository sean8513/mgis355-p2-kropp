# Data note

**Source.** nflverse play-by-play data, one file per season, downloaded from the nflverse-data GitHub releases
(`https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{year}.csv.gz`).
**License.** CC BY 4.0 (nflverse data). Attribution: nflverse.

**How it was obtained.** `prepare_data.py` downloads the 2016–2025 files (about 18 MB each, 484,254 plays, more than 370
columns), keeps 30 columns, applies the grain, and writes two files to `data/`. The raw files are not committed.

| File | Rows | What it is |
|---|---|---|
| `data/fourth_down_attempts.csv` | 6,644 | One row per genuine fourth-down attempt, 26 columns. The modeling data. |
| `data/fourth_down_kicks.csv` | 30,193 | Fourth-down punts and field goals: season, type, field position, EPA. Used only to price mistakes. |
| `data/test_predictions.csv` | 1,674 | Test-season predictions written by `model.ipynb`, read by the app. |

**Grain.** Fourth-down plays coded run or pass, then removed: 264 fake punts and fake field goals, 107 plays with an
accepted penalty, 34 aborted snaps, and no duplicates. 6,644 rows remain, and 53.4% converted.

## Problems the file hid

1. **Fakes coded as ordinary plays.** A fake punt is coded as a run or pass, and only the play description says the offense
   lined up to kick. 264 rows in the current files. *Action:* removed with a text search on `desc`, which was then dropped because it names players.
2. **`play_type` partly records the outcome.** A designed pass on which the quarterback scrambles is coded `run`. There are 224
   such rows, and they converted 82.6% of the time against 68.7% for other runs. Used as a feature, it raises the test AUC from
   0.672 to 0.687. *Action:* replaced with `pass`, the dropback flag, which marks the call made before the snap.
3. **One category spelled two ways.** `'grass'` (3,492) and `'grass '` (238), plus 98 blanks. *Action:* whitespace stripped
   before use, which merges them into 3,730.
4. **Blanks that mean two things.** Temperature is blank for every dome and open-roof game and 99.5% of closed-roof games,
   by design. 308 outdoor attempts (6.7%) are genuinely missing. *Action:* indoor games set to 70°F and 0 mph wind; outdoor
   gaps filled with the training median and flagged with `weather_missing`.
5. **A label that was neither yes nor no.** Before the penalty filter, three rows had neither `fourth_down_converted` nor
   `fourth_down_failed` set, all wiped out by offensive holding. *Action:* removing penalty plays leaves every row exactly one of the two.
6. **The spread is stated for the home team.** `spread_line` is positive when the home team is favored, whatever team has the
   ball. *Action:* flipped for away offenses (`pos_spread`).

**Rerun note.** When `prepare_data.py` was run on December 10, the first filter gave 7,049 fourth-down run or pass plays and
264 fakes, against 7,057 and 272 in the checkpoint. The eight missing plays are all fakes, so they were removed either way,
and the final count, 6,644, is the same. nflverse updates its season files, which is the likely cause: those eight plays
appear to be coded as punts or field goals now. I have not confirmed this play by play.
