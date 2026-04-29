# Real-Time Inventory Dashboard (Flask + HTML/CSS/JS)

A simple, hackathon-ready web app that reads CSVs, exposes JSON APIs with Flask, and shows a clean dashboard (KPIs, charts, inventory health, reorder suggestions) with pure HTML/CSS/JS.

## 1) Project structure
```
inventory_webapp/
├── app.py
├── requirements.txt
├── data/
│   ├── sales_data.csv
│   ├── inventory_data.csv
│   └── supplier_data.csv
├── templates/
│   └── index.html
└── static/
    ├── css/styles.css
    └── js/app.js
```

## 2) Setup (one-time)
```bash
# (Recommended) Create and activate a virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3) Run the app
```bash
# From the inventory_webapp/ folder
python app.py
# Flask will start on http://127.0.0.1:5000
```

Open the URL in a browser to see the dashboard.

## 4) Update data
Replace the CSVs in `data/` with your own, keeping the same column names:
- `sales_data.csv`: date, store_id, product_id, quantity, unit_price
- `inventory_data.csv`: product_id, product_name, stock_on_hand, stock_in_transit, stock_reserved, reorder_level
- `supplier_data.csv`: supplier_id, supplier_name, product_id, lead_time_days, moq, unit_cost, contact_email

## 5) Notes
- All logic runs server-side in Python (Flask + pandas).
- Frontend is plain HTML/CSS/JS; charts via Chart.js CDN.
- Reorder suggestions currently use supplier MOQ when stock is below the reorder level. You can extend this with EOQ/forecast logic.
