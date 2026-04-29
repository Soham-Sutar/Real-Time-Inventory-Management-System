#& .\venv\Scripts\Activate.ps1
from flask import Flask, jsonify, render_template, request
import pandas as pd
import os
import traceback
import csv

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
INVENTORY_FILE = os.path.join(DATA_DIR, "inventory_data.csv")
SALES_FILE = os.path.join(DATA_DIR, "sales_data.csv")
SUPPLIER_FILE = os.path.join(DATA_DIR, "supplier_data.csv")
app = Flask(__name__)


@app.route("/api/sales", methods=["GET"])
def get_sales():
    # Example if you're storing sales in a CSV
    import csv
    sales = []
    with open("sales_inventory.csv", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            sales.append({
                "date": row.get("date"),
                "store_id": row.get("store_id"),
                "product_id": row.get("product_id"),
                "quantity": int(row.get("quantity", 0)),
                "unit_price": float(row.get("unit_price", 0))
            })
    return {"sales": sales}


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/sales_entry')
def sales_entry():
    return render_template('sales_entry.html')


# ---------- File paths ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

SALES_PATH = os.path.join(DATA_DIR, "sales_data.csv")
INV_PATH   = os.path.join(DATA_DIR, "inventory_data.csv")
SUP_PATH   = os.path.join(DATA_DIR, "supplier_data.csv")

# ---------- Helpers ----------
def compute_available(row):
    return int(row.get("stock_on_hand", 0) + row.get("stock_in_transit", 0) - row.get("stock_reserved", 0))

def safe_read_csv(path, **kwargs):
    if os.path.exists(path):
        return pd.read_csv(path, **kwargs)
    return pd.DataFrame()

# ---------- API endpoints ----------
@app.get("/api/summary")
def api_summary():
    try:
        sales = safe_read_csv(SALES_PATH, parse_dates=["date"])
        if sales.empty:
            return jsonify({
                "total_revenue": 0,
                "total_quantity": 0,
                "unique_products": 0,
                "unique_stores": 0
            })

        sales["revenue"] = sales["quantity"] * sales["unit_price"]
        return jsonify({
            "total_revenue": float(sales["revenue"].sum()),
            "total_quantity": int(sales["quantity"].sum()),
            "unique_products": int(sales["product_id"].nunique()),
            "unique_stores": int(sales["store_id"].nunique())
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Failed to compute summary", "details": str(e)}), 500

@app.route('/restock', methods=['POST'])
def restock():
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "Empty request body"}), 400

        product_id = str(data.get('product_id')).strip()
        product_name = data.get('product_name', '')
        qty_raw = data.get('quantity')

        if not product_id or qty_raw is None:
            return jsonify({"error": "product_id and quantity are required"}), 400

        try:
            quantity = int(qty_raw)
        except Exception:
            return jsonify({"error": "quantity must be an integer"}), 400

        if quantity <= 0:
            return jsonify({"error": "quantity must be positive"}), 400

        df = safe_read_csv(INV_PATH)
        if df.empty or "product_id" not in df.columns or "stock_on_hand" not in df.columns:
            return jsonify({"error": "Invalid or missing inventory CSV"}), 500

        df["product_id"] = df["product_id"].astype(str).str.strip()
        df["stock_on_hand"] = pd.to_numeric(df["stock_on_hand"], errors="coerce").fillna(0).astype(int)

        mask = df["product_id"] == product_id
        if not mask.any():
            return jsonify({"error": f"Product {product_name} ({product_id}) not found in inventory"}), 404

        df.loc[mask, "stock_on_hand"] += quantity
        df.to_csv(INV_PATH, index=False)

        return jsonify({"message": f"Restocked {quantity} units for {product_name} ({product_id})"}), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": "Server error", "details": str(e)}), 500

@app.get("/api/top-products")
def api_top_products():
    sales = safe_read_csv(SALES_PATH)
    inv   = safe_read_csv(INV_PATH)
    if sales.empty:
        return jsonify([])

    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    top = (sales.groupby("product_id", as_index=False)["revenue"]
                .sum()
                .sort_values("revenue", ascending=False)
                .head(5))
    if not inv.empty and "product_name" in inv.columns:
        top = top.merge(inv[["product_id", "product_name"]], on="product_id", how="left")
    return jsonify(top.to_dict(orient="records"))

@app.get("/api/daily-sales")
def api_daily_sales():
    sales = safe_read_csv(SALES_PATH, parse_dates=["date"])
    if sales.empty:
        return jsonify([])
    
    # Compute revenue
    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    
    # Aggregate daily revenue
    ser = (sales.groupby("date", as_index=False)["revenue"]
                  .sum()
                  .sort_values("date"))
    ser["date"] = ser["date"].dt.strftime("%Y-%m-%d")
    ser = ser.rename(columns={"revenue": "value"})   # 👈 Rename for frontend consistency
    
    return jsonify(ser.to_dict(orient="records"))

@app.get("/api/inventory")
def api_inventory():
    inv = safe_read_csv(INV_PATH)
    sup = safe_read_csv(SUP_PATH)
    if inv.empty:
        return jsonify([])

    inv["available"] = inv.apply(compute_available, axis=1)
    inv["status"] = inv.apply(lambda r: "LOW" if r["available"] < r["reorder_level"] else "OK", axis=1)

    joined = inv.merge(sup, on="product_id", how="left") if not sup.empty else inv
    out = joined[[
        "product_id","product_name","available","reorder_level","status",
        "supplier_id","supplier_name","lead_time_days","moq","contact_email"
    ]].sort_values(["status","product_id"], na_position="last")
    return jsonify(out.to_dict(orient="records"))


@app.get("/api/reorder")
def api_reorder():
    inv = safe_read_csv(INV_PATH)
    sup = safe_read_csv(SUP_PATH)
    if inv.empty:
        return jsonify([])

    inv["available"] = inv.apply(compute_available, axis=1)
    low = inv[inv["available"] < inv["reorder_level"]]
    if low.empty:
        return jsonify([])

    recs = low.merge(sup, on="product_id", how="left") if not sup.empty else low
    recs["suggested_order_qty"] = recs["moq"].fillna(0).astype(int).clip(lower=1)
    out = recs[[
        "product_id","product_name","available","reorder_level",
        "supplier_name","lead_time_days","moq","suggested_order_qty","contact_email"
    ]]
    return jsonify(out.to_dict(orient="records"))


@app.route('/sales', methods=['POST'])
def sales():
    try:
        data = request.json
        date = data.get('date')
        store_id = data.get('store_id')
        product_id = data.get('product_id')
        quantity_sold = int(data.get('quantity', 0))
        unit_price = float(data.get('unit_price', 0.0))

        print(f"🛒 Incoming sales request: {data}")

        # Load inventory
        df_inventory = pd.read_csv(INVENTORY_FILE)

        # Check product
        if product_id not in df_inventory['product_id'].values:
            return jsonify({"success": False, "message": "Product not found in inventory."}), 400

        # Deduct from stock
        current_stock = df_inventory.loc[df_inventory['product_id'] == product_id, 'stock_on_hand'].values[0]
        if current_stock < quantity_sold:
            return jsonify({"success": False, "message": "Not enough stock to sell."}), 400

        df_inventory.loc[df_inventory['product_id'] == product_id, 'stock_on_hand'] = current_stock - quantity_sold

        # Save updated inventory
        df_inventory.to_csv(INVENTORY_FILE, index=False)

        # --- FIX HERE ---
        # Save sales record to sales_data.csv
        sales_record = pd.DataFrame([{
            "date": date,
            "store_id": store_id,
            "product_id": product_id,
            "quantity": quantity_sold,
            "unit_price": unit_price
        }])

        # Ensure consistent headers always
        write_header = not os.path.exists(SALES_FILE)
        sales_record.to_csv(SALES_FILE, mode='a', header=write_header, index=False)

        return jsonify({"success": True, "message": "Sale recorded successfully."})

    except Exception as e:
        print("❌ Error in sales:", e)
        return jsonify({"success": False, "message": "Error processing sale."}), 500





# ---------- Web pages ----------


if __name__ == "__main__":
    app.run(debug=True,port=5001)
