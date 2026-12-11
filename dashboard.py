
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =====================================================
# 1. KONFIGURASI DASHBOARD
# =====================================================

st.set_page_config(
    page_title="Dashboard Cuaca Sumatra",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tema warna
NAVY = "#142D4E"
BLUE = "#2878B5"
LIGHT_BLUE = "#EAF3FA"

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    section[data-testid="stSidebar"] {
        background-color: #142D4E;
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #142D4E;
        margin-bottom: 0px;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0px 2px 8px rgba(0,0,0,0.04);
    }

    h2, h3 {
        color: #142D4E;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# 2. MEMBACA DATASET
# =====================================================

st.sidebar.title("🌦️ WEATHER ANALYTICS")
st.sidebar.caption("Sumatra Weather Monitoring")

file_path = Path(__file__).parent / "Dataset_Cuaca_Sumatra_2024_2026.csv"

uploaded_file = st.sidebar.file_uploader(
    "Upload Dataset CSV",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    elif file_path.exists():
        df = pd.read_csv(file_path)
    else:
        st.error(
            "Dataset tidak ditemukan. Letakkan file CSV "
            "di folder yang sama dengan dashboard.py."
        )
        st.stop()

except Exception as e:
    st.error(f"Gagal membaca dataset: {e}")
    st.stop()


# =====================================================
# 3. STANDARISASI NAMA KOLOM
# =====================================================

df.columns = (
    df.columns.astype(str)
    .str.strip()
    .str.lower()
)

# Menyesuaikan beberapa kemungkinan nama kolom
aliases = {
    "date": ["date", "datetime", "time"],
    "province": ["province", "provinsi"],
    "location": ["location", "lokasi", "city", "kabupaten"],
    "temperature_c": [
        "temperature_c", "temperature_2m",
        "temperature", "temp"
    ],
    "humidity_percent": [
        "humidity_percent", "relative_humidity_2m",
        "humidity", "relative_humidity"
    ],
    "rainfall_mm": [
        "rainfall_mm", "rainfall",
        "precipitation", "rain"
    ],
    "wind_speed_kmh": [
        "wind_speed_kmh", "wind_speed_10m",
        "wind_speed"
    ],
    "cloud_cover_percent": [
        "cloud_cover_percent", "cloud_cover",
        "cloud_cover_"
    ],
    "latitude": ["latitude", "lat"],
    "longitude": ["longitude", "lon", "lng"]
}

for standard_name, possible_names in aliases.items():
    if standard_name not in df.columns:
        for name in possible_names:
            if name in df.columns:
                df.rename(
                    columns={name: standard_name},
                    inplace=True
                )
                break


# =====================================================
# 4. VALIDASI KOLOM
# =====================================================

required_columns = [
    "date",
    "temperature_c",
    "humidity_percent",
    "rainfall_mm",
    "wind_speed_kmh",
    "cloud_cover_percent"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(
        f"Kolom berikut tidak ditemukan: {missing_columns}"
    )
    st.write("Kolom yang tersedia:", df.columns.tolist())
    st.stop()


# =====================================================
# 5. PREPROCESSING DATA
# =====================================================

df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

weather_columns = [
    "temperature_c",
    "humidity_percent",
    "rainfall_mm",
    "wind_speed_kmh",
    "cloud_cover_percent"
]

for col in weather_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

df = df.dropna(subset=["date"])

# Menghapus data dengan tanggal tidak valid
df = df.sort_values("date").reset_index(drop=True)

# Mengisi informasi lokasi jika tersedia
if "province" not in df.columns:
    df["province"] = "Tidak diketahui"

if "location" not in df.columns:
    df["location"] = "Tidak diketahui"


# =====================================================
# 6. FILTER SIDEBAR
# =====================================================

st.sidebar.divider()
st.sidebar.subheader("🔎 Filter Data")

provinces = sorted(
    df["province"].dropna().astype(str).unique()
)

selected_provinces = st.sidebar.multiselect(
    "Pilih Provinsi",
    provinces,
    default=provinces
)

filtered = df[
    df["province"].astype(str).isin(selected_provinces)
].copy()

locations = sorted(
    filtered["location"].dropna().astype(str).unique()
)

selected_locations = st.sidebar.multiselect(
    "Pilih Lokasi",
    locations,
    default=locations
)

filtered = filtered[
    filtered["location"].astype(str).isin(selected_locations)
].copy()

if filtered.empty:
    st.warning("Tidak ada data berdasarkan filter yang dipilih.")
    st.stop()

min_date = filtered["date"].min().date()
max_date = filtered["date"].max().date()

date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range

    filtered = filtered[
        (filtered["date"].dt.date >= start_date) &
        (filtered["date"].dt.date <= end_date)
    ].copy()

if filtered.empty:
    st.warning("Tidak ada data pada rentang tanggal tersebut.")
    st.stop()


# =====================================================
# 7. HEADER DASHBOARD
# =====================================================

st.markdown(
    '<div class="main-title">🌦️ Dashboard Cuaca Pulau Sumatra</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Visualisasi dan Analisis Data Cuaca Berbasis Open-Meteo'
    '</div>',
    unsafe_allow_html=True
)

st.caption(
    f"Periode data: {filtered['date'].min().date()} "
    f"sampai {filtered['date'].max().date()}"
)


# =====================================================
# 8. KPI / STATISTIK UTAMA
# =====================================================

st.subheader("📊 Ringkasan Statistik")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Data",
    f"{len(filtered):,}"
)

col2.metric(
    "Rata-rata Suhu",
    f"{filtered['temperature_c'].mean():.1f} °C"
)

col3.metric(
    "Rata-rata Kelembapan",
    f"{filtered['humidity_percent'].mean():.1f}%"
)

col4.metric(
    "Total Curah Hujan",
    f"{filtered['rainfall_mm'].sum():,.1f} mm"
)

col5.metric(
    "Kecepatan Angin",
    f"{filtered['wind_speed_kmh'].mean():.1f} km/jam"
)

st.divider()


# =====================================================
# 9. TAB DASHBOARD
# =====================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 Overview",
    "📈 Weather Trends",
    "🗺️ Regional Analysis",
    "📋 Weather Dataset"
])


# =====================================================
# TAB 1: OVERVIEW
# =====================================================

with tab1:

    st.subheader("Gambaran Umum Cuaca")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            filtered,
            x="temperature_c",
            nbins=30,
            title="Distribusi Temperatur",
            labels={
                "temperature_c": "Temperatur (°C)",
                "count": "Jumlah Data"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.histogram(
            filtered,
            x="rainfall_mm",
            nbins=30,
            title="Distribusi Curah Hujan",
            labels={
                "rainfall_mm": "Curah Hujan (mm)",
                "count": "Jumlah Data"
            }
        )

        fig.update_layout(
            template="plotly_white",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Korelasi Antarvariabel Cuaca")

    corr = filtered[weather_columns].corr()

    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="Blues",
        aspect="auto",
        title="Correlation Heatmap"
    )

    fig.update_layout(
        template="plotly_white",
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# TAB 2: WEATHER TRENDS
# =====================================================

with tab2:

    st.subheader("Analisis Tren Variabel Cuaca")

    variable_labels = {
        "temperature_c": "Temperatur (°C)",
        "humidity_percent": "Kelembapan (%)",
        "rainfall_mm": "Curah Hujan (mm)",
        "wind_speed_kmh": "Kecepatan Angin (km/jam)",
        "cloud_cover_percent": "Tutupan Awan (%)"
    }

    variable = st.selectbox(
        "Pilih Variabel Cuaca",
        options=list(variable_labels.keys()),
        format_func=lambda x: variable_labels[x]
    )

    aggregation = st.selectbox(
        "Periode Analisis",
        ["Harian", "Bulanan"]
    )

    # Membuat data tren
    trend_data = filtered[
        ["date", variable]
    ].dropna().copy()

    trend_data = trend_data.set_index("date")

    if aggregation == "Harian":
        trend = trend_data.resample("D").mean()
    else:
        trend = trend_data.resample("MS").mean()

    trend = trend.reset_index().dropna()

    fig = px.line(
        trend,
        x="date",
        y=variable,
        markers=True,
        title=f"Tren {variable_labels[variable]}",
        labels={
            "date": "Tanggal",
            variable: variable_labels[variable]
        }
    )

    fig.update_traces(
        line=dict(width=2.5)
    )

    fig.update_layout(
        template="plotly_white",
        height=500,
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Statistik Variabel Terpilih")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Rata-rata",
        f"{trend_data[variable].mean():.2f}"
    )

    c2.metric(
        "Maksimum",
        f"{trend_data[variable].max():.2f}"
    )

    c3.metric(
        "Minimum",
        f"{trend_data[variable].min():.2f}"
    )

    c4.metric(
        "Standar Deviasi",
        f"{trend_data[variable].std():.2f}"
    )


# =====================================================
# TAB 3: REGIONAL ANALYSIS
# =====================================================

with tab3:

    st.subheader("Analisis Cuaca Berdasarkan Provinsi")

    regional = (
        filtered.groupby("province")[weather_columns]
        .mean()
        .reset_index()
    )

    selected_variable = st.selectbox(
        "Pilih Variabel untuk Perbandingan",
        options=weather_columns,
        format_func=lambda x: variable_labels[x],
        key="regional_variable"
    )

    fig = px.bar(
        regional.sort_values(selected_variable),
        x="province",
        y=selected_variable,
        color=selected_variable,
        title=f"Perbandingan {variable_labels[selected_variable]} Antarprovinsi",
        labels={
            "province": "Provinsi",
            selected_variable: variable_labels[selected_variable]
        },
        color_continuous_scale="Blues"
    )

    fig.update_layout(
        template="plotly_white",
        height=450
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Peta Persebaran Lokasi")

    if {"latitude", "longitude"}.issubset(filtered.columns):

        map_data = filtered[
            ["latitude", "longitude", "province"]
        ].copy()

        map_data["latitude"] = pd.to_numeric(
            map_data["latitude"], errors="coerce"
        )

        map_data["longitude"] = pd.to_numeric(
            map_data["longitude"], errors="coerce"
        )

        map_data = map_data.dropna(
            subset=["latitude", "longitude"]
        )

        if not map_data.empty:

            map_data = map_data.drop_duplicates(
                subset=["latitude", "longitude"]
            )

            st.map(
                map_data,
                latitude="latitude",
                longitude="longitude",
                size=20
            )

        else:
            st.info("Koordinat lokasi tidak tersedia.")

    else:
        st.info("Kolom latitude dan longitude tidak tersedia.")

    st.subheader("Ringkasan Cuaca Per Provinsi")

    st.dataframe(
        regional,
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# TAB 4: WEATHER DATASET
# =====================================================

with tab4:

    st.subheader("Data Cuaca")

    st.write(
        f"Jumlah data setelah filter: {len(filtered):,} baris"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        height=450
    )

    # Download CSV
    csv = filtered.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="⬇️ Download Dataset CSV",
        data=csv,
        file_name="Dataset_Cuaca_Sumatra_Filtered.csv",
        mime="text/csv"
    )


# =====================================================
# 10. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#64748B;">
        <b>SUMATRA WEATHER ANALYTICS</b><br>
        Weather Data Visualization Dashboard<br>
        Data Source: Open-Meteo
    </div>
    """,
    unsafe_allow_html=True
)
