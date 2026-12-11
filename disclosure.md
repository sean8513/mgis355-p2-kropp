# Disclosure



**What the agent did.** Claude (Anthropic) wrote the checkpoint code from my step comments. For the final submission it wrote the code based on the comments provided. It suggested pricing the two mistakes in expected points from nflverse EPA and flipping the spread for away teams.

**What I did.** I chose the dataset and wrote the comments as well as deploying and developing framework for the streamlit app.

**Where I overrode it.** I overrode its pregame spread allowing it to be optional for the app.

**One place where it was wrong.** The agent's first version of the model used `play_type` as a feature. It scored better
(AUC 0.687) because a scramble on a designed pass is coded `run`, so the column partly records the outcome. Checking
`qb_scramble` showed the problem, and the model now uses the dropback flag.
