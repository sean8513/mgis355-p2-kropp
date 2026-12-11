import json

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Fourth-Down Conversion Model", layout="wide")


@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


@st.cache_data
def load_meta():
    with open("app_meta.json") as f:
        return json.load(f)


@st.cache_data
def load_test():
    return pd.read_csv("data/test_predictions.csv")


model = load_model()
meta = load_meta()
test = load_test()

T0 = meta["threshold"]
C_FP = meta["cost_fp"]
C_FN = meta["cost_fn"]
BANDS = [0, 1, 2, 3, 5, 10, 99]
LABELS = ["1", "2", "3", "4-5", "6-10", "11+"]


def band_of(yards):
    return str(pd.cut([yards], BANDS, labels=LABELS)[0])


st.title("Fourth-Down Conversion Model")
st.markdown(
    "**For an NFL offensive coordinator deciding, on one fourth down at a time, whether to keep the offense on the field.** "
    "The model gives the probability that the attempt gains a first down or scores, and the action that probability implies."
)

tab_predict, tab_quality, tab_limits = st.tabs(["Prediction", "How good is this", "Limits"])

# ---------------------------------------------------------------- prediction
with tab_predict:
    st.subheader("Describe the fourth down")
    c1, c2, c3 = st.columns(3)
    with c1:
        ydstogo = st.number_input("Yards to go", min_value=1, max_value=20, value=2, step=1)
        yardline = st.number_input("Yards from the opponent's end zone", min_value=1, max_value=99, value=45, step=1)
        call = st.radio("Planned call", ["Run", "Pass"], horizontal=True)
        shotgun = st.checkbox("Shotgun formation", value=(call == "Pass"))
        no_huddle = st.checkbox("No huddle", value=False)
    with c2:
        qtr = st.selectbox("Quarter", [1, 2, 3, 4], index=3)
        clock = st.slider("Minutes left in the quarter", 0.0, 15.0, 6.0, step=0.5)
        score_diff = st.slider("Score difference (offense minus defense)", -28, 28, -3)
        timeouts = st.selectbox("Offense timeouts left", [0, 1, 2, 3], index=3)
        postseason = st.checkbox("Playoff game", value=False)
    with c3:
        home = st.radio("Offense is", ["Home", "Away"], horizontal=True)
        lines_unknown = st.checkbox("Betting lines not known", value=False,
                                    help="Uses an even spread (0) and the typical total (45), the training median.")
        spread = st.slider("Pre-game spread for the offense (negative = favored)", -20.0, 20.0, 0.0, step=0.5,
                           disabled=lines_unknown)
        total = st.slider("Pre-game total (over/under)", 35.0, 60.0, 45.0, step=0.5, disabled=lines_unknown)
        if lines_unknown:
            spread, total = 0.0, 45.0
        venue = st.radio("Venue", ["Outdoors", "Indoors (dome or closed roof)"])
        if venue == "Outdoors":
            temp = st.slider("Temperature (°F)", 0, 95, 55)
            wind = st.slider("Wind (mph)", 0, 30, 8)
            grass = st.radio("Surface", ["Grass", "Artificial turf"], horizontal=True) == "Grass"
        else:
            temp, wind = 70, 0
            grass = False

    secs_left = (4 - qtr) * 900 + clock * 60
    # The spread in the data is pre-game; the slider asks it the natural way (negative = favored),
    # and nflverse states it the other way round (positive = favored), so it is flipped here.
    row = pd.DataFrame([{
        "ydstogo": ydstogo, "yardline_100": yardline, "game_seconds_remaining": secs_left,
        "score_differential": score_diff, "posteam_timeouts_remaining": timeouts,
        "pos_spread": -spread, "total_line": total, "temp_f": temp, "wind_f": wind,
        "pass_call": int(call == "Pass"), "shotgun": int(shotgun), "no_huddle": int(no_huddle),
        "home": int(home == "Home"), "indoor": int(venue != "Outdoors"), "weather_missing": 0,
        "postseason": int(postseason), "grass": int(grass),
    }])[meta["features"]]

    p = float(model.predict_proba(row)[:, 1][0])
    table_p = meta["band_rate"][band_of(ydstogo)]
    go = p >= T0

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Chance this attempt converts", f"{p:.0%}")
    m2.metric("Yards-to-go table says", f"{table_p:.0%}", delta=f"{(p - table_p) * 100:+.0f} pts vs table")
    m3.metric("Action at the threshold", "Go for it" if go else "Kick", help=f"Go when the chance is at least {T0:.0%}")

    gap = abs(p - T0) * 100
    diff = abs(p - table_p) * 100

    def pts(x):
        return f"{x:.0f} point" + ("" if round(x) == 1 else "s")
    st.markdown(
        f"On **4th-and-{ydstogo}** from **{yardline} yards** out, with a **{call.lower()}** called, the model gives "
        f"**{p:.0%}**, which is {pts(diff)} {'above' if p >= table_p else 'below'} what "
        f"teams converted at that distance in 2016–2023. That is {pts(gap)} "
        f"{'above' if go else 'below'} the {T0:.0%} threshold, so the model says **{'go for it' if go else 'kick'}**."
        + (" The margin is small enough that the call should rest on the coach's own read." if gap < 5 else "")
        + (" The betting lines were not entered, so the model assumed an even game with a typical total; for a "
           "high-scoring offense the true chance is likely a few points higher." if lines_unknown else "")
    )
    st.caption(
        "The model predicts whether the attempt converts. It does not value a field goal or punt from this spot, "
        "so the threshold is an average across the field. See the Limits tab."
    )

# ---------------------------------------------------------------- quality
with tab_quality:
    st.subheader("Model against the baselines, 2024–2025 test seasons")
    res = pd.DataFrame(meta["results"]).T
    res = res.loc[["Baseline 1 (base rate)", "Baseline 2 (yards-to-go table)", "Logistic regression"]]
    res.index = ["Base rate for everyone", "Yards-to-go table", "This model (logistic regression)"]
    st.dataframe(res.style.format("{:.3f}"), width="stretch")
    st.caption(
        f"{len(test):,} test attempts, {meta['test_rate']:.1%} converted. Lower log loss is better. "
        "A gradient-boosting model scored the same as logistic regression, so the simpler model is used."
    )

    st.subheader("Choose a threshold and see what the mistakes cost")
    st.markdown(
        f"A **false positive** (model says go, attempt fails) costs about **{C_FP:.2f} expected points** compared with kicking "
        f"from the same area of the field. A **false negative** (model says kick, attempt would have converted) costs about "
        f"**{C_FN:.2f}**. Those two costs set the threshold at **{T0:.3f}**."
    )
    t = st.slider("Threshold", 0.200, 0.800, float(T0), step=0.001, format="%.3f")

    def confusion(prob_col, thr):
        pred = test[prob_col] >= thr
        y = test["converted"] == 1
        tp = int((pred & y).sum()); fp = int((pred & ~y).sum())
        fn = int((~pred & y).sum()); tn = int((~pred & ~y).sum())
        return tp, fp, fn, tn, fp * C_FP + fn * C_FN

    tp, fp, fn, tn, cost_m = confusion("p_logit", t)
    *_, cost_b = confusion("p_base2", t)
    cm = pd.DataFrame([[tp, fn], [fp, tn]], index=["Actually converted", "Actually failed"],
                      columns=["Model says go", "Model says kick"])
    a1, a2 = st.columns([1, 1])
    with a1:
        st.dataframe(cm, width="stretch")
    with a2:
        per100_m = cost_m / len(test) * 100
        per100_b = cost_b / len(test) * 100
        st.metric("Cost of mistakes per 100 attempts — model", f"{per100_m:.1f} exp. points")
        st.metric("Cost of mistakes per 100 attempts — yards-to-go table", f"{per100_b:.1f} exp. points",
                  delta=f"{per100_b - per100_m:+.1f} saved by the model", delta_color="off")
    st.markdown(
        f"At a threshold of **{t:.3f}**, the model would have sent the offense on {tp + fp:,} of the {len(test):,} "
        f"test attempts and been wrong on {fp:,} of them. It would have kicked on {fn + tn:,}, of which {fn:,} would have "
        f"converted. Against the yards-to-go table at the same threshold, that is "
        f"{abs(per100_b - per100_m):.1f} expected points {'saved' if per100_b >= per100_m else 'lost'} per 100 attempts."
    )

# ---------------------------------------------------------------- limits
with tab_limits:
    st.subheader("When not to trust it")
    seg = (test.assign(band=pd.cut(test["ydstogo"], BANDS, labels=LABELS))
           .groupby("band", observed=True)
           .apply(lambda g: pd.Series({
               "Attempts": len(g),
               "Converted": g["converted"].mean(),
               "Model accuracy": ((g["p_logit"] >= T0) == (g["converted"] == 1)).mean(),
           }), include_groups=False))
    seg.index = [f"4th-and-{b}" for b in seg.index]
    st.dataframe(seg.style.format({"Attempts": "{:.0f}", "Converted": "{:.1%}", "Model accuracy": "{:.1%}"}),
                 width="stretch")
    worst = seg["Model accuracy"].idxmin()
    st.markdown(
        f"- **Weakest segment: {worst}**, where the model is right on {seg.loc[worst, 'Model accuracy']:.0%} of test "
        f"attempts, close to a coin flip. Between 2 and 5 yards the model adds little to the yards-to-go table.\n"
        "- **Trained only on attempts coaches chose to make.** Long-yardage attempts in the data are mostly forced by the "
        "clock. The inputs here stop at 20 yards to go for that reason.\n"
        "- **It predicts conversion, not the right decision.** Whether to go also depends on the value of a field goal or "
        "punt from that spot, which the single threshold only averages.\n"
        "- **Conversion rates rose in 2024–2025** (56.6% against 52.3% in training). The model was not refit for that, "
        "so it is likely to be a little low on recent seasons.\n"
        "- **NFL only, 2016–2025.** Do not use it for college or high school games: distances, kicking ranges and "
        "conversion rates differ, and none of those games are in the training data. Overtime was not separated out."
    )
    st.caption("Data: nflverse play-by-play (CC BY 4.0). Real data, not synthetic.")
