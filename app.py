from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


# -----------------------------------------------------------------------------
# App configuration and storage
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Luma — Expense Tracker",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = Path(__file__).with_name("Expense.json")
DATA_KEY = "Expense"


def load_expenses() -> list[dict[str, Any]]:
    """Load expenses from the JSON file, preserving the original project format."""
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            payload = json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        st.error(f"Could not read {DATA_FILE.name}: {exc}")
        return []

    if not isinstance(payload, dict) or not isinstance(payload.get(DATA_KEY), list):
        st.error("Your Expense.json file has an unexpected format. Expected {\"Expense\": [...]}.")
        return []

    cleaned: list[dict[str, Any]] = []
    for item in payload[DATA_KEY]:
        if not isinstance(item, dict):
            continue
        try:
            cleaned.append(
                {
                    "id": str(item.get("id", "")),
                    "ExpenseName": str(item.get("ExpenseName", "Untitled expense")),
                    "ExpenseCategory": str(item.get("ExpenseCategory", "Other")),
                    "ExpenseAmount": float(item.get("ExpenseAmount", 0)),
                    "ExpenseDate": str(item.get("ExpenseDate", date.today().isoformat())),
                }
            )
        except (TypeError, ValueError):
            # Skip malformed rows instead of preventing the rest of the app from opening.
            continue
    return cleaned


def save_expenses(expenses: list[dict[str, Any]]) -> None:
    """Write the data atomically so an interrupted write is less likely to corrupt it."""
    temporary_file = DATA_FILE.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump({DATA_KEY: expenses}, file, indent=4, ensure_ascii=False)
    temporary_file.replace(DATA_FILE)


def parse_expense_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
            try:
                return datetime.strptime(value, fmt).date()
            except (TypeError, ValueError):
                continue
    return date.today()


def money(value: float) -> str:
    return f"₹{value:,.2f}"


def make_expense_id() -> str:
    return f"EXP-{datetime.now():%y%m%d}-{uuid.uuid4().hex[:5].upper()}"


def to_dataframe(expenses: list[dict[str, Any]]) -> pd.DataFrame:
    columns = ["id", "ExpenseName", "ExpenseCategory", "ExpenseAmount", "ExpenseDate"]
    if not expenses:
        return pd.DataFrame(columns=columns + ["Date", "Month"])

    frame = pd.DataFrame(expenses)
    frame["ExpenseAmount"] = pd.to_numeric(frame["ExpenseAmount"], errors="coerce").fillna(0.0)
    frame["Date"] = frame["ExpenseDate"].map(parse_expense_date)
    frame["Month"] = pd.to_datetime(frame["Date"]).dt.to_period("M").astype(str)
    frame["ExpenseCategory"] = frame["ExpenseCategory"].fillna("Other").astype(str).str.strip().replace("", "Other")
    return frame.sort_values("Date", ascending=False).reset_index(drop=True)


# -----------------------------------------------------------------------------
# Visual theme
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --page: #080D18;
        --surface: #111B2C;
        --surface-2: #17243A;
        --line: #26364E;
        --text: #F3F7FF;
        --muted: #A7B5CA;
        --teal: #45E0BE;
        --cyan: #64CFFF;
        --purple: #A78BFA;
        --danger: #FF718B;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 82% 0%, rgba(42, 119, 158, .16), transparent 34%),
          radial-gradient(ellipse at 4% 25%, rgba(104, 73, 185, .12), transparent 30%),
          var(--page);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(8, 13, 24, .75); }
    [data-testid="stToolbar"] { right: 1rem; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1727 0%, #0A1220 100%);
        border-right: 1px solid rgba(120, 154, 190, .16);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }

    h1, h2, h3, h4 {
        color: var(--text) !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -0.035em;
    }
    h1 { font-size: 2.05rem !important; font-weight: 700 !important; }
    h2 { font-size: 1.4rem !important; }
    p, label, [data-testid="stCaptionContainer"] { color: var(--muted); }

    .brand-lockup {
        display: flex; align-items: center; gap: 11px;
        padding: 5px 4px 22px 4px;
    }
    .brand-mark {
        display: grid; place-items: center;
        width: 38px; height: 38px; border-radius: 13px;
        color: #06151A; font-size: 20px; font-weight: 800;
        background: linear-gradient(135deg, #6AF0CD, #58BFF8);
        box-shadow: 0 0 22px rgba(69, 224, 190, .30);
    }
    .brand-name { color: var(--text); font: 700 20px 'Space Grotesk', sans-serif; }
    .brand-sub { color: #8293AA; font-size: 10px; letter-spacing: .16em; text-transform: uppercase; margin-top: 1px; }

    .eyebrow {
        color: var(--teal); text-transform: uppercase; letter-spacing: .16em;
        font-size: .70rem; font-weight: 700; margin-bottom: 8px;
    }
    .page-subtitle { color: var(--muted); margin-top: -10px; font-size: .96rem; }
    .top-pill {
        display: inline-flex; align-items: center; gap: 7px;
        padding: 7px 11px; border-radius: 999px;
        background: rgba(69, 224, 190, .09);
        border: 1px solid rgba(69, 224, 190, .24);
        color: #9AF5DE; font-size: .76rem; font-weight: 600;
    }
    .metric-card {
        background: linear-gradient(145deg, rgba(23, 36, 58, .96), rgba(15, 26, 43, .98));
        border: 1px solid rgba(135, 165, 202, .16);
        border-radius: 18px; padding: 18px 19px 17px 19px;
        min-height: 132px;
        box-shadow: 0 8px 28px rgba(0,0,0,.14), inset 0 1px 0 rgba(255,255,255,.025);
        position: relative; overflow: hidden;
    }
    .metric-card:after {
        content: ''; position: absolute; width: 105px; height: 105px; right: -43px; top: -48px;
        border-radius: 50%; background: rgba(69, 224, 190, .10); filter: blur(18px);
    }
    .metric-label { color: #A7B5CA; font-size: .82rem; font-weight: 500; }
    .metric-value { color: #F5F8FF; font: 700 1.72rem 'Space Grotesk', sans-serif; margin-top: 11px; letter-spacing: -.045em; }
    .metric-note { color: #8293AA; font-size: .72rem; margin-top: 5px; }
    .section-heading { color: var(--text); font: 600 1.12rem 'Space Grotesk', sans-serif; margin: 8px 0 3px 0; }
    .section-note { color: #91A2B8; font-size: .82rem; margin-bottom: 12px; }
    .panel {
        background: rgba(17, 27, 44, .86); border: 1px solid rgba(135, 165, 202, .14);
        border-radius: 18px; padding: 17px 18px;
    }
    .empty-state {
        background: rgba(17, 27, 44, .75); border: 1px dashed #354863;
        border-radius: 16px; padding: 28px; text-align: center; color: #A7B5CA;
    }
    .success-note { color: #8BF0D5; font-size: .86rem; }
    .danger-note { color: #FF9DAF; font-size: .86rem; }

    /* Inputs: maintain clear separation between text, field and background. */
    [data-baseweb="input"] > div, [data-baseweb="textarea"] > div,
    [data-baseweb="select"] > div, [data-testid="stDateInput"] input,
    [data-testid="stNumberInput"] input {
        background: #0D1728 !important;
        border: 1px solid #344762 !important;
        color: #F4F7FF !important;
        border-radius: 10px !important;
    }
    input, textarea { color: #F4F7FF !important; }
    [data-baseweb="select"] * { color: #F4F7FF !important; }
    [data-testid="stForm"] {
        background: rgba(17, 27, 44, .78); border: 1px solid rgba(135, 165, 202, .15);
        padding: 20px; border-radius: 18px;
    }
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(110deg, #51E2C1, #62C9F7) !important;
        color: #06151C !important; border: 0 !important; border-radius: 10px !important;
        font-weight: 700 !important; min-height: 42px;
        box-shadow: 0 5px 18px rgba(69, 224, 190, .18);
        transition: transform .15s ease, box-shadow .15s ease;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px); box-shadow: 0 7px 24px rgba(69, 224, 190, .30);
        color: #041118 !important;
    }
    .stButton > button[kind="secondary"] {
        background: #1A2940 !important; color: #EAF2FF !important;
        border: 1px solid #3A506D !important; box-shadow: none;
    }
    [data-testid="stRadio"] label { color: #C4D0E1 !important; }
    [data-testid="stRadio"] [data-testid="stMarkdownContainer"] p { color: #C4D0E1 !important; }
    [data-testid="stDataFrame"] { border: 1px solid #26364E; border-radius: 12px; overflow: hidden; }
    hr { border-color: rgba(135, 165, 202, .15) !important; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Load app data and build navigation
# -----------------------------------------------------------------------------
if "expenses" not in st.session_state:
    st.session_state.expenses = load_expenses()

expenses: list[dict[str, Any]] = st.session_state.expenses
frame = to_dataframe(expenses)

if st.session_state.pop("navigate_to_add", False):
    st.session_state["page_selection"] = "Add expense"

with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
          <div class="brand-mark">✦</div>
          <div><div class="brand-name">luma</div><div class="brand-sub">expense tracker</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div class='eyebrow'>WORKSPACE</div>", unsafe_allow_html=True)
    page = st.radio(
        "Navigate",
        ["Overview", "Add expense", "Transactions", "Analytics"],
        label_visibility="collapsed",
        format_func=lambda x: {
            "Overview": "⌂   Overview",
            "Add expense": "＋   Add expense",
            "Transactions": "▤   Transactions",
            "Analytics": "◒   Analytics",
        }[x],
        key="page_selection",
    )
    st.divider()
    st.markdown("<div class='eyebrow'>YOUR DATA</div>", unsafe_allow_html=True)
    st.caption(f"{len(expenses)} transaction{'s' if len(expenses) != 1 else ''} saved locally")
    st.caption("Storage: Expense.json")
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    st.caption("Luma · Personal finance, made clearer.")


def page_header(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(f"<div class='eyebrow'>{kicker}</div>", unsafe_allow_html=True)
    st.title(title)
    st.markdown(f"<div class='page-subtitle'>{subtitle}</div>", unsafe_allow_html=True)
    st.write("")


def metric_card(label: str, value: str, note: str, accent: str = "#45E0BE") -> None:
    st.markdown(
        f"""
        <div class="metric-card" style="--accent:{accent}">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_expense_table(data: pd.DataFrame) -> None:
    if data.empty:
        st.markdown("<div class='empty-state'>No transactions match this view yet.</div>", unsafe_allow_html=True)
        return

    display = data[["ExpenseDate", "ExpenseName", "ExpenseCategory", "ExpenseAmount", "id"]].copy()
    display.columns = ["Date", "Description", "Category", "Amount (₹)", "Expense ID"]
    display["Amount (₹)"] = display["Amount (₹)"].map(lambda x: f"₹{x:,.2f}")
    st.dataframe(display, hide_index=True, use_container_width=True)


# -----------------------------------------------------------------------------
# Overview
# -----------------------------------------------------------------------------
if page == "Overview":
    page_header("YOUR FINANCIAL SNAPSHOT", "Good to see you.", "A clear view of where your money is going.")
    st.markdown("<div class='top-pill'>✦ &nbsp; YOUR PERSONAL MONEY SPACE</div>", unsafe_allow_html=True)
    st.write("")

    total = float(frame["ExpenseAmount"].sum()) if not frame.empty else 0.0
    count = len(frame)
    average = total / count if count else 0.0
    current_month = date.today().strftime("%Y-%m")
    month_total = float(frame.loc[frame["Month"] == current_month, "ExpenseAmount"].sum()) if not frame.empty else 0.0

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        metric_card("TOTAL EXPENSES", money(total), "Across all recorded transactions", "#45E0BE")
    with c2:
        metric_card("THIS MONTH", money(month_total), date.today().strftime("%B %Y"), "#64CFFF")
    with c3:
        metric_card("TRANSACTIONS", f"{count:,}", f"Average transaction · {money(average)}", "#A78BFA")

    st.write("")
    if frame.empty:
        st.markdown(
            "<div class='empty-state'><div style='font-size:28px;margin-bottom:8px'>✦</div>Nothing here yet. Add your first expense to bring your dashboard to life.</div>",
            unsafe_allow_html=True,
        )
        if st.button("＋  Add your first expense", use_container_width=False):
            st.session_state["navigate_to_add"] = True
            st.rerun()
    else:
        left, right = st.columns([1.35, 1], gap="large")
        with left:
            st.markdown("<div class='section-heading'>Spending over time</div><div class='section-note'>Your monthly expense trend</div>", unsafe_allow_html=True)
            monthly = frame.groupby("Month", as_index=False)["ExpenseAmount"].sum().sort_values("Month").tail(8)
            monthly["Month label"] = pd.to_datetime(monthly["Month"] + "-01").dt.strftime("%b %y")
            fig = px.bar(monthly, x="Month label", y="ExpenseAmount")
            fig.update_traces(marker_color="#45E0BE", marker_line_width=0, opacity=.9, hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>")
            fig.update_layout(
                template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=5, r=5, t=10, b=5), height=280, showlegend=False,
                xaxis_title=None, yaxis_title=None, font=dict(color="#A7B5CA"),
                yaxis=dict(gridcolor="rgba(135,165,202,.13)", tickprefix="₹", zeroline=False),
                xaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        with right:
            st.markdown("<div class='section-heading'>Where it goes</div><div class='section-note'>Expense split by category</div>", unsafe_allow_html=True)
            categories = frame.groupby("ExpenseCategory", as_index=False)["ExpenseAmount"].sum().sort_values("ExpenseAmount", ascending=False)
            fig = px.pie(categories, names="ExpenseCategory", values="ExpenseAmount", hole=.68)
            fig.update_traces(textposition="inside", textinfo="percent", marker=dict(line=dict(color="#111B2C", width=3)), hovertemplate="%{label}<br>₹%{value:,.2f}<extra></extra>")
            fig.update_layout(
                template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0), height=280, showlegend=True,
                legend=dict(orientation="h", y=-.12, x=.5, xanchor="center", font=dict(size=10, color="#A7B5CA")),
                font=dict(color="#A7B5CA"),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("<div class='section-heading'>Recent transactions</div><div class='section-note'>Your latest activity</div>", unsafe_allow_html=True)
        show_expense_table(frame.head(5))


# -----------------------------------------------------------------------------
# Add expense
# -----------------------------------------------------------------------------
elif page == "Add expense":
    page_header("NEW TRANSACTION", "Add an expense.", "Capture the details now. Your totals and insights will update automatically.")

    with st.form("add_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2, gap="large")
        with col1:
            name = st.text_input("Expense name", placeholder="e.g. Lunch with friends")
            category = st.text_input("Category", placeholder="e.g. Food, Travel, Shopping")
        with col2:
            amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0, format="%.2f")
            expense_date = st.date_input("Date", value=date.today(), format="DD/MM/YYYY")
        st.caption("An expense ID will be generated automatically for you.")
        submitted = st.form_submit_button("Save expense  →", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Please enter an expense name.")
        elif not category.strip():
            st.error("Please enter a category.")
        elif amount <= 0:
            st.error("Amount must be greater than zero.")
        else:
            new_expense = {
                "id": make_expense_id(),
                "ExpenseName": name.strip(),
                "ExpenseCategory": category.strip().title(),
                "ExpenseAmount": round(float(amount), 2),
                "ExpenseDate": expense_date.isoformat(),
            }
            st.session_state.expenses.append(new_expense)
            save_expenses(st.session_state.expenses)
            st.success(f"{new_expense['ExpenseName']} was added successfully.")
            st.rerun()


# -----------------------------------------------------------------------------
# Transactions: search, filter, edit and delete
# -----------------------------------------------------------------------------
elif page == "Transactions":
    page_header("TRANSACTION HISTORY", "All transactions.", "Search, filter, and manage every expense in one place.")

    if frame.empty:
        st.markdown("<div class='empty-state'>No expenses recorded yet. Add your first transaction to get started.</div>", unsafe_allow_html=True)
    else:
        search_col, category_col = st.columns([1.4, 1], gap="medium")
        with search_col:
            search_text = st.text_input("Search", placeholder="Search by name or expense ID…")
        with category_col:
            categories = ["All categories"] + sorted(frame["ExpenseCategory"].dropna().unique().tolist())
            chosen_category = st.selectbox("Category", categories)

        filtered = frame.copy()
        if search_text.strip():
            needle = search_text.strip().lower()
            filtered = filtered[
                filtered["ExpenseName"].str.lower().str.contains(needle, na=False)
                | filtered["id"].str.lower().str.contains(needle, na=False)
            ]
        if chosen_category != "All categories":
            filtered = filtered[filtered["ExpenseCategory"] == chosen_category]

        st.caption(f"Showing {len(filtered)} of {len(frame)} transactions")
        show_expense_table(filtered)

        st.divider()
        st.markdown("<div class='section-heading'>Manage a transaction</div><div class='section-note'>Choose a record to edit or delete it.</div>", unsafe_allow_html=True)
        choices = {
            f"{row['ExpenseDate']}  ·  {row['ExpenseName']}  ·  {money(float(row['ExpenseAmount']))}  ·  {row['id']}": row["id"]
            for _, row in frame.iterrows()
        }
        selected_label = st.selectbox("Select transaction", list(choices.keys()))
        selected_id = choices[selected_label]
        selected = next((item for item in expenses if item["id"] == selected_id), None)

        if selected:
            with st.form("edit_expense_form"):
                edit_col1, edit_col2 = st.columns(2, gap="large")
                with edit_col1:
                    edit_name = st.text_input("Expense name", value=selected["ExpenseName"])
                    edit_category = st.text_input("Category", value=selected["ExpenseCategory"])
                with edit_col2:
                    edit_amount = st.number_input("Amount (₹)", min_value=0.0, value=max(0.0, float(selected["ExpenseAmount"])), step=10.0, format="%.2f")
                    edit_date = st.date_input("Date", value=parse_expense_date(selected["ExpenseDate"]), format="DD/MM/YYYY")
                update_submitted = st.form_submit_button("Save changes  →", use_container_width=True)

            delete_col, _ = st.columns([1, 3])
            with delete_col:
                delete_clicked = st.button("Delete transaction", type="secondary", use_container_width=True)

            if update_submitted:
                if not edit_name.strip() or not edit_category.strip() or edit_amount <= 0:
                    st.error("Enter a name, category, and an amount greater than zero.")
                else:
                    selected["ExpenseName"] = edit_name.strip()
                    selected["ExpenseCategory"] = edit_category.strip().title()
                    selected["ExpenseAmount"] = round(float(edit_amount), 2)
                    selected["ExpenseDate"] = edit_date.isoformat()
                    save_expenses(st.session_state.expenses)
                    st.success("Transaction updated.")
                    st.rerun()

            if delete_clicked:
                st.session_state.expenses = [item for item in st.session_state.expenses if item["id"] != selected_id]
                save_expenses(st.session_state.expenses)
                st.success("Transaction deleted.")
                st.rerun()


# -----------------------------------------------------------------------------
# Analytics
# -----------------------------------------------------------------------------
elif page == "Analytics":
    page_header("SPENDING INSIGHTS", "Understand your spending.", "Explore category totals and monthly patterns from your recorded expenses.")

    if frame.empty:
        st.markdown("<div class='empty-state'>Your analytics will appear here after you add a few expenses.</div>", unsafe_allow_html=True)
    else:
        total = float(frame["ExpenseAmount"].sum())
        highest = frame.loc[frame["ExpenseAmount"].idxmax()]
        top_category = frame.groupby("ExpenseCategory")["ExpenseAmount"].sum().idxmax()
        a, b, c = st.columns(3, gap="medium")
        with a:
            metric_card("TOTAL SPENT", money(total), "All-time total")
        with b:
            metric_card("TOP CATEGORY", str(top_category), "Highest total spend", "#64CFFF")
        with c:
            metric_card("LARGEST EXPENSE", money(float(highest["ExpenseAmount"])), str(highest["ExpenseName"]), "#A78BFA")

        st.write("")
        cat_col, month_col = st.columns(2, gap="large")
        with cat_col:
            st.markdown("<div class='section-heading'>Category breakdown</div><div class='section-note'>How much each category accounts for</div>", unsafe_allow_html=True)
            by_category = frame.groupby("ExpenseCategory", as_index=False)["ExpenseAmount"].sum().sort_values("ExpenseAmount", ascending=True)
            fig = px.bar(by_category, x="ExpenseAmount", y="ExpenseCategory", orientation="h")
            fig.update_traces(marker_color="#64CFFF", hovertemplate="%{y}<br>₹%{x:,.2f}<extra></extra>")
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=5, r=5, t=10, b=5), height=340, xaxis_title=None, yaxis_title=None, font=dict(color="#A7B5CA"), xaxis=dict(gridcolor="rgba(135,165,202,.13)", tickprefix="₹"), yaxis=dict(showgrid=False))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        with month_col:
            st.markdown("<div class='section-heading'>Monthly breakdown</div><div class='section-note'>Your spending month by month</div>", unsafe_allow_html=True)
            by_month = frame.groupby("Month", as_index=False)["ExpenseAmount"].sum().sort_values("Month")
            by_month["Month label"] = pd.to_datetime(by_month["Month"] + "-01").dt.strftime("%b %Y")
            fig = px.line(by_month, x="Month label", y="ExpenseAmount", markers=True)
            fig.update_traces(line=dict(color="#45E0BE", width=3), marker=dict(size=8, color="#45E0BE"), hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>")
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=5, r=5, t=10, b=5), height=340, xaxis_title=None, yaxis_title=None, font=dict(color="#A7B5CA"), yaxis=dict(gridcolor="rgba(135,165,202,.13)", tickprefix="₹"), xaxis=dict(showgrid=False))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        st.markdown("<div class='section-heading'>Category totals</div><div class='section-note'>Sorted from highest to lowest spend</div>", unsafe_allow_html=True)
        category_totals = frame.groupby("ExpenseCategory", as_index=False)["ExpenseAmount"].sum().sort_values("ExpenseAmount", ascending=False)
        category_totals["ExpenseAmount"] = category_totals["ExpenseAmount"].map(money)
        category_totals.columns = ["Category", "Total spent"]
        st.dataframe(category_totals, hide_index=True, use_container_width=True)


st.markdown(
    "<div style='text-align:center;color:#63758F;font-size:.72rem;padding:34px 0 12px'>Made to make money feel a little clearer. &nbsp;✦</div>",
    unsafe_allow_html=True,
)
