
import requests
import pandas as pd
from datetime import date, timedelta
from tqdm import tqdm
import time
import os

# ==================================================
# 1. PENGATURAN DATA
# ==================================================

START_DATE = date(2024, 1, 1)

# Data historis ERA5 memiliki jeda ketersediaan
END_DATE = min(
    date.today() - timedelta(days=5),
    date(2026, 12, 31)
)

API_URL = "https://archive-api.open-meteo.com/v1/archive"

OUTPUT_FILE = "Dataset_Cuaca_Sumatra_2024_2026.csv"

# ==================================================
# 2. DATA LOKASI SELURUH SUMATRA
# ==================================================

locations = [
    # Aceh
    ("Banda Aceh", "Aceh", 5.55, 95.32),
    ("Lhokseumawe", "Aceh", 5.18, 97.15),

    # Sumatera Utara
    ("Medan", "Sumatera Utara", 3.59, 98.67),
    ("Padangsidimpuan", "Sumatera Utara", 1.37, 99.27),

    # Sumatera Barat
    ("Padang", "Sumatera Barat", -0.95, 100.35),
    ("Bukittinggi", "Sumatera Barat", -0.31, 100.37),

    # Riau
    ("Pekanbaru", "Riau", 0.51, 101.45),
    ("Dumai", "Riau", 1.67, 101.45),

    # Jambi
    ("Jambi", "Jambi", -1.61, 103.61),
    ("Sungai Penuh", "Jambi", -2.06, 101.39),

    # Sumatera Selatan
    ("Palembang", "Sumatera Selatan", -2.99, 104.76),
    ("Lubuklinggau", "Sumatera Selatan", -3.30, 102.86),

    # Bengkulu
    ("Bengkulu", "Bengkulu", -3.80, 102.27),
    ("Curup", "Bengkulu", -3.47, 102.52),

    # Lampung
    ("Bandar Lampung", "Lampung", -5.43, 105.26),
    ("Kotabumi", "Lampung", -4.83, 104.88),

    # Kepulauan Bangka Belitung
    ("Pangkal Pinang", "Kepulauan Bangka Belitung", -2.13, 106.11),
    ("Tanjung Pandan", "Kepulauan Bangka Belitung", -2.74, 107.65),

    # Kepulauan Riau
    ("Tanjung Pinang", "Kepulauan Riau", 0.92, 104.45),
    ("Batam", "Kepulauan Riau", 1.05, 104.03)
]

# ==================================================
# 3. VARIABEL CUACA
# ==================================================

weather_variables = [
    "temperature_2m",
    "relative_humidity_2m",
    "rain",
    "wind_speed_10m",
    "cloud_cover"
]

# ==================================================
# 4. PENGAMBILAN DATA OPEN-METEO
# ==================================================

all_data = []

print("=" * 55)
print("PENGAMBILAN DATA CUACA PULAU SUMATRA")
print("=" * 55)

print("Periode:", START_DATE, "sampai", END_DATE)
print("Jumlah lokasi:", len(locations))

for city, province, latitude, longitude in tqdm(
    locations,
    desc="Mengambil data lokasi"
):

    current_start = START_DATE

    while current_start <= END_DATE:

        current_end = min(
            date(current_start.year, 12, 31),
            END_DATE
        )

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": current_start.isoformat(),
            "end_date": current_end.isoformat(),
            "hourly": ",".join(weather_variables),
            "timezone": "Asia/Jakarta",
            "wind_speed_unit": "kmh",
            "precipitation_unit": "mm",
            "models": "era5"
        }

        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=180
            )

            response.raise_for_status()

            result = response.json()

            if "hourly" not in result:
                raise ValueError(
                    f"Data hourly tidak ditemukan: {result}"
                )

            df = pd.DataFrame(result["hourly"])

            # Menambahkan informasi lokasi
            df["location"] = city
            df["province"] = province
            df["latitude"] = latitude
            df["longitude"] = longitude

            all_data.append(df)

        except Exception as error:
            print(f"\nError pada {city}: {error}")
            raise

        current_start = current_end + timedelta(days=1)

        time.sleep(0.2)

# ==================================================
# 5. MENGGABUNGKAN SELURUH DATA
# ==================================================

print("\nMenggabungkan seluruh data...")

data = pd.concat(
    all_data,
    ignore_index=True
)

# ==================================================
# 6. MENGUBAH NAMA KOLOM
# ==================================================

data.rename(columns={
    "time": "date",
    "temperature_2m": "temperature_c",
    "relative_humidity_2m": "humidity_percent",
    "rain": "rainfall_mm",
    "wind_speed_10m": "wind_speed_kmh",
    "cloud_cover": "cloud_cover_percent"
}, inplace=True)

# ==================================================
# 7. MEMILIH KOLOM DATASET
# ==================================================

data = data[[
    "date",
    "location",
    "province",
    "latitude",
    "longitude",
    "temperature_c",
    "humidity_percent",
    "rainfall_mm",
    "wind_speed_kmh",
    "cloud_cover_percent"
]]

# ==================================================
# 8. MEMBERSIHKAN DATA
# ==================================================

data.drop_duplicates(
    subset=["date", "location"],
    inplace=True
)

data.sort_values(
    by=["province", "location", "date"],
    inplace=True
)

data.reset_index(drop=True, inplace=True)

# ==================================================
# 9. MENYIMPAN DATASET CSV
# ==================================================

data.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ==================================================
# 10. MENAMPILKAN HASIL
# ==================================================

print("\n" + "=" * 55)
print("PENGAMBILAN DATA SELESAI")
print("=" * 55)

print("Total baris data :", len(data))
print("Total kolom      :", len(data.columns))
print("Total lokasi     :", data["location"].nunique())
print("Total provinsi   :", data["province"].nunique())

print("\nPeriode data:")
print(data["date"].min(), "sampai", data["date"].max())

print("\nJumlah data setiap provinsi:")
print(data.groupby("province").size())

print("\nPreview dataset:")
print(data.head(10).to_string(index=False))

print("\nInformasi missing values:")
print(data.isnull().sum())

print("\nUkuran file:",
      round(os.path.getsize(OUTPUT_FILE) / (1024 * 1024), 2),
      "MB")

print("\nDataset berhasil disimpan!")
print("Nama file:", OUTPUT_FILE)
print("Lokasi file:", os.path.abspath(OUTPUT_FILE))
