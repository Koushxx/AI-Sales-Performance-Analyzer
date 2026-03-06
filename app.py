# =============================================================================
# AI Sales Performance Analyzer
# =============================================================================
# A beginner-friendly Streamlit app that lets you:
#   1. Load and explore a sales dataset
#   2. Run predefined analysis use cases
#   3. Visualize results with charts
#   4. Generate AI-powered business insights via an LLM API
# =============================================================================

import streamlit as st          # UI framework
import pandas as pd             # Data manipulation
import matplotlib.pyplot as plt # Chart creation
import requests                 # HTTP calls to the LLM API
import json                     # JSON handling for API payloads

# =============================================================================
# HARDCODED CONFIGURATION  –  Bosch GenAI Platform
# ► Only change LLM_API_KEY. Everything else is pre-set for the Bosch farm.
# =============================================================================

LLM_API_KEY  = "465caa6220fe4ff6857553747b77f093"    # ← Paste your Bosch subscription key here

# Bosch GenAI Farm endpoint (deployment + base URL auto-combined in call_llm_api)
LLM_BASE_URL   = "https://aoai-farm.bosch-temp.com/api/openai"
LLM_DEPLOYMENT = "google-gemini-2-0-flash-lite"   # deployment name in the URL path
LLM_MODEL      = "gemini-2.0-flash-lite"           # exact "model" value in the JSON body

DATA_PATH = "sales_data.csv"               # Path to the sales dataset

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# Must be called first before any other Streamlit command
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Sales Performance Analyzer",
    page_icon="📊",
    layout="wide",                # Use full browser width
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# GLOBAL STYLES  (light custom CSS injected into the page)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Page background ── */
    .stApp { background: linear-gradient(135deg, #f0f4ff 0%, #fafbff 60%, #f5f0ff 100%); }

    /* ── Hero header ── */
    .main-header {
        background: linear-gradient(135deg, #0f2444 0%, #1a4a8a 50%, #2563eb 100%);
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(37,99,235,0.25);
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute; top: -40%; right: -5%;
        width: 320px; height: 320px;
        background: rgba(255,255,255,0.05);
        border-radius: 50%;
    }
    .main-header::after {
        content: '';
        position: absolute; bottom: -50%; left: 30%;
        width: 200px; height: 200px;
        background: rgba(255,255,255,0.04);
        border-radius: 50%;
    }
    .main-header h1 { color: #fff; margin: 0; font-size: 2.1rem; font-weight: 700; letter-spacing: -0.5px; }
    .main-header p  { color: #93c5fd; margin: 6px 0 0; font-size: 1rem; font-weight: 400; }
    .header-badge {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        color: #fff;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 500;
        margin-top: 10px;
        backdrop-filter: blur(4px);
        border: 1px solid rgba(255,255,255,0.2);
    }

    /* ── Section titles ── */
    .section-title {
        font-size: 1.25rem; font-weight: 700;
        color: #1e3a5f;
        margin: 0 0 4px;
        display: flex; align-items: center; gap: 8px;
    }
    .section-sub { color: #64748b; font-size: 0.88rem; margin-bottom: 16px; }

    /* ── Gradient metric cards ── */
    .metric-card {
        border-radius: 14px;
        padding: 18px 20px;
        color: white;
        position: relative;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0,0,0,0.12);
        transition: transform .2s, box-shadow .2s;
    }
    .metric-card:hover { transform: translateY(-3px); box-shadow: 0 8px 28px rgba(0,0,0,0.18); }
    .metric-card::after {
        content: '';
        position: absolute; top: -30%; right: -10%;
        width: 120px; height: 120px;
        background: rgba(255,255,255,0.1);
        border-radius: 50%;
    }
    .mc-blue   { background: linear-gradient(135deg, #1d4ed8, #3b82f6); }
    .mc-teal   { background: linear-gradient(135deg, #0f766e, #14b8a6); }
    .mc-violet { background: linear-gradient(135deg, #6d28d9, #8b5cf6); }
    .mc-rose   { background: linear-gradient(135deg, #be123c, #f43f5e); }
    .mc-amber  { background: linear-gradient(135deg, #b45309, #f59e0b); }
    .mc-indigo { background: linear-gradient(135deg, #3730a3, #6366f1); }
    .metric-card .mc-label  { font-size: 0.78rem; font-weight: 500; opacity: .85; text-transform: uppercase; letter-spacing: .6px; margin-bottom: 4px; }
    .metric-card .mc-value  { font-size: 1.9rem; font-weight: 700; line-height: 1.15; }
    .metric-card .mc-icon   { font-size: 2rem; position: absolute; bottom: 12px; right: 16px; opacity: .25; }

    /* ── Divider ── */
    .fancy-divider {
        height: 3px;
        background: linear-gradient(90deg, #2563eb, #8b5cf6, #ec4899);
        border-radius: 4px;
        margin: 20px 0;
    }

    /* ── Info / result cards ── */
    .result-card {
        background: #fff;
        border-left: 5px solid #2563eb;
        padding: 18px 22px;
        border-radius: 12px;
        margin: 14px 0;
        box-shadow: 0 2px 12px rgba(37,99,235,0.09);
    }
    .result-card h3 { color: #1e3a5f; margin: 0 0 6px; font-weight: 700; font-size: 1rem; }
    .result-card p  { color: #374151; margin: 0; font-size: 1.05rem; line-height: 1.6; }

    /* ── AI insight box ── */
    .ai-box {
        background: linear-gradient(135deg, #faf5ff 0%, #f3e8ff 100%);
        border-left: 5px solid #7c3aed;
        padding: 20px 24px;
        border-radius: 12px;
        margin: 14px 0;
        box-shadow: 0 2px 14px rgba(124,58,237,0.1);
    }
    .ai-box h3 { color: #5b21b6; margin: 0 0 10px; font-weight: 700; font-size: 1rem; }
    .ai-box p  { color: #1f2937; line-height: 1.8; font-size: 0.97rem; }

    /* ── Warning / tip banner ── */
    .tip-banner {
        background: linear-gradient(135deg, #eff6ff, #dbeafe);
        border: 1px solid #bfdbfe;
        border-radius: 10px;
        padding: 12px 16px;
        margin: 10px 0;
        color: #1e40af;
        font-size: 0.9rem;
    }

    /* ── Streamlit metric overrides ── */
    [data-testid="metric-container"] {
        background: #fff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px 18px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        transition: box-shadow .2s;
    }
    [data-testid="metric-container"]:hover { box-shadow: 0 4px 16px rgba(37,99,235,0.12); }
    [data-testid="metric-container"] label { color: #64748b !important; font-size: 0.8rem !important; text-transform: uppercase; letter-spacing: .5px; }
    [data-testid="stMetricValue"] { color: #1e3a5f !important; font-weight: 700 !important; }

    /* ── Primary button ── */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1d4ed8, #2563eb) !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        padding: 0.55rem 1.4rem !important;
        box-shadow: 0 4px 14px rgba(37,99,235,0.35) !important;
        transition: all .2s !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(37,99,235,0.45) !important;
    }

    /* ── Selectbox & text input ── */
    .stSelectbox > div > div, .stTextInput > div > div > input, .stMultiSelect > div > div {
        border-radius: 10px !important;
        border: 1.5px solid #cbd5e1 !important;
        transition: border-color .2s !important;
    }
    .stSelectbox > div > div:focus-within, .stTextInput > div > div > input:focus,
    .stMultiSelect > div > div:focus-within {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.15) !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border-radius: 12px !important;
        overflow: hidden;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0 !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: #fff;
        border-radius: 12px;
        padding: 4px 6px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px !important;
        font-weight: 500 !important;
        color: #64748b !important;
        padding: 8px 18px !important;
        transition: all .2s !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1d4ed8, #2563eb) !important;
        color: white !important;
        box-shadow: 0 2px 10px rgba(37,99,235,0.3) !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f2444 0%, #1a3a6b 60%, #1e3a5f 100%) !important;
    }
    section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
        color: #fff !important; font-weight: 700 !important;
    }
    .sidebar-brand {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 16px;
        text-align: center;
    }
    .sidebar-brand .sb-icon { font-size: 2.2rem; }
    .sidebar-brand .sb-title { color: #fff !important; font-weight: 700; font-size: 1rem; margin: 4px 0 0; }
    .sidebar-brand .sb-sub   { color: #93c5fd !important; font-size: 0.78rem; }
    .sidebar-section {
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 12px;
    }
    .model-pill {
        background: rgba(37,99,235,0.3);
        border: 1px solid rgba(96,165,250,0.4);
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 0.8rem;
        color: #bfdbfe !important;
        display: inline-block;
        margin: 3px 2px;
    }

    /* ── File uploader – blue ── */
    section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
        background-color: rgba(37,99,235,0.2) !important;
        border: 2px dashed #60a5fa !important;
        border-radius: 10px;
        padding: 8px;
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
        background: linear-gradient(135deg,#1d4ed8,#2563eb) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploadDropzone"] {
        background: rgba(37,99,235,0.15) !important;
        border: 2px dashed #60a5fa !important;
        border-radius: 8px !important;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        border-radius: 10px !important;
        background: #f1f5f9 !important;
        font-weight: 600 !important;
    }

    /* ── Spinner text ── */
    .stSpinner > div { border-top-color: #2563eb !important; }

    /* ── Custom scrollbar ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 10px; }
    ::-webkit-scrollbar-thumb { background: #94a3b8; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #2563eb; }
</style>
""", unsafe_allow_html=True)



# =============================================================================
# SECTION 1 – DATA LOADING
# =============================================================================

def _auto_parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Try to convert any object column that looks like dates into datetime."""
    for col in df.select_dtypes(include=["object"]).columns:
        sample = df[col].dropna().head(10).astype(str)
        if sample.str.contains(r"[-/T:]", regex=True).any():
            try:
                df[col] = pd.to_datetime(df[col])
            except (ValueError, TypeError, OverflowError):
                pass
    return df


@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    """Load any CSV and auto-detect date columns."""
    df = pd.read_csv(filepath)
    df = _auto_parse_dates(df)
    return df


@st.cache_data
def load_uploaded_data(file_bytes: bytes, filename: str = "") -> pd.DataFrame:
    """Load an uploaded CSV or Excel file and auto-detect date columns."""
    import io
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    buf = io.BytesIO(file_bytes)
    if ext in ("xlsx", "xls"):
        df = pd.read_excel(buf, engine="openpyxl" if ext == "xlsx" else "xlrd")
    else:
        # Try CSV; attempt common separators automatically
        try:
            df = pd.read_csv(buf)
        except Exception:
            buf.seek(0)
            df = pd.read_csv(buf, sep=None, engine="python")
    df = _auto_parse_dates(df)
    return df


# =============================================================================
# SECTION 2 – COLUMN DETECTION & DYNAMIC ANALYSIS FUNCTIONS
# All functions work with any dataset – no hardcoded column names.
# =============================================================================

def _is_id_column(series: pd.Series) -> bool:
    """
    Detect unique-key / ID columns that should be excluded from analysis.
    A column is considered an ID if:
      - Its name contains id, key, code, index, no, num, ref, uuid, guid (case-insensitive)
      - OR it is numeric/string with nearly all unique values (>= 90% uniqueness)
    """
    name_lower = series.name.lower()
    id_keywords = ["id", "key", "code", "index", "no", " no", "_no", "num",
                   "ref", "uuid", "guid", "serial", "order_id", "orderid"]
    if any(kw in name_lower for kw in id_keywords):
        return True
    # High-cardinality check: skip if almost every value is unique
    if len(series) > 0 and (series.nunique() / len(series)) >= 0.9:
        return True
    return False


def detect_columns(df: pd.DataFrame) -> dict:
    """
    Return categorised column lists: numeric, categorical, datetime.
    Automatically excludes ID / unique-key columns from all categories.
    """
    id_cols = {col for col in df.columns if _is_id_column(df[col])}
    return {
        "numeric":     [c for c in df.select_dtypes(include=["number"]).columns     if c not in id_cols],
        "categorical": [c for c in df.select_dtypes(include=["object", "category"]).columns if c not in id_cols],
        "datetime":    [c for c in df.select_dtypes(include=["datetime64", "datetimetz"]).columns if c not in id_cols],
    }


def _is_money(col_name: str) -> bool:
    """Heuristic: treat column as currency if its name suggests monetary values."""
    return any(k in col_name.lower() for k in ["revenue", "sales", "price", "cost", "amount", "profit"])


def analyze_top_performer(df: pd.DataFrame, group_col: str, value_col: str):
    """Top item in group_col ranked by sum of value_col."""
    grouped  = df.groupby(group_col)[value_col].sum().sort_values(ascending=False)
    top_item = grouped.idxmax()
    top_val  = grouped.max()
    fmt      = f"${top_val:,.2f}" if _is_money(value_col) else f"{top_val:,.2f}"
    result_text = f"{top_item} is the top performer with {fmt} in {value_col}"

    palette = ["#2e6da4" if str(p) == str(top_item) else "#90b8d8" for p in grouped.index]
    fig, ax = plt.subplots(figsize=(max(6, len(grouped) * 0.9), 4))
    ax.bar(grouped.index.astype(str), grouped.values, color=palette, edgecolor="white")
    ax.set_title(f"{value_col} by {group_col}", fontsize=13, fontweight="bold")
    ax.set_xlabel(group_col)
    ax.set_ylabel(value_col)
    ax.tick_params(axis="x", rotation=20)
    for bar in ax.patches:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"{bar.get_height():,.2f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    return result_text, fig, grouped


def analyze_bottom_performer(df: pd.DataFrame, group_col: str, value_col: str):
    """Bottom item in group_col ranked by sum of value_col."""
    grouped  = df.groupby(group_col)[value_col].sum().sort_values()
    low_item = grouped.idxmin()
    low_val  = grouped.min()
    fmt      = f"${low_val:,.2f}" if _is_money(value_col) else f"{low_val:,.2f}"
    result_text = f"{low_item} is the lowest performer with {fmt} in {value_col}"

    palette = ["#c0392b" if str(p) == str(low_item) else "#90b8d8" for p in grouped.index]
    fig, ax = plt.subplots(figsize=(max(6, len(grouped) * 0.9), 4))
    ax.bar(grouped.index.astype(str), grouped.values, color=palette, edgecolor="white")
    ax.set_title(f"{value_col} by {group_col} (Low → High)", fontsize=13, fontweight="bold")
    ax.set_xlabel(group_col)
    ax.set_ylabel(value_col)
    ax.tick_params(axis="x", rotation=20)
    for bar in ax.patches:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"{bar.get_height():,.2f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    return result_text, fig, grouped


def analyze_category_breakdown(df: pd.DataFrame, group_col: str, value_col: str):
    """Pie-chart breakdown of value_col across group_col categories."""
    grouped  = df.groupby(group_col)[value_col].sum().sort_values(ascending=False)
    top_item = grouped.idxmax()
    pct      = (grouped.max() / grouped.sum()) * 100
    result_text = f"{top_item} leads with {pct:.1f}% of total {value_col}"

    palette = ["#2e6da4", "#4a90d9", "#7fbce8", "#b3d7f2", "#cfe2f3",
               "#1e3a5f", "#90b8d8", "#4682b4", "#5f9ea0", "#87ceeb"]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.pie(grouped.values, labels=grouped.index.astype(str), autopct="%1.1f%%",
           colors=palette[:len(grouped)], startangle=140,
           wedgeprops={"edgecolor": "white", "linewidth": 2})
    ax.set_title(f"{value_col} Share by {group_col}", fontsize=13, fontweight="bold")
    plt.tight_layout()
    return result_text, fig, grouped


def analyze_trend_over_time(df: pd.DataFrame, time_col: str, value_col: str):
    """Line chart of value_col over time_col (monthly if datetime, else sorted)."""
    df_copy = df.copy()
    if pd.api.types.is_datetime64_any_dtype(df_copy[time_col]):
        df_copy["_period"] = df_copy[time_col].dt.to_period("M")
        grouped = df_copy.groupby("_period")[value_col].sum()
        grouped.index = grouped.index.astype(str)
        x_label = f"{time_col} (monthly)"
    else:
        grouped = df_copy.groupby(time_col)[value_col].sum().sort_index()
        x_label = time_col

    best_idx = grouped.idxmax()
    best_val = grouped.max()
    fmt      = f"${best_val:,.2f}" if _is_money(value_col) else f"{best_val:,.2f}"
    result_text = f"Peak at {best_idx} with {fmt} in {value_col}"

    xs = list(range(len(grouped)))
    fig, ax = plt.subplots(figsize=(max(7, len(grouped) * 0.8), 4))
    ax.plot(xs, grouped.values, marker="o", color="#2e6da4",
            linewidth=2.5, markersize=8, markerfacecolor="white", markeredgewidth=2)
    ax.fill_between(xs, grouped.values, alpha=0.15, color="#2e6da4")
    ax.set_xticks(xs)
    ax.set_xticklabels(grouped.index.astype(str), rotation=20, ha="right")
    ax.set_title(f"{value_col} Trend over {x_label}", fontsize=13, fontweight="bold")
    ax.set_xlabel(x_label)
    ax.set_ylabel(value_col)
    for x, y in zip(xs, grouped.values):
        ax.annotate(f"{y:,.2f}", (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=9)
    plt.tight_layout()
    return result_text, fig, grouped


def analyze_summary_stats(df: pd.DataFrame, value_cols: list):
    """Descriptive stats (count, mean, min, max, std, total) for selected numeric cols."""
    stats  = df[value_cols].describe().T[["count", "mean", "min", "max", "std"]].round(2)
    totals = df[value_cols].sum()
    result_text = " | ".join(
        [f"{c} total: {totals[c]:,.2f}" for c in value_cols]
    )

    palette = ["#2e6da4", "#4a90d9", "#7fbce8", "#b3d7f2", "#1e3a5f",
               "#90b8d8", "#4682b4", "#5f9ea0", "#87ceeb", "#cfe2f3"]
    fig, ax = plt.subplots(figsize=(max(6, len(value_cols) * 1.4), 4))
    bars = ax.bar(value_cols, totals.values,
                  color=palette[:len(value_cols)], edgecolor="white")
    ax.set_title("Total by Column", fontsize=13, fontweight="bold")
    ax.set_ylabel("Total")
    ax.tick_params(axis="x", rotation=15)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.01,
                f"{bar.get_height():,.2f}", ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    return result_text, fig, stats


# =============================================================================
# SECTION 3 – LLM API INTEGRATION
# Sends a summary of the analysis to an LLM and returns business insights.
# =============================================================================

def build_dataset_summary(df: pd.DataFrame) -> str:
    """
    Build a dynamic text summary of any dataset for the LLM prompt.
    Works with any column names and types.
    """
    cols   = detect_columns(df)
    lines  = [
        f"Dataset Summary:",
        f"- Rows: {len(df):,} | Columns: {len(df.columns)}",
        f"- All columns: {', '.join(df.columns.tolist())}",
    ]
    # Numeric column stats
    for col in cols["numeric"]:
        lines.append(
            f"- {col}: min={df[col].min():,.2f}, max={df[col].max():,.2f}, "
            f"mean={df[col].mean():,.2f}, total={df[col].sum():,.2f}"
        )
    # Categorical column summaries
    for col in cols["categorical"]:
        top_vals = df[col].value_counts().head(3).index.tolist()
        lines.append(
            f"- {col}: {df[col].nunique()} unique values "
            f"(top: {', '.join(str(v) for v in top_vals)})"
        )
    # Datetime column ranges
    for col in cols["datetime"]:
        lines.append(
            f"- {col}: {df[col].min().strftime('%Y-%m-%d')} "
            f"to {df[col].max().strftime('%Y-%m-%d')}"
        )
    return "\n".join(lines)


def call_llm_api(analysis_type: str, dataset_summary: str) -> str:
    """
    Send a prompt to the Bosch GenAI Farm and return the AI-generated insight.

    Authentication uses the custom header:
        genaiplatform-farm-subscription-key: <LLM_API_KEY>

    Proxy is disabled (None) — the app runs inside the Bosch network / VPN.

    Parameters
    ----------
    analysis_type  : The analysis the user just ran (used to focus the prompt)
    dataset_summary: Compact text summary of the dataset stats
    """

    # ----- Build the prompt -----
    prompt = (
        f"You are a senior business analyst. A user has just run a sales analysis "
        f"called '{analysis_type}'.\n\n"
        f"{dataset_summary}\n\n"
        f"Based on the analysis '{analysis_type}', provide:\n"
        f"1. A clear explanation of what the result means in simple business language.\n"
        f"2. Two or three actionable business recommendations.\n"
        f"3. Any risks or opportunities you see in this data.\n\n"
        f"Keep the response concise (under 200 words) and avoid technical jargon."
    )

    # ----- Bosch GenAI Farm endpoint -----
    url = f"{LLM_BASE_URL}/deployments/{LLM_DEPLOYMENT}/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "genaiplatform-farm-subscription-key": LLM_API_KEY,  # Bosch-specific auth header
    }

    payload = {
        "model": LLM_MODEL,   # exact model value required by the farm
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 512,
        "temperature": 0.7,
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            proxies=None,   # no proxy — direct connection inside Bosch network/VPN
            timeout=30
        )
        response.raise_for_status()
        payload_resp = response.json()
        return payload_resp["choices"][0]["message"]["content"]

    except requests.exceptions.Timeout:
        return "⚠️ The Bosch LLM API timed out. Please try again."
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response else "unknown"
        if code == 401:
            return "⚠️ Invalid key. Please check LLM_API_KEY in app.py."
        elif code == 429:
            return "⚠️ Rate limit reached. Please wait a moment and try again."
        else:
            return f"⚠️ API error (HTTP {code}): {str(e)}"
    except Exception as e:
        return f"⚠️ Unexpected error: {str(e)}"


def _md(text: str) -> str:
    """
    Convert basic markdown to inline HTML so text renders correctly
    inside custom HTML blocks (unsafe_allow_html=True).
    Handles: **bold**, *italic*, `code`
    """
    import re
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*',     r'<em>\1</em>',         text)
    text = re.sub(r'`(.+?)`',        r'<code>\1</code>',     text)
    return text


# =============================================================================
# SECTION 4 – STREAMLIT UI
# =============================================================================

def main():
    # -------------------------------------------------------------------------
    # Page Header
    # -------------------------------------------------------------------------
    st.markdown("""
    <div class="main-header">
        <h1>📊 AI Sales Performance Analyzer</h1>
        <p>Upload any dataset &amp; get instant analysis with AI-powered business insights</p>
        <span class="header-badge">🚀 Powered by Bosch GenAI</span>
        <span class="header-badge">📂 Any CSV Supported</span>
        <span class="header-badge">🤖 v1.1</span>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # SIDEBAR – Configuration
    # -------------------------------------------------------------------------
    with st.sidebar:
        # Brand block
        st.markdown("""
        <div class="sidebar-brand">
            <div class="sb-icon">📊</div>
            <div class="sb-title">Sales Analyzer</div>
            <div class="sb-sub">AI-Powered · Any Dataset</div>
        </div>
        """, unsafe_allow_html=True)

        # Dataset section
        st.markdown('<p style="color:#fff;font-size:0.95rem;font-weight:700;margin:14px 0 6px;letter-spacing:.3px;">📁 Dataset</p>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Upload a CSV or Excel file",
            type=["csv", "xlsx", "xls"],
            help="Upload your own CSV (.csv) or Excel (.xlsx / .xls) file"
        )
        if uploaded_file is not None:
            st.success(f"✅ {uploaded_file.name}")

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # AI model section
        st.markdown('<p style="color:#fff;font-size:0.95rem;font-weight:700;margin:14px 0 6px;letter-spacing:.3px;">🤖 AI Model</p>', unsafe_allow_html=True)
        st.markdown("""
        <div class="sidebar-section">
            <span class="model-pill">🏭 Bosch GenAI Farm</span>
            <span class="model-pill">🛠️ v1.1</span>
            <span class="model-pill">🔑 Key Embedded</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align:center; opacity:.5; font-size:.75rem; color:#94a3b8 !important;">
            AI Sales Analyzer &copy; 2026
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # LOAD DATA  (only from uploaded file – no default)
    # -------------------------------------------------------------------------
    if uploaded_file is None:
        # ── Welcome / upload prompt screen ──
        st.markdown("""
        <div style="
            display:flex; flex-direction:column; align-items:center; justify-content:center;
            padding: 60px 20px; text-align:center;
        ">
            <div style="font-size:5rem; margin-bottom:16px;">📂</div>
            <h2 style="color:#1e3a5f; font-size:1.8rem; font-weight:700; margin:0 0 10px;">
                No Dataset Loaded
            </h2>
            <p style="color:#64748b; font-size:1.05rem; max-width:480px; line-height:1.7; margin:0 0 28px;">
                Upload a CSV file using the sidebar to get started.
                The app will analyse your data and generate AI-powered business insights.
            </p>
            <div style="
                background: linear-gradient(135deg,#eff6ff,#dbeafe);
                border:1px solid #bfdbfe; border-radius:12px;
                padding:16px 28px; color:#1e40af; font-size:0.95rem; max-width:420px;
            ">
                👈 Open the <strong>sidebar</strong> and click
                <strong>Upload a CSV file</strong> to begin.
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    try:
        df = load_uploaded_data(uploaded_file.getvalue(), uploaded_file.name)
    except Exception as e:
        st.error(f"❌ Could not load file: {e}")
        st.stop()

    # -------------------------------------------------------------------------
    # TAB LAYOUT  (Dataset | Analysis | AI Insights)
    # -------------------------------------------------------------------------
    tab_data, tab_analysis, tab_ai = st.tabs(
        ["📋 Dataset", "📈 Analysis", "🤖 AI Insights"]
    )

    # =========================================================================
    # TAB 1 – DATASET VIEWER
    # =========================================================================
    with tab_data:
        st.markdown('<p class="section-title">🗄️ Dataset Overview</p><p class="section-sub">Explore the structure and content of your loaded dataset</p>', unsafe_allow_html=True)

        # Detect columns
        dc = detect_columns(df)
        num_cols = dc["numeric"]
        cat_cols = dc["categorical"]
        dt_cols  = dc["datetime"]

        # Top gradient metric cards
        card_colors = ["mc-blue", "mc-teal", "mc-violet", "mc-rose"]
        card_icons  = ["📊", "📌", "🔢", "🏷️"]
        card_labels = ["Total Rows", "Total Columns", "Numeric Cols", "Categorical Cols"]
        card_values = [f"{len(df):,}", str(len(df.columns)), str(len(num_cols)), str(len(cat_cols))]

        c1, c2, c3, c4 = st.columns(4)
        for col_widget, color, icon, label, value in zip(
            [c1, c2, c3, c4], card_colors, card_icons, card_labels, card_values
        ):
            col_widget.markdown(f"""
            <div class="metric-card {color}">
                <div class="mc-label">{label}</div>
                <div class="mc-value">{value}</div>
                <div class="mc-icon">{icon}</div>
            </div>""", unsafe_allow_html=True)

        # Numeric totals row
        if num_cols:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p style="font-size:0.95rem;font-weight:700;color:#374151;margin:0 0 8px;">🔢 Numeric Column Totals</p>', unsafe_allow_html=True)
            num_c = st.columns(min(len(num_cols), 4))
            nc_colors = ["mc-indigo", "mc-amber", "mc-teal", "mc-rose"]
            for i, nc in enumerate(num_cols[:4]):
                num_c[i].markdown(f"""
                <div class="metric-card {nc_colors[i % 4]}">
                    <div class="mc-label">{nc} (Total)</div>
                    <div class="mc-value">{df[nc].sum():,.1f}</div>
                    <div class="mc-icon">∑</div>
                </div>""", unsafe_allow_html=True)

        st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)

        # Full dataset table
        st.markdown('<p style="font-size:1.05rem;font-weight:700;color:#1e3a5f;margin:12px 0 6px;">📊 Full Dataset</p>', unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Column info
        st.markdown('<p style="font-size:1.05rem;font-weight:700;color:#1e3a5f;margin:16px 0 6px;">🛠️ Column Info</p>', unsafe_allow_html=True)
        col_info_rows = []
        for c in df.columns:
            col_info_rows.append({
                "Column":         c,
                "Type":           str(df[c].dtype),
                "Non-Null Count": int(df[c].notna().sum()),
                "Unique Values":  int(df[c].nunique()),
                "Sample Value":   str(df[c].dropna().iloc[0]) if df[c].notna().any() else "N/A",
            })
        st.dataframe(pd.DataFrame(col_info_rows), use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 2 – ANALYSIS
    # =========================================================================
    with tab_analysis:
        st.markdown('<p class="section-title">📈 Run a Sales Analysis</p><p class="section-sub">Choose an analysis type and select which columns to use, then click ▶ Run Analysis</p>', unsafe_allow_html=True)

        # Detect available column types from the loaded dataset
        _dc       = detect_columns(df)
        num_cols  = _dc["numeric"]
        cat_cols  = _dc["categorical"]
        dt_cols   = _dc["datetime"]
        group_opts = cat_cols + dt_cols   # columns usable as a grouping / X axis

        if not num_cols:
            st.warning(
                "⚠️ No numeric columns found. Please upload a dataset "
                "with at least one numeric column to run analyses."
            )
            st.stop()

        analysis_options = {
            "Top Performer":      "Which group has the highest total for a chosen value column?",
            "Bottom Performer":   "Which group has the lowest total for a chosen value column?",
            "Category Breakdown": "Pie chart showing how a value is split across groups",
            "Trend Over Time":    "How does a value change across a time or ordered column?",
            "Summary Statistics": "Descriptive stats (min, max, mean, total) for numeric columns",
        }

        selected_analysis = st.selectbox(
            "Select Analysis Type",
            options=list(analysis_options.keys()),
            format_func=lambda x: f"{x}  —  {analysis_options[x]}"
        )

        # Column selectors – shown conditionally based on analysis type
        if selected_analysis in ("Top Performer", "Bottom Performer", "Category Breakdown"):
            if not group_opts:
                st.warning("⚠️ No categorical or datetime columns found for grouping.")
                st.stop()
            group_col = st.selectbox("Group By Column", options=group_opts, key="grp_col")
            value_col = st.selectbox("Value Column (numeric)", options=num_cols, key="val_col")

        elif selected_analysis == "Trend Over Time":
            time_opts = dt_cols + cat_cols
            if not time_opts:
                st.warning("⚠️ No datetime or categorical columns found for the time axis.")
                st.stop()
            group_col = st.selectbox("Time / Group Column", options=time_opts, key="time_col")
            value_col = st.selectbox("Value Column (numeric)", options=num_cols, key="val_col2")

        elif selected_analysis == "Summary Statistics":
            selected_num_cols = st.multiselect(
                "Select Numeric Columns",
                options=num_cols,
                default=num_cols[:min(4, len(num_cols))]
            )

        run_btn = st.button("▶ Run Analysis", type="primary", use_container_width=True)

        if run_btn:
            st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)
            st.markdown(f'<p class="section-title">🔍 Results: {selected_analysis}</p>', unsafe_allow_html=True)

            # Dispatch to the correct dynamic analysis function
            if selected_analysis == "Top Performer":
                result_text, fig, detail_df = analyze_top_performer(df, group_col, value_col)
            elif selected_analysis == "Bottom Performer":
                result_text, fig, detail_df = analyze_bottom_performer(df, group_col, value_col)
            elif selected_analysis == "Category Breakdown":
                result_text, fig, detail_df = analyze_category_breakdown(df, group_col, value_col)
            elif selected_analysis == "Trend Over Time":
                result_text, fig, detail_df = analyze_trend_over_time(df, group_col, value_col)
            elif selected_analysis == "Summary Statistics":
                if not selected_num_cols:
                    st.warning("⚠️ Please select at least one numeric column.")
                    st.stop()
                result_text, fig, detail_df = analyze_summary_stats(df, selected_num_cols)

            # Show result card
            st.markdown(f"""
            <div class="result-card">
                <h3>🔍 {selected_analysis}</h3>
                <p>{_md(result_text)}</p>
            </div>
            """, unsafe_allow_html=True)

            # Show chart + breakdown table
            col_chart, col_data = st.columns([2, 1])
            with col_chart:
                st.pyplot(fig)
            with col_data:
                st.markdown('<p style="font-size:0.9rem;font-weight:700;color:#374151;margin:0 0 6px;">Breakdown Table</p>', unsafe_allow_html=True)
                if isinstance(detail_df, pd.Series):
                    st.dataframe(
                        detail_df.reset_index().rename(
                            columns={detail_df.name or 0: "Value"}
                        ),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.dataframe(detail_df, use_container_width=True)

            # Store for AI tab
            st.session_state["last_analysis"]    = selected_analysis
            st.session_state["last_result_text"] = result_text
            st.session_state["dataset_summary"]  = build_dataset_summary(df)

            st.markdown(
                '<div class="tip-banner">💡 Head over to the <b>🤖 AI Insights</b> tab '
                'to get AI-generated recommendations for this analysis.</div>',
                unsafe_allow_html=True
            )

    # =========================================================================
    # TAB 3 – AI INSIGHTS
    # =========================================================================
    with tab_ai:
        st.markdown('<p class="section-title">🤖 AI-Generated Business Insights</p><p class="section-sub">After running an analysis, ask the AI to explain the results and suggest actions</p>', unsafe_allow_html=True)

        # Show last analysis context if available
        if "last_analysis" in st.session_state:
            st.markdown(f"""
            <div class="result-card">
                <h3>📌 Last Analysis</h3>
                <p><strong>{st.session_state['last_analysis']}</strong> &mdash;
                {_md(st.session_state['last_result_text'])}</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="tip-banner">⚠️ No analysis run yet — go to the <b>📈 Analysis</b> tab first.</div>', unsafe_allow_html=True)

        st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)

        # Custom question (optional)
        custom_question = st.text_area(
            "Optional: Add a custom question for the AI",
            placeholder=(
                "e.g. What marketing strategy would you recommend based on this data?"
            ),
            height=80
        )

        get_insights_btn = st.button(
            "🤖 Get AI Insights", type="primary", use_container_width=True
        )

        if get_insights_btn:
            if "last_analysis" not in st.session_state:
                st.error("⚠️ Please run an analysis first (📈 Analysis tab).")
                st.stop()

            # Build the summary; append custom question if provided
            summary = st.session_state["dataset_summary"]
            analysis_label = st.session_state["last_analysis"]
            if custom_question.strip():
                analysis_label += f"\n\nAdditional question from user: {custom_question.strip()}"

            with st.spinner("🤖 Thinking … asking the AI for insights …"):
                ai_response = call_llm_api(
                    analysis_type=analysis_label,
                    dataset_summary=summary
                )

            st.markdown('<div class="fancy-divider"></div>', unsafe_allow_html=True)
            st.markdown('<p class="section-title">💡 Business Insights from AI</p>', unsafe_allow_html=True)
            # Convert markdown bold/italic to HTML, then newlines to <br>
            _ai_html = _md(ai_response).replace(chr(10), "<br>")
            st.markdown(f"""
            <div class="ai-box">
                <p>{_ai_html}</p>
            </div>
            """, unsafe_allow_html=True)

            # Also show as plain text so it can be copied easily
            with st.expander("📄 Copy-friendly plain text"):
                import re
                _plain = re.sub(r'\*{1,2}(.+?)\*{1,2}', r'\1', ai_response)
                _plain = re.sub(r'`(.+?)`', r'\1', _plain)
                st.text(_plain)




# =============================================================================
# ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    main()
