
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path



# 1. PAGE CONFIGURATION


st.set_page_config(
    page_title="UAC Healthcare Intelligence",
    page_icon="U",
    layout="wide",
    initial_sidebar_state="expanded"
)



# 2. COLOR PALETTE


GREEN = "#16845B"
DARK_GREEN = "#105B42"
MINT = "#39A878"
LIGHT_GREEN = "#E8F5EE"
ORANGE = "#D99B35"
RED = "#D65B5B"
GREY = "#82948A"
TEXT = "#18352A"
BORDER = "#E2EBE5"



# 3. SIMPLE WHITE AND GREEN THEME


st.markdown("""
<style>

.stApp {
    background-color: #F7FAF8;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E2EBE5;
}

h1, h2, h3 {
    color: #105B42 !important;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2EBE5;
    border-left: 4px solid #16845B;
    padding: 18px;
    border-radius: 10px;
}

div[data-testid="stMetricLabel"] {
    color: #718078;
}

div[data-testid="stMetricValue"] {
    color: #105B42;
    font-weight: 700;
}

.stButton button,
.stDownloadButton button {
    background-color: #16845B;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #105B42;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E2EBE5;
    border-radius: 8px;
}

hr {
    border-color: #E2EBE5;
}

</style>
""", unsafe_allow_html=True)



# 4. DATA LOADING


@st.cache_data
def load_historical_data():

    file_path = Path("data/uac_kpi_analysis.csv")

    if not file_path.exists():
        raise FileNotFoundError(
            f"Historical CSV not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    data.columns = data.columns.str.strip()

    if "Date" not in data.columns:
        raise ValueError(
            f"Date column missing. Available columns: "
            f"{data.columns.tolist()}"
        )

    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    data = data.dropna(subset=["Date"])

    data = data.sort_values("Date").reset_index(drop=True)

    return data


@st.cache_data
def load_forecast_data():

    file_path = Path("data/final_uac_forecast.csv")

    if not file_path.exists():
        raise FileNotFoundError(
            f"Forecast CSV not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    data.columns = data.columns.str.strip()

    # Handle date saved as CSV index
    if "Date" not in data.columns:

        first_column = data.columns[0]

        data = data.rename(
            columns={first_column: "Date"}
        )

    data["Date"] = pd.to_datetime(
        data["Date"],
        errors="coerce"
    )

    data["Forecasted System Load"] = pd.to_numeric(
        data["Forecasted System Load"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["Date", "Forecasted System Load"]
    )

    return data.sort_values("Date").reset_index(drop=True)


# Load datasets

try:

    df = load_historical_data()

    forecast = load_forecast_data()

except Exception as error:

    st.error(f"Data loading error: {error}")
    st.stop()



# 5. DATA VALIDATION


required_columns = [
    "Total System Load",
    "Net Daily Intake",
    "Discharge Offset Ratio",
    "Children in CBP custody",
    "Children in HHS Care"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:

    st.error(
        f"Missing required columns: {missing_columns}"
    )

    st.stop()


if "Forecasted System Load" not in forecast.columns:

    st.error("Forecast column is missing.")
    st.stop()


if df.empty:

    st.error("Historical dataset is empty.")
    st.stop()


# Ensure analytical columns are numeric

for column in required_columns:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )



# 6. CHART STYLE FUNCTION


def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_white",
        height=height,

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            color=TEXT,
            size=12
        ),

        margin=dict(
            l=25,
            r=25,
            t=60,
            b=25
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),

        hovermode="x unified"
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER
    )

    fig.update_yaxes(
        gridcolor="#EDF2EE",
        zerolinecolor=BORDER
    )

    return fig


def section_heading(title, subtitle=None):

    st.subheader(title)

    if subtitle:
        st.caption(subtitle)



# 7. SIDEBAR


with st.sidebar:

    st.title("UAC INTELLIGENCE")

    st.caption("Healthcare Analytics Platform")

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Select Dashboard",

        [
            "Executive Overview",
            "System Analysis",
            "Intake & Backlog",
            "Forecasting",
            "Data Explorer"
        ],

        label_visibility="collapsed"
    )

    st.divider()

    st.subheader("Date Filters")

    start_date = st.date_input(
        "Start Date",
        value=df["Date"].min().date()
    )

    end_date = st.date_input(
        "End Date",
        value=df["Date"].max().date()
    )

    st.divider()

    st.caption("UAC Healthcare Intelligence")
    st.caption("Data Science Internship Project")



# 8. FILTER DATA


if start_date > end_date:

    st.error("Start date cannot be after end date.")
    st.stop()


filtered_df = df[
    (df["Date"] >= pd.Timestamp(start_date)) &
    (df["Date"] < pd.Timestamp(end_date) + pd.Timedelta(days=1))
].copy()


if filtered_df.empty:

    st.warning("No records found for the selected date range.")
    st.stop()



# 9. EXECUTIVE OVERVIEW


if page == "Executive Overview":

    st.title("UAC Healthcare Intelligence")

    st.header("Executive Dashboard")

    st.caption(
        "System Monitoring | Population Analysis | Forecasting"
    )

    st.divider()

    latest = filtered_df.iloc[-1]

    previous = (
        filtered_df.iloc[-2]
        if len(filtered_df) > 1
        else None
    )

    def calculate_delta(column):

        if previous is None:
            return None

        current = latest[column]
        old = previous[column]

        if pd.isna(current) or pd.isna(old):
            return None

        return current - old


    # KPI ROW 1

    st.subheader("Key Performance Indicators")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total System Load",
        f"{latest['Total System Load']:,.0f}",
        delta=calculate_delta("Total System Load")
    )

    c2.metric(
        "CBP Custody",
        f"{latest['Children in CBP custody']:,.0f}",
        delta=calculate_delta("Children in CBP custody")
    )

    c3.metric(
        "HHS Care Population",
        f"{latest['Children in HHS Care']:,.0f}",
        delta=calculate_delta("Children in HHS Care")
    )


    # KPI ROW 2

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Net Daily Intake",
        f"{latest['Net Daily Intake']:,.0f}",
        delta=calculate_delta("Net Daily Intake")
    )

    ratio = latest["Discharge Offset Ratio"]

    c5.metric(
        "Discharge Offset Ratio",
        f"{ratio:.2f}%" if pd.notna(ratio) else "N/A"
    )

    c6.metric(
        "Historical Records",
        f"{len(filtered_df):,}"
    )


    st.divider()


    # SYSTEM LOAD CHART

    section_heading(
        "System Load Trend",
        "Historical system population over time."
    )

    fig1 = go.Figure()

    fig1.add_trace(
        go.Scatter(
            x=filtered_df["Date"],
            y=filtered_df["Total System Load"],
            name="Total System Load",
            mode="lines",
            line=dict(
                color=GREEN,
                width=2.5
            )
        )
    )

    st.plotly_chart(
        style_chart(fig1, 420),
        use_container_width=True,
        key="executive_system_load"
    )


    # POPULATION COMPARISON AND INTAKE

    left, right = st.columns(2)

    with left:

        section_heading("CBP vs HHS Population")

        fig2 = go.Figure()

        fig2.add_trace(
            go.Scatter(
                x=filtered_df["Date"],
                y=filtered_df["Children in CBP custody"],
                name="CBP Custody",
                line=dict(color=GREEN, width=2)
            )
        )

        fig2.add_trace(
            go.Scatter(
                x=filtered_df["Date"],
                y=filtered_df["Children in HHS Care"],
                name="HHS Care",
                line=dict(color=MINT, width=2)
            )
        )

        st.plotly_chart(
            style_chart(fig2, 350),
            use_container_width=True,
            key="executive_population"
        )


    with right:

        section_heading("Net Daily Intake")

        fig3 = px.bar(
            filtered_df,
            x="Date",
            y="Net Daily Intake",
            color="Net Daily Intake",
            color_continuous_scale=[
                RED,
                "#F2E8C9",
                GREEN
            ]
        )

        st.plotly_chart(
            style_chart(fig3, 350),
            use_container_width=True,
            key="executive_intake"
        )



# 10. SYSTEM ANALYSIS


elif page == "System Analysis":

    st.title("System Analysis")

    st.caption(
        "Monitor population movement across CBP custody and HHS care."
    )

    st.divider()

    metric = st.selectbox(
        "Choose metric",

        [
            "Total System Load",
            "Children in CBP custody",
            "Children in HHS Care"
        ]
    )

    fig1 = px.line(
        filtered_df,
        x="Date",
        y=metric,
        title=f"{metric} Over Time"
    )

    fig1.update_traces(
        line=dict(
            color=GREEN,
            width=2.5
        )
    )

    st.plotly_chart(
        style_chart(fig1, 430),
        use_container_width=True,
        key="system_main"
    )


    st.divider()

    section_heading("CBP vs HHS Population Comparison")

    fig2 = go.Figure()

    fig2.add_trace(
        go.Scatter(
            x=filtered_df["Date"],
            y=filtered_df["Children in CBP custody"],
            name="CBP Custody",
            line=dict(color=GREEN, width=2)
        )
    )

    fig2.add_trace(
        go.Scatter(
            x=filtered_df["Date"],
            y=filtered_df["Children in HHS Care"],
            name="HHS Care",
            line=dict(color=MINT, width=2)
        )
    )

    st.plotly_chart(
        style_chart(fig2, 400),
        use_container_width=True,
        key="system_comparison"
    )



# 11. INTAKE AND BACKLOG


elif page == "Intake & Backlog":

    st.title("Intake & Backlog Analysis")

    st.caption(
        "Understand transfers into HHS care and discharges."
    )

    st.divider()

    section_heading("Daily Net Intake")

    fig1 = px.bar(
        filtered_df,
        x="Date",
        y="Net Daily Intake",
        color="Net Daily Intake",
        color_continuous_scale=[
            RED,
            "#F2E8C9",
            GREEN
        ]
    )

    st.plotly_chart(
        style_chart(fig1, 400),
        use_container_width=True,
        key="backlog_daily"
    )


    # ROLLING AVERAGES

    section_heading("Intake Pressure Trend")

    intake = filtered_df[
        ["Date", "Net Daily Intake"]
    ].copy()

    intake = intake.sort_values("Date")

    intake["7-Day Average"] = (
        intake["Net Daily Intake"]
        .rolling(7, min_periods=1)
        .mean()
    )

    intake["14-Day Average"] = (
        intake["Net Daily Intake"]
        .rolling(14, min_periods=1)
        .mean()
    )

    fig2 = go.Figure()

    fig2.add_trace(
        go.Scatter(
            x=intake["Date"],
            y=intake["Net Daily Intake"],
            name="Daily Net Intake",
            line=dict(color=GREY, width=1)
        )
    )

    fig2.add_trace(
        go.Scatter(
            x=intake["Date"],
            y=intake["7-Day Average"],
            name="7-Day Average",
            line=dict(color=GREEN, width=2.5)
        )
    )

    fig2.add_trace(
        go.Scatter(
            x=intake["Date"],
            y=intake["14-Day Average"],
            name="14-Day Average",
            line=dict(color=MINT, width=2.5)
        )
    )

    st.plotly_chart(
        style_chart(fig2, 400),
        use_container_width=True,
        key="backlog_rolling"
    )


    st.info(
        "Positive net intake means transfers into HHS care "
        "exceeded discharges during the reporting period. "
        "It is an intake-pressure indicator, not a verified "
        "backlog count."
    )



# 12. FORECASTING


elif page == "Forecasting":

    st.title("System Load Forecasting")

    st.caption(
        "Historical system load and three-month baseline forecast."
    )

    st.divider()

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Total System Load"],
            name="Historical System Load",
            line=dict(
                color=GREEN,
                width=2
            )
        )
    )

    fig.add_trace(
        go.Scatter(
            x=forecast["Date"],
            y=forecast["Forecasted System Load"],
            name="Baseline Forecast",
            mode="lines+markers",
            line=dict(
                color=ORANGE,
                width=3,
                dash="dash"
            ),
            marker=dict(size=9)
        )
    )

    fig.update_layout(
        title="Historical vs Forecasted System Load",
        xaxis_title="Date",
        yaxis_title="System Load"
    )

    st.plotly_chart(
        style_chart(fig, 450),
        use_container_width=True,
        key="forecast_chart"
    )


    st.subheader("Forecast Values")

    forecast_display = forecast.copy()

    forecast_display["Forecasted System Load"] = (
        forecast_display["Forecasted System Load"].round(2)
    )

    st.dataframe(
        forecast_display,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "This forecast repeats the latest available monthly "
        "average. It is a baseline benchmark, not a seasonal model."
    )



# 13. DATA EXPLORER


elif page == "Data Explorer":

    st.title("Data Explorer")

    st.caption(
        "Explore and download the historical analytical dataset."
    )

    st.divider()

    st.subheader("Historical Records")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


    # DOWNLOAD DATA

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered CSV",
        data=csv_data,
        file_name="uac_filtered_data.csv",
        mime="text/csv"
    )


    st.divider()

    st.subheader("Statistical Summary")

    st.dataframe(
        filtered_df.describe(include="all").T,
        use_container_width=True
    )



# 14. NORMAL STREAMLIT FOOTER


st.divider()

st.caption(
    "UAC Healthcare Intelligence | "
    "Data Science Internship Project | "
    "Analytics, Monitoring & Forecasting"
)
