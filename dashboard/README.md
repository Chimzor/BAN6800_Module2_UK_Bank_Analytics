# Module 5 stakeholder dashboard

This Streamlit dashboard presents the Module 4 validation evidence in plain language.
It is intentionally a validation dashboard—not a customer scoring application—because
the model is withheld and decision use is prohibited.

## Run locally

```bash
python -m pip install -r dashboard/requirements.txt
streamlit run dashboard/streamlit_app.py
```

## Deploy to Streamlit Community Cloud

1. Open `https://share.streamlit.io` and sign in with GitHub account **Chimzor**.
2. Create an app from `Chimzor/BAN6800_Module2_UK_Bank_Analytics`.
3. Select branch `module5-dashboard`.
4. Set the app file path to `dashboard/streamlit_app.py`.
5. Copy the generated `streamlit.app` URL into the Module 5 presentation and submission form.

Live dashboard: https://ban6800module2ukbankanalytics-j8qjtxaksab2kchs5zbmyq.streamlit.app/

The dashboard is a validation display; it does not provide a customer scoring workflow.
