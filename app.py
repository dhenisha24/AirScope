
import csv
import io
from datetime import datetime
from collections import Counter, defaultdict
import calendar

import streamlit as st
import plotly.graph_objects as go


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AirScope | Chennai AQI Analytics",
    page_icon="🌍",
    layout="wide"
)


# ==========================================
# 2. CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F3F7F4;
    color: #203D32;
}

[data-testid="stSidebar"] {
    background-color: #173D32;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border-radius: 8px;
}

[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #173D32 !important;
}

[data-testid="stSidebar"] [data-testid="stDateInput"] input {
    background-color: #FFFFFF !important;
    color: #173D32 !important;
    border: 1px solid #B8D3C2 !important;
    border-radius: 8px;
}

[data-testid="stDateInput"] button {
    color: #173D32 !important;
}

[data-testid="stSidebar"] hr {
    border-color: #477563;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

h1, h2, h3 {
    color: #173D32 !important;
}

.hero {
    background: linear-gradient(120deg, #173D32, #28634D);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 28px;
}

.hero-title {
    color: white;
    font-size: 32px;
    font-weight: 750;
}

.hero-subtitle {
    color: #D0E5D9;
    font-size: 13px;
    letter-spacing: 1px;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #E1EAE3;
    min-height: 125px;
}

.metric-label {
    color: #71877A;
    font-size: 13px;
    font-weight: 600;
    text-transform: uppercase;
}

.metric-value {
    color: #173D32;
    font-size: 32px;
    font-weight: 750;
    margin-top: 12px;
}

.metric-note {
    color: #82958A;
    font-size: 12px;
    margin-top: 4px;
}

.section-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #E1EAE3;
    margin-bottom: 22px;
}

.insight-card {
    background: #F3F8F4;
    border-left: 4px solid #398B70;
    padding: 17px;
    border-radius: 10px;
    min-height: 115px;
    margin-bottom: 12px;
}

.insight-title {
    color: #71877A;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
}

.insight-value {
    color: #173D32;
    font-size: 23px;
    font-weight: 750;
    margin-top: 9px;
}

.insight-description {
    color: #71877A;
    font-size: 12px;
    margin-top: 5px;
}

.footer {
    text-align: center;
    color: #82958A;
    font-size: 12px;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD DATASET
# ==========================================

data = []

with open(
    "data/chennai_aqi.csv",
    "r",
    encoding="utf-8-sig"
) as file:

    lines = (
        line for line in file
        if not line.lstrip().startswith("#")
    )

    reader = csv.DictReader(lines)

    for row in reader:

        if row.get("date") and row.get("aqi"):

            data.append({
                "date": datetime.strptime(
                    row["date"].strip(),
                    "%Y-%m-%d"
                ),
                "aqi": int(row["aqi"]),
                "category": row["category"].strip(),
                "main_pollutant": row["main_pollutant"].strip()
            })


if not data:
    st.error("No valid AQI records found.")
    st.stop()


# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("# 🌍 AirScope")
st.sidebar.markdown("### ENVIRONMENTAL ANALYTICS")
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

available_years = sorted(
    set(row["date"].year for row in data)
)

year_options = ["All Years"] + available_years

selected_year = st.sidebar.selectbox(
    "Select analysis year",
    year_options
)

if selected_year == "All Years":
    year_filtered_data = data
else:
    year_filtered_data = [
        row for row in data
        if row["date"].year == selected_year
    ]

period_start = min(
    row["date"].date() for row in year_filtered_data
)

period_end = max(
    row["date"].date() for row in year_filtered_data
)

st.sidebar.markdown("### 📅 Date Range")

selected_dates = st.sidebar.date_input(
    "Select start and end dates",
    value=(period_start, period_end),
    min_value=period_start,
    max_value=period_end
)

if len(selected_dates) == 2:
    start_date = selected_dates[0]
    end_date = selected_dates[1]
else:
    start_date = selected_dates[0]
    end_date = period_end

st.sidebar.caption(
    "Choose a date range to update the dashboard."
)

st.sidebar.divider()

st.sidebar.markdown("### About AirScope")

st.sidebar.write(
    "Explore historical air quality patterns "
    "and recorded pollutants in Chennai."
)


# ==========================================
# 5. FILTER DATA
# ==========================================

filtered_data = [
    row for row in year_filtered_data
    if start_date <= row["date"].date() <= end_date
]

if not filtered_data:
    st.warning(
        "No AQI records are available for the selected date range. "
        "Please choose another date range."
    )
    st.stop()

aqi_values = [
    row["aqi"] for row in filtered_data
]

dates = [
    row["date"] for row in filtered_data
]

average_aqi = sum(aqi_values) / len(aqi_values)
highest_aqi = max(aqi_values)
lowest_aqi = min(aqi_values)


# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <div class="hero-title">Air Quality Overview</div>
    <div class="hero-subtitle">
        ENVIRONMENTAL INTELLIGENCE · CHENNAI, INDIA
    </div>
    <p style="color:white; margin-top:18px;">
        Understand historical air quality patterns
        through interactive data visualization.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Showing data from {start_date.strftime('%d %b %Y')} "
    f"to {end_date.strftime('%d %b %Y')}"
)


# ==========================================
# 7. AQI OVERVIEW
# ==========================================

st.markdown("## 📊 AQI Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Average AQI</div>
        <div class="metric-value">{average_aqi:.2f}</div>
        <div class="metric-note">Mean AQI for selected period</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Highest AQI</div>
        <div class="metric-value" style="color:#B45A45;">
            {highest_aqi}
        </div>
        <div class="metric-note">Maximum recorded AQI</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Lowest AQI</div>
        <div class="metric-value" style="color:#27836A;">
            {lowest_aqi}
        </div>
        <div class="metric-note">Minimum recorded AQI</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 8. HISTORICAL AQI TREND
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 📈 Historical AQI Trend")

st.caption(
    f"Daily AQI readings from {start_date} to {end_date}"
)

trend_fig = go.Figure()

trend_fig.add_trace(
    go.Scatter(
        x=dates,
        y=aqi_values,
        mode="lines",
        name="AQI",
        line=dict(color="#25856A", width=2),
        fill="tozeroy",
        fillcolor="rgba(37,133,106,0.10)"
    )
)

trend_fig.update_layout(
    height=380,
    template="plotly_white",
    paper_bgcolor="white",
    plot_bgcolor="white",
    margin=dict(l=20, r=20, t=25, b=20),
    xaxis_title="Date",
    yaxis_title="Air Quality Index",
    hovermode="x unified"
)

st.plotly_chart(trend_fig, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 9. AQI CATEGORY ANALYSIS
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 📊 AQI Category Analysis")

category_counts = Counter(
    row["category"] for row in filtered_data
)

category_names = list(category_counts.keys())

category_colors = {
    "Good": "#75B798",
    "Satisfactory": "#3E9877",
    "Moderate": "#E4BB62",
    "Poor": "#D98A55",
    "Very Poor": "#C96C61",
    "Severe": "#875C69"
}

category_fig = go.Figure(
    data=[
        go.Bar(
            x=category_names,
            y=[category_counts[name] for name in category_names],
            text=[category_counts[name] for name in category_names],
            textposition="outside",
            marker_color=[
                category_colors.get(name, "#629B83")
                for name in category_names
            ]
        )
    ]
)

category_fig.update_layout(
    height=350,
    template="plotly_white",
    paper_bgcolor="white",
    plot_bgcolor="white",
    xaxis_title="AQI Category",
    yaxis_title="Number of Days"
)

st.plotly_chart(category_fig, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 10. POLLUTANT ANALYSIS
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 🏭 Main Pollutant Analysis")

st.caption(
    "Distribution of pollutants recorded as the main pollutant."
)

pollutant_counts = Counter(
    row["main_pollutant"]
    for row in filtered_data
    if row["main_pollutant"]
)

if pollutant_counts:

    top_pollutant = pollutant_counts.most_common(1)[0]

    pollutant_col1, pollutant_col2 = st.columns(2)

    with pollutant_col1:
        st.metric(
            "Most Frequently Recorded Main Pollutant",
            top_pollutant[0]
        )

    with pollutant_col2:
        st.metric(
            "Number of Records",
            top_pollutant[1]
        )

    pollutant_fig = go.Figure(
        data=[
            go.Bar(
                x=list(pollutant_counts.keys()),
                y=list(pollutant_counts.values()),
                text=list(pollutant_counts.values()),
                textposition="outside",
                marker_color="#398B70"
            )
        ]
    )

    pollutant_fig.update_layout(
        height=350,
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis_title="Main Pollutant",
        yaxis_title="Number of Records"
    )

    st.plotly_chart(
        pollutant_fig,
        use_container_width=True
    )

else:
    st.info("No pollutant information is available for this period.")

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 11. MONTHLY AQI ANALYSIS
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 📅 Monthly AQI Analysis")

st.caption(
    "Average AQI for each calendar month in the selected period."
)

monthly_aqi = defaultdict(list)

for row in filtered_data:
    month_number = row["date"].month
    monthly_aqi[month_number].append(row["aqi"])

month_numbers = sorted(monthly_aqi.keys())

month_names = [
    calendar.month_abbr[month]
    for month in month_numbers
]

monthly_averages = [
    sum(monthly_aqi[month]) / len(monthly_aqi[month])
    for month in month_numbers
]

if monthly_averages:

    best_month_index = monthly_averages.index(
        min(monthly_averages)
    )

    worst_month_index = monthly_averages.index(
        max(monthly_averages)
    )

    month_col1, month_col2 = st.columns(2)

    with month_col1:
        st.metric(
            "Lowest Average AQI Month",
            month_names[best_month_index],
            f"{monthly_averages[best_month_index]:.2f} AQI"
        )

    with month_col2:
        st.metric(
            "Highest Average AQI Month",
            month_names[worst_month_index],
            f"{monthly_averages[worst_month_index]:.2f} AQI"
        )

    monthly_fig = go.Figure()

    monthly_fig.add_trace(
        go.Bar(
            x=month_names,
            y=monthly_averages,
            text=[f"{value:.1f}" for value in monthly_averages],
            textposition="outside",
            marker_color="#398B70",
            name="Average AQI"
        )
    )

    monthly_fig.update_layout(
        height=380,
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis_title="Month",
        yaxis_title="Average AQI",
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(
        monthly_fig,
        use_container_width=True
    )

    if selected_year == "All Years":
        st.caption(
            "For All Years, each bar represents the average "
            "for that calendar month across all available years."
        )

else:
    st.info("No monthly AQI data is available.")

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 12. INSIGHTS AND FINDINGS
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 💡 Insights & Findings")

st.caption(
    "Automatically generated observations based on the selected data."
)

top_category = category_counts.most_common(1)[0]

top_category_percentage = (
    top_category[1] / len(filtered_data)
) * 100

best_month_index = monthly_averages.index(
    min(monthly_averages)
)

worst_month_index = monthly_averages.index(
    max(monthly_averages)
)

if average_aqi <= 50:
    aqi_interpretation = "Good"
    interpretation_description = (
        "The average AQI falls within the Good category."
    )
elif average_aqi <= 100:
    aqi_interpretation = "Satisfactory"
    interpretation_description = (
        "The average AQI falls within the Satisfactory category."
    )
elif average_aqi <= 200:
    aqi_interpretation = "Moderate"
    interpretation_description = (
        "The average AQI falls within the Moderate category."
    )
elif average_aqi <= 300:
    aqi_interpretation = "Poor"
    interpretation_description = (
        "The average AQI falls within the Poor category."
    )
elif average_aqi <= 400:
    aqi_interpretation = "Very Poor"
    interpretation_description = (
        "The average AQI falls within the Very Poor category."
    )
else:
    aqi_interpretation = "Severe"
    interpretation_description = (
        "The average AQI falls within the Severe category."
    )

insight_col1, insight_col2, insight_col3 = st.columns(3)

with insight_col1:
    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">Most Common AQI Category</div>
        <div class="insight-value">{top_category[0]}</div>
        <div class="insight-description">
            {top_category[1]:,} records · {top_category_percentage:.1f}%
        </div>
    </div>
    """, unsafe_allow_html=True)

with insight_col2:
    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">Lowest Average AQI Month</div>
        <div class="insight-value">{month_names[best_month_index]}</div>
        <div class="insight-description">
            Average AQI: {monthly_averages[best_month_index]:.2f}
        </div>
    </div>
    """, unsafe_allow_html=True)

with insight_col3:
    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">Highest Average AQI Month</div>
        <div class="insight-value">{month_names[worst_month_index]}</div>
        <div class="insight-description">
            Average AQI: {monthly_averages[worst_month_index]:.2f}
        </div>
    </div>
    """, unsafe_allow_html=True)

insight_col4, insight_col5, insight_col6 = st.columns(3)

with insight_col4:
    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">Average AQI Category</div>
        <div class="insight-value">{aqi_interpretation}</div>
        <div class="insight-description">
            {interpretation_description}
        </div>
    </div>
    """, unsafe_allow_html=True)

with insight_col5:
    if pollutant_counts:
        st.markdown(f"""
        <div class="insight-card">
            <div class="insight-title">Dominant Main Pollutant</div>
            <div class="insight-value">{top_pollutant[0]}</div>
            <div class="insight-description">
                Recorded {top_pollutant[1]:,} times
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="insight-card">
            <div class="insight-title">Dominant Main Pollutant</div>
            <div class="insight-value">N/A</div>
            <div class="insight-description">
                No pollutant records available
            </div>
        </div>
        """, unsafe_allow_html=True)

with insight_col6:
    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">Records Analyzed</div>
        <div class="insight-value">{len(filtered_data):,}</div>
        <div class="insight-description">
            Historical AQI observations
        </div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("### 📝 Analysis Summary")

summary = (
    f"During the selected period, Chennai recorded an average AQI "
    f"of {average_aqi:.2f}, which falls in the "
    f"{aqi_interpretation} category. "
    f"The most frequently observed AQI category was "
    f"{top_category[0]}, accounting for "
    f"{top_category_percentage:.1f}% of the records. "
    f"{month_names[worst_month_index]} had the highest average "
    f"AQI ({monthly_averages[worst_month_index]:.2f}), while "
    f"{month_names[best_month_index]} had the lowest "
    f"({monthly_averages[best_month_index]:.2f})."
)

st.info(summary)

st.caption(
    "Note: Monthly comparisons combine the same calendar month "
    "across years when All Years is selected. These are descriptive "
    "observations from the available historical dataset."
)

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 13. YEAR-OVER-YEAR AQI COMPARISON
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 🔄 Year-over-Year AQI Comparison")

st.caption(
    "Compare annual and monthly average AQI values "
    "to understand how Chennai's air quality changed over time."
)

if len(available_years) < 2:

    st.info(
        "At least two different years are required "
        "to perform a year-over-year comparison."
    )

else:

    comparison_col1, comparison_col2 = st.columns(2)

    with comparison_col1:
        comparison_year_1 = st.selectbox(
            "Select first year",
            available_years,
            index=len(available_years) - 2,
            key="comparison_year_1"
        )

    with comparison_col2:
        comparison_year_2 = st.selectbox(
            "Select second year",
            available_years,
            index=len(available_years) - 1,
            key="comparison_year_2"
        )

    if comparison_year_1 == comparison_year_2:

        st.warning(
            "Please select two different years "
            "to compare their air quality."
        )

    else:

        year_1_data = [
            row for row in data
            if row["date"].year == comparison_year_1
        ]

        year_2_data = [
            row for row in data
            if row["date"].year == comparison_year_2
        ]

        if not year_1_data or not year_2_data:

            st.warning(
                "Insufficient data is available for the selected years."
            )

        else:

            year_1_average = (
                sum(row["aqi"] for row in year_1_data)
                / len(year_1_data)
            )

            year_2_average = (
                sum(row["aqi"] for row in year_2_data)
                / len(year_2_data)
            )

            difference = year_2_average - year_1_average

            if year_1_average != 0:
                percentage_change = (
                    difference / year_1_average
                ) * 100
            else:
                percentage_change = 0

            if year_1_average < year_2_average:
                better_year = comparison_year_1
                better_average = year_1_average
            elif year_2_average < year_1_average:
                better_year = comparison_year_2
                better_average = year_2_average
            else:
                better_year = None
                better_average = year_1_average

            st.divider()

            st.markdown("### 📊 Annual Average Comparison")

            result_col1, result_col2, result_col3 = st.columns(3)

            with result_col1:
                st.metric(
                    f"{comparison_year_1} Average AQI",
                    f"{year_1_average:.2f}"
                )

            with result_col2:
                st.metric(
                    f"{comparison_year_2} Average AQI",
                    f"{year_2_average:.2f}",
                    delta=f"{difference:+.2f}",
                    delta_color="inverse"
                )

            with result_col3:
                st.metric(
                    "Percentage Change",
                    f"{percentage_change:+.2f}%",
                    delta_color="inverse"
                )

            if better_year is not None:
                st.success(
                    f"🌿 {better_year} had better average air quality, "
                    f"with an average AQI of {better_average:.2f}."
                )
            else:
                st.info(
                    "Both selected years have the same average AQI."
                )

            # Monthly averages for both years

            monthly_year_1 = defaultdict(list)
            monthly_year_2 = defaultdict(list)

            for row in year_1_data:
                monthly_year_1[row["date"].month].append(row["aqi"])

            for row in year_2_data:
                monthly_year_2[row["date"].month].append(row["aqi"])

            months = list(range(1, 13))

            month_labels = [
                calendar.month_abbr[month]
                for month in months
            ]

            year_1_monthly_averages = [
                (
                    sum(monthly_year_1[month])
                    / len(monthly_year_1[month])
                    if monthly_year_1[month]
                    else None
                )
                for month in months
            ]

            year_2_monthly_averages = [
                (
                    sum(monthly_year_2[month])
                    / len(monthly_year_2[month])
                    if monthly_year_2[month]
                    else None
                )
                for month in months
            ]

            st.divider()

            st.markdown("### 📈 Monthly AQI Comparison")

            st.caption(
                "Compare the average AQI recorded in each calendar "
                "month across the two selected years."
            )

            comparison_fig = go.Figure()

            comparison_fig.add_trace(
                go.Scatter(
                    x=month_labels,
                    y=year_1_monthly_averages,
                    mode="lines+markers",
                    name=str(comparison_year_1),
                    line=dict(color="#398B70", width=3),
                    marker=dict(size=8),
                    connectgaps=False
                )
            )

            comparison_fig.add_trace(
                go.Scatter(
                    x=month_labels,
                    y=year_2_monthly_averages,
                    mode="lines+markers",
                    name=str(comparison_year_2),
                    line=dict(color="#D98A55", width=3),
                    marker=dict(size=8),
                    connectgaps=False
                )
            )

            comparison_fig.update_layout(
                height=430,
                template="plotly_white",
                paper_bgcolor="white",
                plot_bgcolor="white",
                xaxis_title="Month",
                yaxis_title="Average AQI",
                hovermode="x unified",
                legend_title="Year",
                margin=dict(l=20, r=20, t=30, b=20)
            )

            st.plotly_chart(
                comparison_fig,
                use_container_width=True
            )

            # Best and worst months

            def get_month_extremes(monthly_data):

                averages = {
                    month: sum(values) / len(values)
                    for month, values in monthly_data.items()
                    if values
                }

                if not averages:
                    return None, None

                best = min(averages, key=averages.get)
                worst = max(averages, key=averages.get)

                return (
                    (calendar.month_name[best], averages[best]),
                    (calendar.month_name[worst], averages[worst])
                )

            year_1_best, year_1_worst = get_month_extremes(
                monthly_year_1
            )

            year_2_best, year_2_worst = get_month_extremes(
                monthly_year_2
            )

            st.divider()

            st.markdown("### 🗓️ Best and Worst Months")

            extreme_col1, extreme_col2 = st.columns(2)

            with extreme_col1:

                st.markdown(f"**{comparison_year_1}**")

                if year_1_best and year_1_worst:

                    st.metric(
                        "Best Month",
                        year_1_best[0],
                        f"Average AQI: {year_1_best[1]:.2f}"
                    )

                    st.metric(
                        "Worst Month",
                        year_1_worst[0],
                        f"Average AQI: {year_1_worst[1]:.2f}"
                    )

            with extreme_col2:

                st.markdown(f"**{comparison_year_2}**")

                if year_2_best and year_2_worst:

                    st.metric(
                        "Best Month",
                        year_2_best[0],
                        f"Average AQI: {year_2_best[1]:.2f}"
                    )

                    st.metric(
                        "Worst Month",
                        year_2_worst[0],
                        f"Average AQI: {year_2_worst[1]:.2f}"
                    )

            # Automatic comparison insights

            st.divider()

            st.markdown("### 💡 Comparison Insights")

            if difference < 0:

                change_description = (
                    f"The average AQI decreased by "
                    f"{abs(percentage_change):.2f}% from "
                    f"{comparison_year_1} to {comparison_year_2}. "
                    "This indicates an improvement in the average "
                    "AQI reading."
                )

            elif difference > 0:

                change_description = (
                    f"The average AQI increased by "
                    f"{percentage_change:.2f}% from "
                    f"{comparison_year_1} to {comparison_year_2}. "
                    "This indicates a deterioration in the average "
                    "AQI reading."
                )

            else:

                change_description = (
                    "The average AQI remained unchanged between "
                    "the two selected years."
                )

            st.info(
                f"Between {comparison_year_1} and {comparison_year_2}, "
                f"the average AQI changed from {year_1_average:.2f} "
                f"to {year_2_average:.2f}. "
                f"{change_description}"
            )

            st.caption(
                "Note: This comparison uses all available records "
                "for each selected calendar year, independently of "
                "the main dashboard's date-range filter. A lower AQI "
                "indicates better air quality. Monthly averages are "
                "based only on months with available records."
            )

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 14. DOWNLOAD FILTERED DATA
# ==========================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)

st.markdown("## 📥 Download AQI Dataset")

st.write(
    f"Download the {len(filtered_data):,} records "
    "currently displayed in your dashboard."
)

csv_buffer = io.StringIO()

csv_writer = csv.DictWriter(
    csv_buffer,
    fieldnames=["date", "aqi", "category", "main_pollutant"]
)

csv_writer.writeheader()

for row in filtered_data:
    csv_writer.writerow({
        "date": row["date"].strftime("%Y-%m-%d"),
        "aqi": row["aqi"],
        "category": row["category"],
        "main_pollutant": row["main_pollutant"]
    })

filename = (
    f"airscope_aqi_{start_date.strftime('%Y%m%d')}_"
    f"{end_date.strftime('%Y%m%d')}.csv"
)

st.download_button(
    label="⬇️ Download Filtered Data (CSV)",
    data=csv_buffer.getvalue(),
    file_name=filename,
    mime="text/csv",
    use_container_width=True
)

st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 15. DATASET INFORMATION
# ==========================================

st.markdown("## 📁 Dataset Information")

info1, info2, info3 = st.columns(3)

with info1:
    st.metric("Records Displayed", len(filtered_data))

with info2:
    st.metric("Years Available", len(available_years))

with info3:
    st.metric("Unique AQI Categories", len(category_counts))


# ==========================================
# 16. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    AirScope · Chennai Air Quality Analytics
    <br>
    Historical dataset analysis · Python · Streamlit · Plotly
</div>
""", unsafe_allow_html=True)
