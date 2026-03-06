# 📊 AI Sales Performance Analyzer

A beginner-friendly Python application built with **Streamlit** that lets you:

- Load and explore a sales dataset
- Run predefined analysis use cases (Top Product, Revenue by Region, Monthly Trends, etc.)
- Visualize results with bar charts, line charts, and pie charts
- Generate AI-powered business insights using any OpenAI-compatible LLM API

---

## 📁 Project Structure

```
AI_Sales_Analyzer/
│
├── app.py            ← Main Streamlit application (all code lives here)
├── sales_data.csv    ← Sample 10-row sales dataset
├── requirements.txt  ← Python package dependencies
└── README.md         ← This file
```

---

## 🚀 Quick Start

### Step 1 – Open the folder in VS Code

1. Open **VS Code**
2. Click **File → Open Folder**
3. Navigate to `C:\AI_Sales_Analyzer` and click **Select Folder**

### Step 2 – Create a virtual environment

Open the VS Code terminal (`Ctrl + ~`) and run:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal prompt.

### Step 3 – Install dependencies

```bash
pip install -r requirements.txt
```

This installs: `streamlit`, `pandas`, `requests`, `matplotlib`

### Step 4 – Run the application

```bash
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

---

## 🔑 Setting Up Your LLM API Key

You need an API key to use the AI Insights feature.

### Free Option – Groq (Recommended for beginners)

1. Go to https://console.groq.com
2. Sign up for a free account (no credit card required)
3. Click **API Keys → Create API Key**
4. Copy the key

In the app sidebar, enter:
- **API Key**: `your-groq-key`
- **Endpoint URL**: `https://api.groq.com/openai/v1/chat/completions`
- **Model**: `llama3-8b-8192`

### OpenAI

- **Endpoint URL**: `https://api.openai.com/v1/chat/completions`
- **Model**: `gpt-4o-mini`

### Anthropic Claude

- **Endpoint URL**: `https://api.anthropic.com/v1/messages`
- **Model**: `claude-3-haiku-20240307`

---

## 📊 Dataset Column Reference

| Column       | Description                                      |
|--------------|--------------------------------------------------|
| `Order_ID`   | Unique order number                              |
| `Product`    | Product name (Laptop, Phone, Tablet, Headphones) |
| `Category`   | Product category (Electronics / Accessories)     |
| `Region`     | Sales region (North / South / East / West)       |
| `Date`       | Order date                                       |
| `Units_Sold` | Number of units sold                             |
| `Unit_Price` | Price per unit in USD                            |
| `Revenue`    | Total revenue = Units_Sold × Unit_Price          |

---

## 🧪 Testing Each Feature

1. **Dataset tab** – View the full dataset and column descriptions
2. **Analysis tab** – Select an analysis, click **Run Analysis**, view chart + table
3. **AI Insights tab** – After running an analysis, paste your API key in the sidebar and click **Get AI Insights**

---

## 💡 Available Analysis Types

| Analysis                 | What it does                                      |
|--------------------------|---------------------------------------------------|
| Top Selling Product      | Finds the product with the highest total revenue  |
| Highest Revenue Region   | Finds the region with the most total revenue      |
| Total Revenue            | Sums all revenue; shows orders and units sold     |
| Monthly Sales Trend      | Groups revenue by month, shows a line chart       |
| Lowest Performing Product| Finds the product with the least total revenue    |

---

## 🔧 Optional Improvements

- Add a **CSV Upload** widget so users can bring their own data
- Add **date range filters** in the sidebar
- Add **multi-select filters** by Region or Category
- Add **caching** with `@st.cache_data` for large datasets (already included)
- Add **multiple AI queries** at once
- Export results to **PDF or Excel**

---

## 📦 Dependencies

```
streamlit    – UI framework
pandas       – Data loading and analysis
matplotlib   – Chart creation
requests     – HTTP calls to the LLM API
```

---

## ❓ Troubleshooting

| Problem                          | Solution                                              |
|----------------------------------|-------------------------------------------------------|
| `sales_data.csv` not found       | Make sure the file is in the same folder as `app.py`  |
| API key error (401)              | Double-check your key is correctly copied             |
| Rate limit error (429)           | Wait 30 seconds and try again                         |
| `streamlit: command not found`   | Activate the virtual environment first                |
| Charts not showing               | Ensure `matplotlib` is installed (`pip install matplotlib`) |
