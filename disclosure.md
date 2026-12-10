# Disclosure

> **Draft. Sean: rewrite this in your own words before submitting. The agent's part below is factual; the rest is yours.**

**What the agent did.** Claude (Anthropic) wrote the checkpoint code from my step comments. For the final submission it wrote
`prepare_data.py`, the cells of `model.ipynb`, `app.py`, and first drafts of `model_card.md`, `data.md`, and `verification.md`.
It suggested pricing the two mistakes in expected points from nflverse EPA and flipping the spread for away teams.

**What I did.** [The decision, grain sentence, target definition, and the choice of a time split were mine, from the proposal.
List what you checked yourself: rerunning the notebook, the numbers you traced, the app inputs you tested.]

**Where I overrode it.** [Example: anything you changed in the drafts, the threshold wording, the features you kept.]

**One place where it was wrong.** The agent's first version of the model used `play_type` as a feature. It scored better
(AUC 0.687) because a scramble on a designed pass is coded `run`, so the column partly records the outcome. Checking
`qb_scramble` showed the problem, and the model now uses the dropback flag. [Add one you found yourself, if you have one.]
