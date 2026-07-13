# Dealer Pricing Intelligence — BI Analyst Portfolio Demo

**[🔗 Live demo](https://dealer-pricing-intelligence-demo.onrender.com)** — hosted on Render's free tier; may take 30-60 seconds to spin up if it's been idle.

A BI Analyst portfolio project demonstrating dealer-facing pricing and
inventory analytics — built to show the full loop of a real BI Analyst
workflow, not just a dashboard.

## Why this demo
A common gap between "can build a chart" and "can be a customer-facing BI
Analyst" is the requirements work in between: taking a vague stakeholder
question, asking the right clarifying questions, translating that into a
scoped data product, and documenting the logic behind it — using AI tools
to move fast along the way. This app is built to demonstrate that exact
loop end-to-end.

## What's inside
- **`data_gen.py`** — generates a synthetic used-vehicle inventory dataset
  with deliberate, realistic signal (SUVs skew overpriced vs. market comps;
  overpriced units age longer and take longer to sell). No real dealer data
  is used anywhere.
- **`app.py`** — the Streamlit app, with four tabs:
  1. **The Ask → Requirements** — a simulated dealer conversation and how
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

## Deploying your own copy
This runs on Render's free web service tier:
1. Push this folder to a GitHub repo
2. On Render, create a **New Web Service**, connect the repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5. Instance type: Free