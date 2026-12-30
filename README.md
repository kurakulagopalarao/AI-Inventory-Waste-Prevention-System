# 📦 AI Inventory Waste Prevention System

An AI-powered inventory management application designed to monitor stock levels, identify expiry risks, forecast product demand, and help reduce inventory waste.

🌐 **Live Demo:** https://ai-inventory-waste-prevention.streamlit.app/

💻 **GitHub Repository:** https://github.com/kurakulagopalarao/AI-Inventory-Waste-Prevention-System

## 🚀 Features

- 📊 **Inventory Dashboard** – Monitor products, stock levels, and inventory value.
- ⏳ **Expiry Risk Detection** – Identify products approaching expiry.
- 📦 **Stock Risk Analysis** – Detect low-stock and overstock situations.
- 🤖 **Demand Forecasting** – Predict the next 7 days of demand using Random Forest.
- 💡 **Smart Recommendations** – Support better inventory and stock decisions.
- 📁 **Data Management** – View inventory data and work with CSV files.
- ☁️ **Cloud Deployment** – Access the application through Streamlit Community Cloud.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Random Forest Regressor
- MySQL-compatible TiDB Cloud
- Git & GitHub

## 🧠 Machine Learning

The project uses a Random Forest Regression model to forecast product demand for the next 7 days.

**Evaluation Metric:** Mean Absolute Error (MAE)

The displayed back-test MAE is based on the available demonstration sales history. It should not be treated as proof of real-world forecasting accuracy.

## ⚙️ Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/kurakulagopalarao/AI-Inventory-Waste-Prevention-System.git
   ```

2. Open the project folder:

   ```bash
   cd AI-Inventory-Waste-Prevention-System
   ```

3. Install dependencies:

   ```bash
   py -m pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   py -m streamlit run app.py
   ```

5. Open the local URL shown in the terminal.

## ☁️ Deployment

The application is deployed using **Streamlit Community Cloud**.

The cloud deployment uses a cloud-hosted MySQL-compatible database. Database credentials are configured through Streamlit Secrets and must never be committed to the public repository.

## 📂 Project Structure

```text
AI-Inventory-Waste-Prevention-System/
│
├── app.py
├── requirements.txt
├── README.md
├── data_test.py
├── sales_history.csv
│
└── data/
    └── sales_history.csv
```

## 📌 Important Note

The included sales history contains synthetic demonstration data. Forecast results are intended for demonstration and learning. Use real business data and validate model performance before making operational inventory decisions.

## 👨‍💻 Author

**Kurakula Gopala Rao**

- GitHub: https://github.com/kurakulagopalarao
- LinkedIn: https://www.linkedin.com/in/gopala-rao-9b63a5393/

---

⭐ If you find this project useful, consider giving the repository a star!
