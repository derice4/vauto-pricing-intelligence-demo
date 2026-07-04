# Dealer Pricing Intelligence — BI Analyst Demo

Built as interview preparation for the **vAuto Business Intelligence Analyst II**
role (Cox Automotive).

## Why this demo
The JD centers on a specific workflow: a dealer brings a vague question, you
ask the right clarifying questions, translate that into a data product, and
document the logic behind it — using AI tools to move fast along the way.
This app is built to demonstrate that exact loop rather than just show a
dashboard.

## What's inside
- **`data_gen.py`** — generates a synthetic used-vehicle inventory dataset
  with deliberate, realistic signal (SUVs skew overpriced vs. market comps;
  overpriced units age longer and take longer to sell). No real dealer data
  is used anywhere.
- **`app.py`** — the Streamlit app, with four tabs:
  1. **The Ask → Requirements** — the simulated dealer conversation and how
     it becomes a scoped requirement
  2. **Data Dictionary** — field-level definitions and business logic
  3. **Live Dashboard** — interactive pricing/aging analysis with filters
     and an actionable "units needing a pricing decision" table
  4. **How I Used AI to Build This** — the AI-assisted workflow used to go
     from question to prototype

## Running locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploying to Streamlit Community Cloud
1. Push this folder to a GitHub repo (e.g. alongside your
   `auction-labor-forecast-app` repo, or as its own repo like
   `dealer-pricing-intelligence`)
2. Go to https://streamlit.io/cloud, connect the repo, point to `app.py`
3. Share the resulting `*.streamlit.app` link on your resume/LinkedIn and
   bring it up in the interview when discussing the customer-facing and
   AI-tooling parts of the JD
