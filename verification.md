# Verification log

## Two traced numbers

| Number in the app | Where it appears | Notebook route (no model, no app code) | Matched? |
|---|---|---|---|
| Test base rate, **56.6%** of 1,674 attempts | "How good is this" tab, caption under the table | Re-read the CSV, kept seasons 2024 and 2025, summed `fourth_down_converted`: 948 / 1,674 = 0.5663 | Yes |
| 4th-and-1 conversion rate, **69.8%** of 672 attempts | "Limits" tab, first row | Re-read the CSV, filtered seasons 2024–2025 and `ydstogo == 1`: mean 0.6979 | Yes |

A third check, on the target definition: 615 of the 636 touchdown rows are conversions. The other 21 are touchdowns with the
attempt marked failed, which fits returns scored by the defense, since nflverse sets `touchdown` for either team. They stay as 0.

## Leakage check

The feature I was most suspicious of is the play call. Results on the 2024–2025 test seasons, logistic regression:

| Version | Log loss | AUC |
|---|---|---|
| Model as built (`pass_call`, the dropback flag) | 0.636 | 0.672 |
| `play_type` in place of `pass_call` | 0.628 | 0.687 |
| No call features (`pass_call`, `shotgun`, `no_huddle` removed) | 0.641 | 0.654 |

**`play_type` is leakage.** Swapping it in improves the score, and the reason is in the data: 224 scrambles on designed passes
are coded `run` and converted 82.6% of the time, so the column partly records what happened after the snap. The improvement
comes from the outcome, which is why it was taken out.

**The call features are not leakage, even though removing them costs a lot.** Without them the model falls to the level of the
yards-to-go table (0.641). A large drop does not prove leakage. Here the coach chooses the call before the snap, so it exists at
prediction time; the drop shows that most of the model's small gain comes from knowing the call. That is also a limit: the call
is partly chosen because of the situation, so its coefficient is not advice on which call to make.
