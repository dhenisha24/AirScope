# 🌍 AirScope – Chennai Air Quality Analytics

**An interactive data analytics dashboard for exploring historical air quality trends in Chennai, India.**

[🚀 Live Demo](https://airscope-mchzrdxwb5vr2xzphgnqiv.streamlit.app/) | [💻 GitHub Repository](https://github.com/dhenisha24/AirScope)

## 📌 Overview

AirScope is a Python-based data analytics project that explores historical Air Quality Index (AQI) data for Chennai. It transforms raw environmental data into interactive visualizations and meaningful insights.

The dashboard helps users understand historical pollution patterns, identify dominant pollutants, explore monthly variations, and compare air quality across different years.

## ✨ Features

- **AQI Overview:** Average, highest and lowest AQI metrics.
- **Historical AQI Trends:** Interactive time-series visualization.
- **AQI Category Distribution:** Analysis of air quality categories.
- **Main Pollutant Analysis:** Identifies the most frequently reported main pollutants.
- **Monthly AQI Analysis:** Compares average AQI across calendar months.
- **Year-over-Year Comparison:** Compares annual averages and monthly patterns between two selected years.
- **Automated Insights:** Generates observations from the selected data.
- **Interactive Filters:** Filter records by year and date range.
- **CSV Export:** Download filtered dataset records.

## 🛠️ Technologies Used

- Python
- Streamlit
- Plotly
- CSV and Python Standard Library

## 📊 Dataset

The project uses historical Chennai AQI records containing:

- Date
- AQI value
- AQI category
- Main pollutant

The dashboard analyzes historical records and does not provide live AQI measurements or individual pollutant concentration values.

## 📁 Project Structure

```text
AirScope/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   └── chennai_aqi.csv
│
├── assets/
└── screenshots/
```

## ⚙️ Run Locally

1. Clone the repository:

```bash
git clone https://github.com/dhenisha24/AirScope.git
```

2. Navigate to the project folder:

```bash
cd AirScope
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
python -m streamlit run app.py
```

## 🎯 Project Objective

The objective of AirScope is to demonstrate how Python-based data analysis and interactive visualization can help explore environmental data and communicate meaningful patterns.

## 👩‍💻 Author

**Dhenisha Mohanraju**

- GitHub: [@dhenisha24](https://github.com/dhenisha24)
- Project: [AirScope](https://github.com/dhenisha24/AirScope)
- Live Demo: [AirScope Dashboard](https://airscope-mchzrdxwb5vr2xzphgnqiv.streamlit.app/)
