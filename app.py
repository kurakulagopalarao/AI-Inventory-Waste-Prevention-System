import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import mysql.connector
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

st.set_page_config(page_title="AI Inventory Waste Prevention", page_icon="📦", layout="wide")

ROOT = Path(__file__).parent

st.title("📦 AI Inventory Waste Prevention System")
st.caption("Inventory monitoring • Expiry risk • Demand forecasting • Smart recommendations")


@st.cache_data(ttl=60)
def load_inventory_from_mysql():
    """Load current inventory records from the MySQL database."""
    cfg = st.secrets["mysql"]

    connection = mysql.connector.connect(
        host=cfg["host"],
        port=int(cfg.get("port", 3306)),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT Product_ID, Product, Category, Unit_Price,
                   Stock, Daily_Sales, Days_To_Expiry
            FROM inventory
            ORDER BY Product_ID
        """)
        rows = cursor.fetchall()
        cursor.close()
    finally:
        connection.close()

    return pd.DataFrame(rows)


@st.cache_data
def load_sales_history():
    return pd.read_csv(ROOT / "data" / "sales_history.csv")


def analyze(raw, medium, overstock, low):
    d = raw.copy()
    for c in ["Stock", "Daily_Sales", "Days_To_Expiry", "Unit_Price"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)

    d["Days_Of_Stock"] = np.where(
        d.Daily_Sales > 0, (d.Stock / d.Daily_Sales).round(1), np.inf
    )
    d["Expiry_Risk"] = np.select(
        [d.Days_To_Expiry <= 3, d.Days_To_Expiry <= medium],
        ["HIGH RISK", "MEDIUM RISK"],
        default="LOW RISK",
    )
    d["Stock_Status"] = np.select(
        [d.Days_Of_Stock < low, d.Days_Of_Stock > overstock],
        ["LOW STOCK", "OVERSTOCK"],
        default="NORMAL STOCK",
    )

    def action(r):
        if r.Expiry_Risk == "HIGH RISK" and r.Stock > r.Daily_Sales:
            return "URGENT: Discount / prioritize sale"
        if r.Expiry_Risk == "MEDIUM RISK":
            return "Promote product / monitor expiry"
        if r.Stock_Status == "OVERSTOCK":
            return "Pause or reduce next order"
        if r.Stock_Status == "LOW STOCK":
            return "Check replenishment"
        return "Monitor normally"

    d["Recommended_Action"] = d.apply(action, axis=1)
    d["Estimated_Stock_Value"] = (d.Stock * d.Unit_Price).round(2)
    d["At_Risk_Stock_Value"] = np.where(
        d.Expiry_Risk.isin(["HIGH RISK", "MEDIUM RISK"]),
        d.Estimated_Stock_Value,
        0,
    )
    return d


def forecast(data, name):
    x = data[data.Product == name].copy()
    x["Date"] = pd.to_datetime(x.Date)
    x = x.sort_values("Date").reset_index(drop=True)
    x["dow"] = x.Date.dt.dayofweek
    x["doy"] = x.Date.dt.dayofyear
    x["lag1"] = x.Quantity_Sold.shift(1)
    x["lag7"] = x.Quantity_Sold.shift(7)
    x["avg7"] = x.Quantity_Sold.shift(1).rolling(7).mean()
    x = x.dropna().reset_index(drop=True)
    features = ["dow", "doy", "lag1", "lag7", "avg7"]

    cut = int(len(x) * 0.8)
    train, test = x.iloc[:cut], x.iloc[cut:]
    model = RandomForestRegressor(
        n_estimators=120, random_state=42, min_samples_leaf=2
    )
    model.fit(train[features], train.Quantity_Sold)
    mae = mean_absolute_error(test.Quantity_Sold, model.predict(test[features]))
    model.fit(x[features], x.Quantity_Sold)

    vals = data[data.Product == name].sort_values(
        "Date"
    ).Quantity_Sold.astype(float).tolist()
    last = pd.to_datetime(data[data.Product == name].Date).max()
    result = []

    for i in range(1, 8):
        dt = last + pd.Timedelta(days=i)
        row = pd.DataFrame([{
            "dow": dt.dayofweek,
            "doy": dt.dayofyear,
            "lag1": vals[-1],
            "lag7": vals[-7],
            "avg7": np.mean(vals[-7:]),
        }])
        pred = max(0, float(model.predict(row[features])[0]))
        vals.append(pred)
        result.append({"Date": dt.date(), "Predicted_Demand": round(pred, 1)})

    return pd.DataFrame(result), mae


expiry = st.sidebar.slider("Medium expiry threshold (days)", 4, 30, 7)
over = st.sidebar.slider("Overstock threshold (days of stock)", 7, 60, 14)
low = st.sidebar.slider("Low-stock threshold (days of stock)", 1, 7, 3)

try:
    inventory = load_inventory_from_mysql()
    if inventory.empty:
        st.warning("MySQL inventory table is empty. Import inventory records first.")
        st.stop()
except Exception as error:
    st.error("MySQL connection/data loading failed.")
    st.info(
        "Check .streamlit/secrets.toml and confirm that MySQL Server is running "
        "and inventory_waste_db.inventory contains data."
    )
    st.code(str(error))
    st.stop()

try:
    sales = load_sales_history()
except Exception as error:
    st.error("Could not load data/sales_history.csv. Check that the file exists.")
    st.code(str(error))
    st.stop()

t1, t2, t3 = st.tabs([
    "📊 Inventory Dashboard",
    "🤖 Demand Forecast",
    "📁 Data",
])

with t1:
    d = analyze(inventory, expiry, over, low)
    a, b, c, e = st.columns(4)
    a.metric("Products monitored", len(d))
    b.metric("High expiry risk", int((d.Expiry_Risk == "HIGH RISK").sum()))
    c.metric("Overstock products", int((d.Stock_Status == "OVERSTOCK").sum()))
    e.metric("Estimated at-risk stock value", f"₹{d.At_Risk_Stock_Value.sum():,.0f}")

    l, r = st.columns(2)
    with l:
        st.subheader("Stock vs daily sales")
        st.bar_chart(d.set_index("Product")[["Stock", "Daily_Sales"]])
    with r:
        st.subheader("Expiry risk")
        st.bar_chart(d.Expiry_Risk.value_counts())

    st.subheader("Product analysis")
    st.dataframe(d, use_container_width=True, hide_index=True)
    st.caption("At-risk stock value is an estimate, not confirmed financial loss.")

with t2:
    st.subheader("7-day demand forecast (Random Forest)")
    name = st.selectbox("Choose product", sorted(sales.Product.unique()))
    if st.button("Generate forecast", type="primary"):
        f, mae = forecast(sales, name)
        st.metric("Back-test Mean Absolute Error (units/day)", f"{mae:.2f}")
        st.dataframe(f, use_container_width=True, hide_index=True)
        st.line_chart(f.set_index("Date"))
        st.info(
            "Demonstration model trained on synthetic sample sales. "
            "Validate with real store data before operational use."
        )

with t3:
    st.subheader("MySQL inventory data")
    st.dataframe(inventory, use_container_width=True, hide_index=True)
    st.download_button(
        "Download inventory CSV",
        inventory.to_csv(index=False).encode("utf-8"),
        "inventory.csv",
        "text/csv",
    )

    st.subheader("Sales history sample dataset")
    st.download_button(
        "Download sales history CSV",
        sales.to_csv(index=False).encode("utf-8"),
        "sales_history.csv",
        "text/csv",
    )

    up = st.file_uploader("Upload inventory CSV for preview", type=["csv"])
    if up:
        custom = pd.read_csv(up)
        required = {
            "Product", "Stock", "Daily_Sales", "Days_To_Expiry", "Unit_Price"
        }
        missing = required - set(custom.columns)
        if missing:
            st.error("Missing columns: " + ", ".join(sorted(missing)))
        else:
            st.dataframe(
                analyze(custom, expiry, over, low),
                use_container_width=True,
                hide_index=True,
            )

st.divider()
st.caption(
    "Portfolio demo: Python • Pandas • NumPy • Scikit-learn • Streamlit • MySQL. "
    "Forecasting uses synthetic data and is not production-validated."
)
