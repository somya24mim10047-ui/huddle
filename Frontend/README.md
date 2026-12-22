# PlanTogether — polished Member B frontend

Swiggy-inspired orange/cream styling, original branding and responsive Streamlit layout.

## Run (Windows PowerShell)
```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```
Set backend URL in the sidebar (default `http://localhost:8000`).

## Routes expected
- `POST /plan` with `{"thread":"..."}` -> `{"id":"...","plan":{...}}`
- `POST /plan/{id}/budget` with `{"budget":1000,"yes":true}` -> generic acknowledgement only
- `GET /plan/{id}/range` -> `{"range":[500,1500],"responses":7}`
- `GET /restaurants?address=...` -> `{"restaurants":[{"name":"...","cuisine":"...","veg":true,"rating":4.2}]}`

Private budgets are entered only in the budget endpoint and never rendered in group view.
