import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from src.storage.queries import (
    query_latest_machine_data,
    query_recent_timeseries,
    query_recent_alerts,
)

st.set_page_config(
    page_title="Factory Pulse SaaS Dashboard",
    page_icon="🏭",
    layout="wide"
)



def load_dashboard_data():
    latest_df = query_latest_machine_data()
    timeseries_df = query_recent_timeseries()
    alerts_df = query_recent_alerts()
    return latest_df, timeseries_df, alerts_df


def get_status_color(status: str):
    if status == "CRITICAL":
        return "#ff4d4f"
    if status == "WARNING":
        return "#f59e0b"
    return "#22c55e"


def get_status_bg(status: str):
    if status == "CRITICAL":
        return "linear-gradient(135deg, rgba(255,77,79,0.16), rgba(255,77,79,0.04))"
    if status == "WARNING":
        return "linear-gradient(135deg, rgba(245,158,11,0.16), rgba(245,158,11,0.04))"
    return "linear-gradient(135deg, rgba(34,197,94,0.16), rgba(34,197,94,0.04))"


def get_status_emoji(status: str):
    if status == "CRITICAL":
        return "🔴"
    if status == "WARNING":
        return "🟠"
    return "🟢"


def get_metric_unit(metric: str):
    units = {
        "temperature": "°C",
        "vibration": "Hz",
        "power_usage": "kW"
    }
    return units.get(metric, "")


def get_thresholds(metric: str):
    thresholds = {
        "temperature": {"warning": 90, "critical": 100},
        "vibration": {"warning": 1.0, "critical": 1.5},
        "power_usage": {"warning": None, "critical": None},
    }
    return thresholds.get(metric, {"warning": None, "critical": None})


def calculate_risk_score(row):
    try:
        temp = float(row.get("temperature", 0))
        vib = float(row.get("vibration", 0))
        power = float(row.get("power_usage", 0))
        state = str(row.get("machine_state", "")).upper()
    except Exception:
        return 0.0

    score = 0.0
    score += min((temp / 110.0) * 50.0, 50.0)
    score += min((vib / 2.0) * 40.0, 40.0)

    if power == 0 and state == "ON":
        score += 10.0

    return round(score, 1)


def risk_band(score: float):
    if score >= 65:
        return "HIGH RISK", "#7f1d1d"
    if score >= 40:
        return "MEDIUM RISK", "#92400e"
    return "LOW RISK", "#166534"


def compute_health_score(df: pd.DataFrame):
    if df.empty:
        return 0
    score = 100
    score -= int((df["status"] == "WARNING").sum()) * 15
    score -= int((df["status"] == "CRITICAL").sum()) * 35
    score = max(0, min(score, 100))
    return score


def get_health_label(score: int):
    if score >= 85:
        return "Excellent", "#22c55e"
    if score >= 65:
        return "Stable", "#f59e0b"
    return "At Risk", "#ff4d4f"


def alert_priority(alert_text: str):
    text = str(alert_text).lower()
    if "overheating" in text or "critical" in text:
        return "CRITICAL", "#3b0d0d", "#fecaca", "#7f1d1d"
    if "high" in text or "anomaly" in text or "warning" in text:
        return "WARNING", "#3a2a0d", "#fde68a", "#92400e"
    return "NORMAL", "#0f2e1d", "#bbf7d0", "#166534"



st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top left, #0f172a 0%, #020617 45%, #01040d 100%);
        color: white;
    }

    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 1rem;
        max-width: 1500px;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #151a28 0%, #101522 100%);
        border-right: 1px solid rgba(255,255,255,0.05);
    }

    .topbar {
        background: rgba(17, 24, 39, 0.75);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 22px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.25);
    }

    .brand-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 0.15rem;
    }

    .brand-subtitle {
        color: #94a3b8;
        font-size: 0.98rem;
    }

    .topbar-badge {
        display: inline-block;
        padding: 0.45rem 0.8rem;
        border-radius: 999px;
        background: rgba(59,130,246,0.12);
        color: #93c5fd;
        font-size: 0.82rem;
        font-weight: 700;
        border: 1px solid rgba(59,130,246,0.25);
        margin-right: 0.45rem;
        margin-top: 0.4rem;
    }

    .live-dot-wrap {
        display:flex;
        align-items:center;
        gap:10px;
        margin-top:0.8rem;
    }

    .live-dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #00ff88;
        box-shadow: 0 0 12px #00ff88;
        animation: pulse 1.4s infinite;
    }

    @keyframes pulse {
        0% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.18); opacity: 0.65; }
        100% { transform: scale(1); opacity: 1; }
    }

    .banner {
        border-radius: 18px;
        padding: 0.95rem 1rem;
        margin-bottom: 1rem;
        font-weight: 700;
        border: 1px solid transparent;
    }

    .card {
        background: linear-gradient(135deg, #0f172a, #13203a);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 22px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 8px 24px rgba(0,0,0,0.18);
    }

    .kpi-card {
        background: linear-gradient(135deg, #0f172a, #13203a);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 22px;
        padding: 1rem 1.05rem;
        min-height: 126px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.18);
    }

    .kpi-title {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-bottom: 0.35rem;
    }

    .kpi-value {
        color: white;
        font-size: 2rem;
        font-weight: 800;
        line-height: 1.1;
    }

    .kpi-sub {
        color: #64748b;
        font-size: 0.82rem;
        margin-top: 0.3rem;
    }

    .delta-pill {
        display:inline-block;
        margin-top:0.5rem;
        padding:0.25rem 0.55rem;
        border-radius:999px;
        background:rgba(255,255,255,0.06);
        font-size:0.75rem;
        font-weight:700;
        color:#cbd5e1;
    }

    .section-title {
        color: white;
        font-size: 1.35rem;
        font-weight: 800;
        margin-bottom: 0.8rem;
    }

    .machine-card {
        border-radius: 22px;
        padding: 1rem;
        min-height: 285px;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 10px 25px rgba(0,0,0,0.22);
        color: white;
    }

    .machine-title {
        font-size: 1.12rem;
        font-weight: 800;
        margin-bottom: 0.7rem;
    }

    .machine-line {
        font-size: 0.96rem;
        margin-bottom: 0.32rem;
        color: #e5e7eb;
    }

    .pill {
        display: inline-block;
        padding: 0.3rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 800;
        margin-top: 0.55rem;
        color: white;
    }

    .insight-box {
        border-radius: 18px;
        padding: 0.9rem 1rem;
        margin-top: 0.8rem;
        font-weight: 700;
    }

    .alert-row {
        border-radius: 14px;
        padding: 0.75rem 0.85rem;
        margin-bottom: 0.55rem;
        border: 1px solid transparent;
    }

    hr {
        border: none;
        border-top: 1px solid rgba(255,255,255,0.08);
        margin-top: 1rem;
        margin-bottom: 1rem;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True
)



st.sidebar.markdown("## ⚙️ Dashboard Controls")
refresh = st.sidebar.slider("Auto-refresh every (seconds)", 2, 30, 10)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎛 Filters")

latest_df, timeseries_df, alerts_df = load_dashboard_data()

if latest_df.empty:
    st.warning("No data found yet. Start InfluxDB, subscriber, and simulator first.")
    st.stop()

if "time" in latest_df.columns:
    latest_df["time"] = pd.to_datetime(latest_df["time"])

if not timeseries_df.empty and "time" in timeseries_df.columns:
    timeseries_df["time"] = pd.to_datetime(timeseries_df["time"])

if not alerts_df.empty and "time" in alerts_df.columns:
    alerts_df["time"] = pd.to_datetime(alerts_df["time"])

latest_df["risk_score"] = latest_df.apply(calculate_risk_score, axis=1)

machine_options = ["All"] + sorted(latest_df["machine_id"].dropna().unique().tolist())
status_options = ["All", "NORMAL", "WARNING", "CRITICAL"]
metric_options = ["temperature", "vibration", "power_usage"]
time_range_options = ["Last 5 min", "Last 15 min", "Last 30 min"]

selected_machine = st.sidebar.selectbox("Machine", machine_options)
selected_status = st.sidebar.selectbox("Status", status_options)
selected_metric = st.sidebar.selectbox("Live chart metric", metric_options)
selected_compare_metric = st.sidebar.selectbox("Compare metric", metric_options, index=0)
selected_time_range = st.sidebar.selectbox("Time range", time_range_options, index=2)

st.sidebar.markdown("---")
st.sidebar.markdown("### ℹ️ Dashboard Info")
st.sidebar.write("**Source:** InfluxDB")
st.sidebar.write("**Protocol:** MQTT")
st.sidebar.write("**Processing:** Validation + Alerts")
st.sidebar.write("**Use Case:** Smart Factory Monitoring")
st.sidebar.write("**Product View:** SaaS-style Monitoring Panel")



minutes_map = {
    "Last 5 min": 5,
    "Last 15 min": 15,
    "Last 30 min": 30,
}
selected_minutes = minutes_map[selected_time_range]

filtered_latest = latest_df.copy()
filtered_timeseries = timeseries_df.copy()
filtered_alerts = alerts_df.copy()

if selected_machine != "All":
    filtered_latest = filtered_latest[filtered_latest["machine_id"] == selected_machine]
    if not filtered_timeseries.empty:
        filtered_timeseries = filtered_timeseries[filtered_timeseries["machine_id"] == selected_machine]
    if not filtered_alerts.empty:
        filtered_alerts = filtered_alerts[filtered_alerts["machine_id"] == selected_machine]

if selected_status != "All":
    filtered_latest = filtered_latest[filtered_latest["status"] == selected_status]

if not filtered_timeseries.empty:
    max_time = filtered_timeseries["time"].max()
    time_cutoff = max_time - pd.Timedelta(minutes=selected_minutes)
    filtered_timeseries = filtered_timeseries[filtered_timeseries["time"] >= time_cutoff]

if not filtered_alerts.empty:
    max_alert_time = filtered_alerts["time"].max()
    alert_cutoff = max_alert_time - pd.Timedelta(minutes=selected_minutes)
    filtered_alerts = filtered_alerts[filtered_alerts["time"] >= alert_cutoff]

if filtered_latest.empty:
    st.warning("No machine data matches your selected filters.")
    st.stop()



total_machines = filtered_latest["machine_id"].nunique()
normal_count = int((filtered_latest["status"] == "NORMAL").sum())
warning_count = int((filtered_latest["status"] == "WARNING").sum())
critical_count = int((filtered_latest["status"] == "CRITICAL").sum())
total_alerts = len(filtered_alerts) if not filtered_alerts.empty else 0

health_score = compute_health_score(filtered_latest)
health_label, health_color = get_health_label(health_score)

max_temp_row = filtered_latest.loc[filtered_latest["temperature"].astype(float).idxmax()]
highest_temp_machine = max_temp_row.get("machine_id", "N/A")
highest_temp_value = round(float(max_temp_row.get("temperature", 0)), 2)

risk_row = filtered_latest.loc[filtered_latest["risk_score"].idxmax()]
top_risk_machine = risk_row.get("machine_id", "N/A")
top_risk_score = risk_row.get("risk_score", 0)

active_alert_machine = "N/A"
if not filtered_alerts.empty:
    active_alert_machine = filtered_alerts.iloc[0].get("machine_id", "N/A")

# honest deltas
normal_delta = 0
warning_delta = 0
critical_delta = 0



st.markdown(
    f"""
    <div class="topbar">
        <div class="brand-title">🏭 Factory Pulse Monitoring Cloud</div>
        <div style="margin-top:0.6rem;">
            <span class="topbar-badge">Live MQTT Stream</span>
            <span class="topbar-badge">InfluxDB Time-Series</span>
            <span class="topbar-badge">Smart Alert Engine</span>
            <span class="topbar-badge">Auto Refresh: {refresh}s</span>
            <span class="topbar-badge">System Health: {health_score}%</span>
        </div>
        <div class="live-dot-wrap">
            <div class="live-dot"></div>
            <div style="color:#cbd5e1; font-weight:700;">Live Data Streaming</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

if critical_count > 0:
    st.markdown(
        f'<div class="banner" style="background:#3b0d0d; color:#fecaca; border-color:#7f1d1d;">🚨 {critical_count} critical machine(s) detected. Immediate maintenance action required.</div>',
        unsafe_allow_html=True
    )
elif warning_count > 0:
    st.markdown(
        f'<div class="banner" style="background:#3a2a0d; color:#fde68a; border-color:#92400e;">⚠️ {warning_count} warning machine(s) detected. Preventive monitoring recommended.</div>',
        unsafe_allow_html=True
    )
else:
    st.markdown(
        '<div class="banner" style="background:#0f2e1d; color:#bbf7d0; border-color:#166534;">✅ All visible machines are currently operating in normal condition.</div>',
        unsafe_allow_html=True
    )

k1, k2, k3, k4, k5, k6, k7 = st.columns(7)

with k1:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Total Machines</div>
            <div class="kpi-value">{total_machines}</div>
            <div class="kpi-sub">Machines in current filter</div>
        </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Normal</div>
            <div class="kpi-value" style="color:#22c55e;">{normal_count}</div>
            <div class="kpi-sub">Healthy operating state</div>
            <div class="delta-pill">{normal_delta}</div>
        </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Warnings</div>
            <div class="kpi-value" style="color:#f59e0b;">{warning_count}</div>
            <div class="kpi-sub">Needs inspection</div>
            <div class="delta-pill">{warning_delta}</div>
        </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Critical</div>
            <div class="kpi-value" style="color:#ff4d4f;">{critical_count}</div>
            <div class="kpi-sub">Immediate action</div>
            <div class="delta-pill">{critical_delta}</div>
        </div>
    """, unsafe_allow_html=True)

with k5:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Recent Alerts</div>
            <div class="kpi-value">{total_alerts}</div>
            <div class="kpi-sub">Alert events in filter</div>
        </div>
    """, unsafe_allow_html=True)

with k6:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Top Risk Machine</div>
            <div class="kpi-value" style="font-size:1.45rem;">{top_risk_machine}</div>
            <div class="kpi-sub">Risk Score: {top_risk_score}</div>
        </div>
    """, unsafe_allow_html=True)

with k7:
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">System Health</div>
            <div class="kpi-value" style="color:{health_color};">{health_score}%</div>
            <div class="kpi-sub">{health_label}</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)



left, right = st.columns([1.7, 1])

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📈 Live Telemetry Trends</div>', unsafe_allow_html=True)

    chart_metric = selected_metric
    unit = get_metric_unit(chart_metric)
    thresholds = get_thresholds(chart_metric)

    chart_df = filtered_timeseries.copy()
    if not chart_df.empty:
        chart_df = chart_df[chart_df["metric"] == chart_metric].copy()

    chart_machine_view = st.selectbox(
        "Chart view",
        ["All Machines", "Single Machine"],
        key="chart_view_mode"
    )

    if chart_machine_view == "Single Machine":
        single_machine_options = sorted(chart_df["machine_id"].dropna().unique().tolist()) if not chart_df.empty else []

        if single_machine_options:
            selected_chart_machine = st.selectbox(
                "Select machine for chart",
                single_machine_options,
                key="single_chart_machine"
            )
            chart_df = chart_df[chart_df["machine_id"] == selected_chart_machine]
        else:
            st.info("No machine data available for single-machine chart view.")
            chart_df = pd.DataFrame()

    if not chart_df.empty:
        chart_df["time"] = pd.to_datetime(chart_df["time"])
        chart_df["time_bucket"] = chart_df["time"].dt.floor("1min")

        chart_df = (
            chart_df.groupby(["time_bucket", "machine_id"], as_index=False)["value"]
            .mean()
            .sort_values("time_bucket")
        )

        fig_line = px.line(
            chart_df,
            x="time_bucket",
            y="value",
            color="machine_id",
            title=f"Live {chart_metric.replace('_', ' ').title()} Trend ({unit})"
        )

        fig_line.update_traces(
            mode="lines",
            line=dict(width=3)
        )

        if thresholds["warning"] is not None:
            fig_line.add_hline(
                y=thresholds["warning"],
                line_dash="dash",
                line_color="#f59e0b",
                annotation_text=f"Warning Threshold ({thresholds['warning']} {unit})",
                annotation_position="top left"
            )

        if thresholds["critical"] is not None:
            fig_line.add_hline(
                y=thresholds["critical"],
                line_dash="dash",
                line_color="#ff4d4f",
                annotation_text=f"Critical Threshold ({thresholds['critical']} {unit})",
                annotation_position="top left"
            )

        fig_line.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font=dict(color="white"),
            legend_title_text="Machine ID",
            margin=dict(l=20, r=20, t=55, b=20),
            height=430,
            xaxis_title="Time",
            yaxis_title=f"Value ({unit})",
            hovermode="x unified"
        )

        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("No time-series data available for this metric and filter.")

    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🚨 Alert Center</div>', unsafe_allow_html=True)

    if filtered_alerts.empty:
        st.info("No recent alerts.")
    else:
        alerts_view = filtered_alerts.copy()
        alerts_view["time"] = alerts_view["time"].dt.strftime("%Y-%m-%d %H:%M:%S")

        for _, row in alerts_view.head(12).iterrows():
            level, bg, fg, border = alert_priority(row.get("alert", ""))
            st.markdown(
                f"""
                <div class="alert-row" style="background:{bg}; color:{fg}; border-color:{border};">
                    <b>{level}</b> — {row.get('alert', 'N/A')}<br>
                    <span style="opacity:0.9;">{row.get('machine_id', 'N/A')} | {row.get('time', '')}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)


col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📊 Machine Comparison</div>', unsafe_allow_html=True)

    compare_metric = selected_compare_metric
    compare_unit = get_metric_unit(compare_metric)

    if compare_metric in filtered_latest.columns:
        comp_df = filtered_latest[["machine_id", compare_metric]].copy()
        fig_bar = px.bar(
            comp_df,
            x="machine_id",
            y=compare_metric,
            text_auto=".2f",
            color="machine_id",
            title=f"Current {compare_metric.replace('_', ' ').title()} by Machine ({compare_unit})"
        )
        fig_bar.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font=dict(color="white"),
            showlegend=False,
            margin=dict(l=20, r=20, t=55, b=20),
            height=360,
            yaxis_title=f"{compare_metric.replace('_', ' ').title()} ({compare_unit})",
            xaxis_title="Machine ID",
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Comparison metric not available.")
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🧭 Status Distribution</div>', unsafe_allow_html=True)

    status_counts = filtered_latest["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]

    if not status_counts.empty:
        fig_pie = px.pie(
            status_counts,
            names="status",
            values="count",
            title="Current Machine Health Distribution",
            hole=0.45,
            color="status",
            color_discrete_map={
                "NORMAL": "#22c55e",
                "WARNING": "#f59e0b",
                "CRITICAL": "#ff4d4f",
            }
        )
        fig_pie.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font=dict(color="white"),
            margin=dict(l=20, r=20, t=55, b=20),
            height=360,
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No status distribution data.")
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)



left2, right2 = st.columns([1.45, 1])

with left2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🗂️ Latest Machine Status</div>', unsafe_allow_html=True)

    display_df = filtered_latest.copy()
    display_df["time"] = display_df["time"].dt.strftime("%Y-%m-%d %H:%M:%S")

    if "temperature" in display_df.columns:
        display_df["temperature"] = display_df["temperature"].map(lambda x: f"{float(x):.2f} °C")
    if "vibration" in display_df.columns:
        display_df["vibration"] = display_df["vibration"].map(lambda x: f"{float(x):.2f} Hz")
    if "power_usage" in display_df.columns:
        display_df["power_usage"] = display_df["power_usage"].map(lambda x: f"{float(x):.2f} kW")
    if "risk_score" in display_df.columns:
        display_df["risk_score"] = display_df["risk_score"].map(lambda x: f"{float(x):.1f}")

    preferred_cols = [
        "time", "machine_id", "machine_type", "zone", "machine_state",
        "temperature", "vibration", "power_usage", "status", "risk_score", "alert_text"
    ]
    existing_cols = [col for col in preferred_cols if col in display_df.columns]
    st.dataframe(display_df[existing_cols], use_container_width=True, height=330)
    st.markdown('</div>', unsafe_allow_html=True)

with right2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🧠 Decision Insights</div>', unsafe_allow_html=True)

    st.write(f"**Highest temperature machine:** {highest_temp_machine}")
    st.write(f"**Highest temperature value:** {highest_temp_value} °C")
    st.write(f"**Top risk machine:** {top_risk_machine}")
    st.write(f"**Top risk score:** {top_risk_score}")
    st.write(f"**Most recent alert machine:** {active_alert_machine}")
    st.write(f"**Critical machines:** {critical_count}")
    st.write(f"**Warning machines:** {warning_count}")
    st.write(f"**Recent alerts count:** {total_alerts}")

    if critical_count > 0:
        st.markdown(
            '<div class="insight-box" style="background:#3b0d0d; color:#fecaca; border:1px solid #7f1d1d;">Immediate maintenance action is recommended.</div>',
            unsafe_allow_html=True
        )
    elif warning_count > 0:
        st.markdown(
            '<div class="insight-box" style="background:#3a2a0d; color:#fde68a; border:1px solid #92400e;">Preventive inspection is recommended.</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div class="insight-box" style="background:#0f2e1d; color:#bbf7d0; border:1px solid #166534;">All visible machines are operating safely.</div>',
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if highest_temp_value >= 100:
        st.markdown("**Narrative:** Temperature trend indicates immediate overheating risk.")
    elif highest_temp_value >= 90:
        st.markdown("**Narrative:** One machine is nearing thermal warning threshold.")
    else:
        st.markdown("**Narrative:** Thermal conditions are currently within acceptable range.")

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)


st.markdown('<div class="section-title">🏷️ Machine Health Cards</div>', unsafe_allow_html=True)

card_columns = st.columns(min(len(filtered_latest), 4) if len(filtered_latest) > 0 else 1)

for idx, (_, row) in enumerate(filtered_latest.iterrows()):
    with card_columns[idx % len(card_columns)]:
        status = row.get("status", "NORMAL")
        color = get_status_color(status)
        bg = get_status_bg(status)
        emoji = get_status_emoji(status)
        alert_text = row.get("alert_text", "none")
        score = float(row.get("risk_score", 0))
        risk_label, risk_bg = risk_band(score)

        st.markdown(
            f"""
            <div class="machine-card" style="background:{bg}; border:1px solid {color};">
                <div class="machine-title">{emoji} {row.get('machine_id', 'Unknown')} — {status}</div>
                <div class="machine-line"><b>Type:</b> {row.get('machine_type', 'N/A')}</div>
                <div class="machine-line"><b>Zone:</b> {row.get('zone', 'N/A')}</div>
                <div class="machine-line"><b>State:</b> {row.get('machine_state', 'N/A')}</div>
                <div class="machine-line"><b>Temperature:</b> {float(row.get('temperature', 0)):.2f} °C</div>
                <div class="machine-line"><b>Vibration:</b> {float(row.get('vibration', 0)):.2f} Hz</div>
                <div class="machine-line"><b>Power Usage:</b> {float(row.get('power_usage', 0)):.2f} kW</div>
                <div class="machine-line"><b>Risk Score:</b> {score}</div>
                <div class="machine-line"><b>Alert:</b> {alert_text}</div>
                <div class="pill" style="background:{risk_bg};">{risk_label}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("<hr>", unsafe_allow_html=True)
st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

st.markdown(
    f"""
    <script>
        setTimeout(function(){{
            window.location.reload();
        }}, {refresh * 1000});
    </script>
    """,
    unsafe_allow_html=True
)
