
"""Trade Journal Pro
Run: py -m streamlit run app.py
"""

import datetime as dt
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import analytics as an
import storage as db
import auth
import ui


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Trade Journal | Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

ui.inject_css()


# ==================================================
# CHART THEME
# ==================================================

CHART_TEMPLATE = "plotly_dark"

CHART_LAYOUT = dict(
    template=CHART_TEMPLATE,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(
        family="Inter, sans-serif",
        color="#CBD5E1"
    ),
    margin=dict(l=20, r=20, t=35, b=20),
    hoverlabel=dict(
        bgcolor="#111827",
        font_color="#FFFFFF",
        bordercolor="#10B981"
    ),
    xaxis=dict(
        showgrid=False,
        zeroline=False
    ),
    yaxis=dict(
        gridcolor="rgba(148,163,184,0.12)",
        zeroline=False
    ),
    hovermode="x unified"
)


# ==================================================
# AUTHENTICATION
# ==================================================

if "user" not in st.session_state:
    auth.show_auth_page()
    st.stop()

user_id = st.session_state["user"].id
con = db.connect()


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        ui.brand_html(),
        unsafe_allow_html=True
    )

    st.markdown(
        ui.user_chip(st.session_state["user"].email),
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Add Trade", "Journal", "Import CSV"],
        label_visibility="visible"
    )

    st.divider()

    capital = st.number_input(
        "Starting capital (₹)",
        min_value=1000.0,
        value=100000.0,
        step=1000.0
    )

    st.divider()

    if st.button("Log Out", use_container_width=True):
        auth.sign_out()
        st.session_state.pop("user", None)
        st.rerun()


# ==================================================
# MAIN HEADER
# ==================================================

st.markdown(
    ui.hero(
        "Trade Journal & P&L Analyzer",
        "Track your trades. Understand your performance. Improve your strategy.",
        pill="TRADING ANALYTICS"
    ),
    unsafe_allow_html=True
)


# ==================================================
# ADD TRADE
# ==================================================

if page == "Add Trade":

    st.subheader("➕ Add a New Trade")
    st.caption("Record your completed trade and track its performance.")

    st.markdown("### Trade Information")

    with st.form("add"):

        c1, c2 = st.columns(2)

        with c1:

            symbol = st.text_input(
                "Stock / Asset Symbol",
                placeholder="e.g. TCS, INFY, RELIANCE"
            )

            side = st.selectbox(
                "Trade Direction",
                ["LONG", "SHORT"]
            )

            qty = st.number_input(
                "Quantity",
                min_value=0.01,
                value=10.0,
                step=1.0
            )

        with c2:

            date = st.date_input(
                "Exit Date",
                dt.date.today()
            )

            strat = st.selectbox(
                "Trading Strategy",
                [
                    "Intraday",
                    "Swing",
                    "Breakout",
                    "Reversal",
                    "Scalping",
                    "Other"
                ]
            )

            notes = st.text_input(
                "Trade Notes",
                placeholder="Describe your trade..."
            )

        st.divider()

        st.markdown("### Execution Details")

        p1, p2, p3 = st.columns(3)

        entry = p1.number_input(
            "Entry Price (₹)",
            min_value=0.01,
            value=100.0
        )

        exit_ = p2.number_input(
            "Exit Price (₹)",
            min_value=0.01,
            value=105.0
        )

        fees = p3.number_input(
            "Fees (₹)",
            min_value=0.0,
            value=0.0
        )

        submitted = st.form_submit_button(
            "💾 Save Trade",
            use_container_width=True
        )

        if submitted:

            try:

                db.add_trade(
                    con, user_id, symbol, side, qty,
                    entry, exit_, date, fees,
                    strat, notes
                )

                pnl = an.trade_pnl(
                    side, qty, entry, exit_, fees
                )

                st.success(
                    f"Trade saved successfully! Net P&L: ₹{pnl:,.2f}"
                )

            except ValueError as e:
                st.error(str(e))


# ==================================================
# JOURNAL
# ==================================================

elif page == "Journal":

    st.subheader("📒 Trade Journal")
    st.caption("Search, filter, edit and manage your trading history.")

    rows = db.list_trades(con, user_id)

    if rows:

        df = pd.DataFrame(rows)

        st.markdown("### 🔎 Find Your Trades")

        f1, f2, f3 = st.columns(3)

        with f1:
            search = st.text_input(
                "Search symbol",
                placeholder="Search TCS, INFY..."
            )

        with f2:
            direction = st.selectbox(
                "Trade direction",
                ["All", "LONG", "SHORT"],
                key="journal_direction"
            )

        with f3:
            result_filter = st.selectbox(
                "Trade result",
                ["All", "Profitable", "Loss-making", "Breakeven"],
                key="journal_result"
            )

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["symbol"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        if direction != "All":
            filtered = filtered[
                filtered["side"] == direction
            ]

        if result_filter == "Profitable":
            filtered = filtered[filtered["pnl"] > 0]

        elif result_filter == "Loss-making":
            filtered = filtered[filtered["pnl"] < 0]

        elif result_filter == "Breakeven":
            filtered = filtered[filtered["pnl"] == 0]

        st.caption(
            f"Showing {len(filtered)} of {len(df)} trades"
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("✏️ Edit Trade")

        trade_ids = [r["id"] for r in rows]

        selected_id = st.selectbox(
            "Select Trade ID to edit",
            trade_ids,
            key="edit_trade_id"
        )

        trade = next(
            r for r in rows
            if r["id"] == selected_id
        )

        with st.form("edit_trade"):

            c1, c2, c3 = st.columns(3)

            symbol = c1.text_input(
                "Symbol",
                trade["symbol"]
            )

            side = c2.selectbox(
                "Side",
                ["LONG", "SHORT"],
                index=["LONG", "SHORT"].index(trade["side"])
            )

            qty = c3.number_input(
                "Quantity",
                min_value=0.01,
                value=float(trade["qty"])
            )

            entry = c1.number_input(
                "Entry Price",
                min_value=0.01,
                value=float(trade["entry_price"])
            )

            exit_ = c2.number_input(
                "Exit Price",
                min_value=0.01,
                value=float(trade["exit_price"])
            )

            fees = c3.number_input(
                "Fees",
                min_value=0.0,
                value=float(trade["fees"])
            )

            date = c1.date_input(
                "Exit Date",
                dt.date.fromisoformat(trade["exit_date"])
            )

            strat = c2.text_input(
                "Strategy",
                trade["strategy"]
            )

            notes = c3.text_input(
                "Notes",
                trade["notes"]
            )

            if st.form_submit_button("Update Trade"):

                try:

                    db.update_trade(
                        con, selected_id, user_id, symbol, side,
                        qty, entry, exit_, date,
                        fees, strat, notes
                    )

                    st.success("Trade updated successfully!")
                    st.rerun()

                except ValueError as e:
                    st.error(str(e))

        st.divider()

        st.subheader("🗑️ Delete Trade")

        tid = st.selectbox(
            "Select Trade to Delete",
            trade_ids,
            key="delete_trade_id"
        )

        if st.button("Delete Selected Trade"):

            if db.delete_trade(con, int(tid), user_id):
                st.success("Trade deleted!")
                st.rerun()

    else:
        st.info("No trades available. Add a trade first.")


# ==================================================
# CSV IMPORT
# ==================================================

elif page == "Import CSV":

    st.subheader("📂 Import Trades from CSV")
    st.caption("Upload your trading history and add multiple trades.")

    up = st.file_uploader(
        "Choose CSV file",
        type="csv"
    )

    if up and st.button("Import Trades"):

        try:

            with open("_upload.csv", "wb") as f:
                f.write(up.getbuffer())

            imported, errors = db.import_csv(
                con, "_upload.csv", user_id
            )

            st.success(
                f"Successfully imported {imported} trades!"
            )

            if errors:

                st.warning(
                    f"{len(errors)} rows could not be imported."
                )

                for error in errors:
                    st.error(error)

        except (ValueError, OSError) as e:
            st.error(str(e))


# ==================================================
# INTERACTIVE DASHBOARD
# ==================================================

else:

    st.subheader("📊 Performance Overview")

    rows = db.list_trades(con, user_id)

    if not rows:

        st.info(
            "No trades yet. Add a trade or import sample_trades.csv."
        )

        st.stop()

    df = pd.DataFrame(rows)

    df["exit_date_dt"] = pd.to_datetime(
        df["exit_date"],
        errors="coerce"
    )

    valid_dates = df["exit_date_dt"].dropna()

    if valid_dates.empty:
        st.error("No valid trade dates were found.")
        st.stop()

    # --------------------------------------------------
    # FILTERS
    # --------------------------------------------------

    st.markdown("### 🎛️ Explore Your Performance")

    filter1, filter2, filter3 = st.columns(3)

    with filter1:

        start_date = st.date_input(
            "From",
            value=valid_dates.min().date(),
            key="dashboard_start"
        )

    with filter2:

        end_date = st.date_input(
            "To",
            value=valid_dates.max().date(),
            key="dashboard_end"
        )

    with filter3:

        symbols = (
            ["All Symbols"]
            + sorted(df["symbol"].dropna().unique().tolist())
        )

        selected_symbol = st.selectbox(
            "Stock / Asset",
            symbols,
            key="dashboard_symbol"
        )

    side_filter = st.radio(
        "Trade Direction",
        ["All", "LONG", "SHORT"],
        horizontal=True,
        key="dashboard_side"
    )

    if start_date > end_date:
        st.warning("The starting date cannot be after the ending date.")
        st.stop()

    df = df[
        (df["exit_date_dt"].dt.date >= start_date)
        & (df["exit_date_dt"].dt.date <= end_date)
    ].copy()

    if selected_symbol != "All Symbols":
        df = df[df["symbol"] == selected_symbol]

    if side_filter != "All":
        df = df[df["side"] == side_filter]

    if df.empty:
        st.warning("No trades found for these filters.")
        st.stop()

    df = df.sort_values(
        ["exit_date_dt", "id"]
    ).reset_index(drop=True)

    pnls = df["pnl"].tolist()

    s = an.summarize(pnls, capital)

    total_trades = len(df)
    winning_trades = int((df["pnl"] > 0).sum())
    losing_trades = int((df["pnl"] < 0).sum())

    st.caption(
        f"Analyzing {total_trades} trades matching your filters."
    )

    st.divider()

    # --------------------------------------------------
    # METRIC CARDS
    # --------------------------------------------------

    st.markdown("### 💰 Financial Performance")

    k1, k2, k3 = st.columns(3)

    with k1:
        st.markdown(
            ui.kpi(
                "NET P&L",
                f"₹{s['total_pnl']:,.2f}",
                "Overall trading profit / loss"
            ),
            unsafe_allow_html=True
        )

    with k2:
        st.markdown(
            ui.kpi(
                "TOTAL RETURN",
                f"{s['total_return_pct']:.2f}%",
                "Return on starting capital"
            ),
            unsafe_allow_html=True
        )

    with k3:
        st.markdown(
            ui.kpi(
                "WIN RATE",
                f"{s['win_rate_pct']:.2f}%",
                "Percentage of profitable trades"
            ),
            unsafe_allow_html=True
        )

    k4, k5 = st.columns(2)

    with k4:
        st.markdown(
            ui.kpi(
                "MAX DRAWDOWN",
                f"{s['max_drawdown_pct']:.2f}%",
                "Largest decline from a peak"
            ),
            unsafe_allow_html=True
        )

    with k5:
        st.markdown(
            ui.kpi(
                "PROFIT FACTOR",
                f"{s['profit_factor']:.2f}",
                "Gross profit divided by gross loss"
            ),
            unsafe_allow_html=True
        )

    st.divider()

    # --------------------------------------------------
    # TRADE STATISTICS
    # --------------------------------------------------

    st.markdown("### 📈 Trade Statistics")

    a, b, c = st.columns(3)

    a.metric("Total Trades", total_trades)

    b.metric(
        "Winning Trades",
        winning_trades,
        delta=f"{winning_trades / total_trades * 100:.1f}% of trades"
    )

    c.metric("Losing Trades", losing_trades)

    st.divider()

    # --------------------------------------------------
    # INTERACTIVE EQUITY CURVE
    # --------------------------------------------------

    st.markdown("### 📊 Interactive Performance Analytics")

    equity = list(an.equity_curve(pnls, capital))

    equity_fig = go.Figure()

    equity_fig.add_trace(
        go.Scatter(
            x=list(range(1, len(equity) + 1)),
            y=equity,
            mode="lines+markers",
            name="Portfolio Value",
            line=dict(
                color="#10B981",
                width=3,
                shape="spline"
            ),
            marker=dict(
                size=6,
                color="#34D399"
            ),
            fill="tozeroy",
            fillcolor="rgba(16,185,129,0.08)",
            hovertemplate=(
                "Trade %{x}<br>"
                "Portfolio: ₹%{y:,.2f}"
                "<extra></extra>"
            )
        )
    )

    equity_fig.update_layout(
        **CHART_LAYOUT,
        title="Portfolio Equity Curve",
        xaxis_title="Trade Number",
        yaxis_title="Portfolio Value (₹)",
        height=390
    )

    st.plotly_chart(
        equity_fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True
        }
    )

    # --------------------------------------------------
    # INTERACTIVE DRAWDOWN
    # --------------------------------------------------

    drawdown = list(an.drawdown_series(equity))

    drawdown_fig = go.Figure()

    drawdown_fig.add_trace(
        go.Scatter(
            x=list(range(1, len(drawdown) + 1)),
            y=drawdown,
            mode="lines",
            name="Drawdown",
            line=dict(
                color="#F87171",
                width=2
            ),
            fill="tozeroy",
            fillcolor="rgba(248,113,113,0.15)",
            hovertemplate=(
                "Trade %{x}<br>"
                "Drawdown: %{y:.2f}"
                "<extra></extra>"
            )
        )
    )

    drawdown_fig.update_layout(
        **CHART_LAYOUT,
        title="Portfolio Drawdown",
        xaxis_title="Trade Number",
        yaxis_title="Drawdown",
        height=340
    )

    st.plotly_chart(
        drawdown_fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True
        }
    )

    # --------------------------------------------------
    # SYMBOL P&L AND MONTHLY P&L
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### 💹 P&L by Symbol")

        symbol_pnl = (
            df.groupby("symbol")["pnl"]
            .sum()
            .sort_values()
        )

        symbol_fig = go.Figure()

        symbol_fig.add_trace(
            go.Bar(
                x=symbol_pnl.index,
                y=symbol_pnl.values,
                marker_color=[
                    "#10B981" if value >= 0 else "#F87171"
                    for value in symbol_pnl.values
                ],
                text=[
                    f"₹{value:,.2f}"
                    for value in symbol_pnl.values
                ],
                textposition="auto",
                hovertemplate=(
                    "Symbol: %{x}<br>"
                    "P&L: ₹%{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        symbol_fig.update_layout(
            **CHART_LAYOUT,
            title="Profit / Loss by Asset",
            xaxis_title="Asset",
            yaxis_title="P&L (₹)",
            height=350
        )

        st.plotly_chart(
            symbol_fig,
            use_container_width=True
        )

    with col2:

        st.markdown("#### 📅 Monthly P&L")

        df["month"] = df["exit_date_dt"].dt.strftime("%Y-%m")

        monthly_pnl = (
            df.groupby("month")["pnl"]
            .sum()
            .sort_index()
        )

        monthly_fig = go.Figure()

        monthly_fig.add_trace(
            go.Bar(
                x=monthly_pnl.index,
                y=monthly_pnl.values,
                marker_color=[
                    "#10B981" if value >= 0 else "#F87171"
                    for value in monthly_pnl.values
                ],
                text=[
                    f"₹{value:,.2f}"
                    for value in monthly_pnl.values
                ],
                textposition="auto",
                hovertemplate=(
                    "Month: %{x}<br>"
                    "P&L: ₹%{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        monthly_fig.update_layout(
            **CHART_LAYOUT,
            title="Monthly Profit / Loss",
            xaxis_title="Month",
            yaxis_title="P&L (₹)",
            height=350
        )

        st.plotly_chart(
            monthly_fig,
            use_container_width=True
        )

    st.divider()

    # --------------------------------------------------
    # RECENT TRADES
    # --------------------------------------------------

    st.markdown("### 🕒 Recent Trades")

    recent = (
        df.sort_values(
            ["exit_date_dt", "id"],
            ascending=False
        )
        .head(5)
    )

    display_columns = [
        "symbol",
        "side",
        "qty",
        "entry_price",
        "exit_price",
        "pnl",
        "exit_date"
    ]

    st.dataframe(
        recent[display_columns],
        use_container_width=True,
        hide_index=True
    )
