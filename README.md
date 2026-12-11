# mgis355-p2-kropp — Fourth-Down Conversion Model

Predicts whether an NFL fourth-down attempt converts, for a coordinator deciding whether to keep the offense on the field.

- **App:** https://mgis355-p2-kropp-modtwtwftm6sjucyvqx8v4.streamlit.app
- **Video:** https://youtu.be/bxd-BqU8dmc
- **Github:** https://github.com/sean8513/mgis355-p2-kropp/tree/main

**Run it.** `pip install -r requirements.txt`, then run `model.ipynb` top to bottom (it reads only `data/`), then
`streamlit run app.py`. To rebuild `data/` from the nflverse release files, run `python prepare_data.py`.

Data: nflverse play-by-play, CC BY 4.0.
