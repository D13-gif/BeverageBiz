import pypandoc, os, textwrap

md = r"""# BeverageBiz Analytics
## Dokumen Spesifikasi Penelitian, Persiapan Dataset, Pemodelan Sistem Dinamis, dan Implementasi Aplikasi

**Versi:** 1.0  
**Status:** Dokumen rancangan dan instruksi implementasi  
**Kasus penelitian:** Sistem operasional kedai kopi  
**Dataset utama:** Coffee Shop Sales – Maven Roasters  
**Periode data:** 1 Januari–30 Juni 2023  
**Platform eksperimen:** Google Colab  
**Platform aplikasi:** Web application  
**Tujuan dokumen:** Menjadi pedoman kerja terstruktur bagi mahasiswa dan AI coding agent (Kilo/Copilot) agar implementasi konsisten dengan rancangan penelitian.

---

# 1. Instruksi Utama untuk Pengembang dan AI Coding Agent

Bangun proyek berdasarkan dokumen ini secara bertahap. Jangan langsung membuat seluruh aplikasi dalam satu langkah tanpa memeriksa data, persamaan, dan hasil pengujian.

## 1.1 Aturan wajib

1. Baca seluruh dokumen ini sebelum mengubah atau membuat kode.
2. Pertahankan ruang lingkup penelitian: **kedai kopi**, bukan seluruh jenis minuman.
3. Gunakan dataset utama dari sumber Kaggle yang dicantumkan pada Bagian 2.
4. Jangan mengarang hasil analisis, jumlah baris, nilai statistik, hasil evaluasi, atau hasil simulasi.
5. Jangan menyatakan parameter biaya, resep, persediaan, kapasitas, atau biaya tetap sebagai data historis Maven Roasters. Variabel tersebut tidak tersedia secara langsung dalam dataset utama.
6. Pisahkan dengan jelas:
   - data observasi dari dataset;
   - parameter yang berasal dari referensi eksternal;
   - asumsi eksperimen/skenario;
   - hasil perhitungan atau simulasi.
7. Semua parameter asumsi harus memiliki sumber, alasan, satuan, dan status yang jelas. Jika belum memiliki sumber, beri label **asumsi sementara** dan jangan menyajikannya sebagai fakta.
8. Jangan mengubah persamaan model tanpa memperbarui dokumentasi matematis, pengujian, dan penjelasan penelitian.
9. Jangan menampilkan profit simulasi sebagai profit aktual perusahaan.
10. Jangan menghapus atau mengganti data mentah. Simpan salinan data asli dan hasil pembersihan secara terpisah.
11. Jangan membuat tombol, menu, filter, atau grafik yang tidak berfungsi.
12. Jangan menampilkan data contoh seolah-olah merupakan hasil dataset asli.
13. Setiap tahap harus memiliki keluaran yang dapat diperiksa sebelum melanjutkan ke tahap berikutnya.
14. Gunakan bahasa Indonesia untuk dokumentasi penelitian dan antarmuka, kecuali istilah teknis yang lebih tepat dipertahankan dalam bahasa Inggris.
15. Jangan mengklaim hasil Turnitin atau AI detector tertentu. Penulisan artikel harus orisinal, berbasis hasil yang benar-benar diperoleh, dan mencantumkan sitasi yang benar.

## 1.2 Urutan pengerjaan yang tidak boleh dilompati

1. Audit dataset mentah.
2. Pembersihan dan transformasi data.
3. Pembuatan dataset agregasi harian.
4. Pemeriksaan statistik dan visualisasi eksploratif.
5. Penetapan parameter model.
6. Implementasi mesin simulasi.
7. Pengujian dan evaluasi model.
8. Dokumentasi hasil eksperimen.
9. Pengembangan backend API.
10. Pengembangan frontend.
11. Integrasi frontend dan backend.
12. Pengujian aplikasi.
13. Deployment.
14. Pengumpulan bukti dan bahan artikel ilmiah.

**Jangan mulai menulis hasil penelitian atau kesimpulan artikel sebelum tahap pengujian model selesai dan hasil aktual tersedia.**

---

# 2. Identitas Penelitian dan Dataset

## 2.1 Judul penelitian yang digunakan

**Pemodelan dan Simulasi Sistem Dinamis Pengaruh Fluktuasi Permintaan dan Biaya Bahan Baku terhadap Profitabilitas Kedai Kopi Menggunakan Data Transaksi Maven Roasters**

Judul dapat disesuaikan setelah ruang lingkup akhir dan hasil implementasi dipastikan. Jangan mengubah objek menjadi UMKM Indonesia apabila data yang dianalisis tetap merupakan dataset Maven Roasters.

## 2.2 Sumber dataset

- Nama: Coffee Shop Sales – Maven Roasters
- Platform: Kaggle
- URL: https://www.kaggle.com/datasets/ahmedabbas757/coffee-sales
- Periode transaksi yang dilaporkan pada deskripsi dataset: 1 Januari–30 Juni 2023.
- Dataset memuat transaksi dari tiga lokasi toko di New York.
- Dataset memiliki sekitar 149 ribu baris transaksi pada versi yang dirujuk dalam rancangan ini. Verifikasi kembali jumlah aktual setelah file diunduh karena versi dataset dapat berubah.

## 2.3 Kolom dataset yang diharapkan

| Kolom | Penggunaan |
|---|---|
| `transaction_id` | Identitas transaksi |
| `transaction_date` | Tanggal transaksi |
| `transaction_time` | Waktu transaksi |
| `transaction_qty` | Jumlah unit produk |
| `store_id` | Identitas cabang |
| `store_location` | Lokasi cabang |
| `product_id` | Identitas produk |
| `unit_price` | Harga per unit |
| `product_category` | Kategori produk |
| `product_type` | Jenis produk |
| `product_detail` | Detail produk |

Lakukan pemeriksaan nama kolom aktual sebelum menggunakan kolom dalam kode. Jika nama kolom berbeda, dokumentasikan pemetaan nama kolom; jangan menghapus kolom yang belum dipahami.

## 2.4 Batasan dataset

Dataset transaksi tidak menyediakan secara langsung:
- biaya bahan baku;
- resep atau komposisi bahan per produk;
- stok bahan baku historis;
- jumlah produk yang gagal dipenuhi karena stok habis;
- kapasitas produksi harian;
- biaya tetap operasional;
- waktu tunggu pemasok.

Oleh karena itu:
- data transaksi digunakan untuk analisis permintaan terealisasi, kuantitas penjualan, harga, pendapatan, dan pola waktu;
- biaya, resep, stok, kapasitas, dan biaya tetap harus dimasukkan sebagai parameter eksternal atau asumsi simulasi;
- setiap hasil profit merupakan hasil model berdasarkan kombinasi data transaksi dan parameter tersebut.

---

# 3. Tujuan, Pertanyaan, dan Ruang Lingkup Penelitian

## 3.1 Tujuan

1. Mengolah data transaksi kedai kopi menjadi data penjualan harian.
2. Mengidentifikasi pola permintaan dan pendapatan kopi berdasarkan waktu.
3. Membangun model sistem dinamis yang menghubungkan permintaan, produksi, persediaan bahan baku, penjualan, biaya, pendapatan, dan profit.
4. Menguji dampak perubahan permintaan dan biaya bahan baku terhadap profitabilitas.
5. Mengembangkan aplikasi web untuk mengatur parameter, menjalankan simulasi, membandingkan skenario, dan melihat hasil evaluasi.

## 3.2 Pertanyaan penelitian

1. Bagaimana pola jumlah unit kopi terjual dan pendapatan harian pada periode dataset?
2. Bagaimana keterkaitan permintaan, kapasitas produksi, dan ketersediaan bahan baku terhadap penjualan yang dapat dipenuhi?
3. Bagaimana perubahan permintaan memengaruhi pendapatan, biaya, dan profit hasil simulasi?
4. Bagaimana kenaikan biaya bahan baku memengaruhi profit?
5. Skenario operasional apa yang menghasilkan kinerja simulasi terbaik berdasarkan parameter yang diuji?

## 3.3 Ruang lingkup model awal

Termasuk:
- kategori produk Coffee;
- permintaan/penjualan harian;
- kapasitas produksi;
- persediaan bahan baku;
- pembelian bahan baku;
- pendapatan;
- biaya variabel;
- biaya tetap;
- profit;
- arus kas sederhana;
- eksperimen skenario.

Tidak termasuk pada versi awal:
- perilaku pelanggan individual;
- data pelanggan pribadi;
- persaingan antar-kedai;
- optimasi multi-cabang secara simultan;
- prediksi harga pemasok berdasarkan data historis yang tidak tersedia;
- data stok aktual Maven Roasters;
- model pembatalan pembelian/stockout aktual yang tidak tercatat.

---

# 4. Persiapan Dataset dengan Google Colab

## 4.1 Struktur folder penelitian

Buat struktur berikut di repositori:

```text
BeverageBiz-Research/
├── dataset/
│   ├── raw/
│   │   └── coffee_original.csv
│   ├── processed/
│   │   ├── coffee_transaction_clean.csv
│   │   └── coffee_daily_dataset.csv
│   └── README.md
├── notebooks/
│   ├── 01_data_preparation.ipynb
│   ├── 02_system_dynamics_model.ipynb
│   └── 03_model_evaluation.ipynb
├── research/
│   ├── research_variables.md
│   ├── model_equations.md
│   ├── cld_sfd.md
│   └── parameter_sources.md
├── results/
│   ├── figures/
│   ├── tables/
│   └── simulation_runs/
└── README.md
```

Jangan commit file rahasia, token API, atau data yang lisensinya melarang redistribusi. Periksa ketentuan penggunaan dataset sebelum mempublikasikan file mentah.

## 4.2 Notebook 01 — Instalasi dan impor pustaka

Buat notebook `01_data_preparation.ipynb`.

Jalankan:

```python
!pip install -q pandas numpy matplotlib seaborn openpyxl
```

Kemudian:

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from google.colab import files
from pathlib import Path
```

## 4.3 Unggah dan baca data

```python
uploaded = files.upload()
file_name = next(iter(uploaded))

if file_name.lower().endswith(".csv"):
    df = pd.read_csv(file_name)
elif file_name.lower().endswith((".xlsx", ".xls")):
    df = pd.read_excel(file_name)
else:
    raise ValueError("File harus berupa CSV atau Excel.")

print("Ukuran dataset:", df.shape)
print("Kolom:", df.columns.tolist())
display(df.head())
df.info()
```

Instruksi:
1. Catat nama file yang digunakan.
2. Catat ukuran awal dataset.
3. Catat seluruh kolom dan tipe datanya.
4. Periksa apakah nama kolom sesuai dengan Bagian 2.3.
5. Simpan salinan data mentah di variabel `raw_df`.
6. Jangan melanjutkan jika file tidak dapat dibaca atau kolom wajib tidak ditemukan.

```python
raw_df = df.copy()
df.columns = df.columns.str.strip().str.lower()
```

Validasi kolom wajib:

```python
required_columns = [
    "transaction_id",
    "transaction_date",
    "transaction_time",
    "transaction_qty",
    "store_id",
    "store_location",
    "product_id",
    "unit_price",
    "product_category",
    "product_type",
    "product_detail"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Kolom wajib tidak ditemukan: {missing_columns}"
    )
```

## 4.4 Audit kualitas data

Sebelum membersihkan data, tampilkan:
- jumlah baris dan kolom;
- jumlah nilai kosong setiap kolom;
- jumlah baris duplikat;
- tipe data;
- rentang tanggal;
- nilai minimum dan maksimum kuantitas;
- nilai minimum dan maksimum harga;
- kategori produk yang tersedia;
- jumlah lokasi toko.

```python
print("Missing values:")
display(df.isna().sum())

print("Duplikasi identik:", df.duplicated().sum())

print("Kategori:")
display(df["product_category"].value_counts(dropna=False))

print("Lokasi:")
display(df["store_location"].value_counts(dropna=False))

print("Kuantitas:")
display(df["transaction_qty"].describe())

print("Harga:")
display(df["unit_price"].describe())
```

Buat tabel atau file audit. Jangan menyimpulkan bahwa data bersih sebelum pemeriksaan dilakukan.

## 4.5 Konversi tipe data dan pembersihan

```python
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"], errors="coerce"
)

df["transaction_qty"] = pd.to_numeric(
    df["transaction_qty"], errors="coerce"
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

df["transaction_id"] = pd.to_numeric(
    df["transaction_id"], errors="coerce"
)
```

Bersihkan baris dengan data penting yang tidak valid:

```python
df = df.drop_duplicates()

df = df.dropna(subset=[
    "transaction_date",
    "transaction_qty",
    "unit_price",
    "product_category"
])

df = df[
    (df["transaction_qty"] > 0) &
    (df["unit_price"] > 0)
].copy()
```

Aturan:
1. Duplikasi yang dihapus adalah duplikasi identik, kecuali ada bukti kuat bahwa suatu ID transaksi harus unik dan baris tersebut memang duplikat.
2. Jangan menghapus outlier otomatis tanpa pemeriksaan.
3. Simpan catatan jumlah baris sebelum dan sesudah pembersihan.
4. Jika nilai ekstrem dipertahankan, jelaskan alasannya.
5. Jangan mengisi tanggal atau kuantitas yang hilang menggunakan tebakan.

Tambahkan fitur turunan:

```python
df["revenue"] = (
    df["transaction_qty"] * df["unit_price"]
)

df["day_of_week"] = (
    df["transaction_date"].dt.day_name()
)

df["month"] = df["transaction_date"].dt.month
```

Ekstraksi jam:

```python
df["transaction_time"] = pd.to_datetime(
    df["transaction_time"].astype(str),
    format="%H:%M:%S",
    errors="coerce"
)

df["hour"] = df["transaction_time"].dt.hour
```

Jika format waktu aktual berbeda, periksa contoh nilai dan sesuaikan parser. Jangan diam-diam mengubah waktu yang gagal dibaca.

## 4.6 Filter kategori Coffee

Periksa kategori yang tersedia terlebih dahulu:

```python
print(df["product_category"].value_counts())
```

Filter kategori Coffee:

```python
coffee_df = df[
    df["product_category"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("coffee")
].copy()

if coffee_df.empty:
    raise ValueError(
        "Tidak ada baris kategori Coffee. Periksa nilai kategori aktual."
    )

print("Baris kategori Coffee:", len(coffee_df))
display(coffee_df.head())
```

Gunakan kategori Coffee sebagai dataset utama penelitian. Dataset seluruh kategori boleh dipakai untuk analisis pembanding, tetapi jangan dicampurkan ke model utama tanpa penjelasan.

## 4.7 Agregasi harian

Buat satu baris untuk setiap tanggal:

```python
daily = (
    coffee_df
    .groupby("transaction_date")
    .agg(
        demand_observed=("transaction_qty", "sum"),
        revenue_observed=("revenue", "sum"),
        transaction_count=("transaction_id", "nunique")
    )
    .reset_index()
    .sort_values("transaction_date")
)

daily["average_price"] = (
    daily["revenue_observed"] /
    daily["demand_observed"].replace(0, np.nan)
)
```

Lengkapi kalender harian:

```python
all_dates = pd.date_range(
    daily["transaction_date"].min(),
    daily["transaction_date"].max(),
    freq="D"
)

daily = (
    daily.set_index("transaction_date")
    .reindex(all_dates)
    .rename_axis("date")
    .reset_index()
)

daily["demand_observed"] = (
    daily["demand_observed"].fillna(0)
)

daily["revenue_observed"] = (
    daily["revenue_observed"].fillna(0)
)

daily["transaction_count"] = (
    daily["transaction_count"].fillna(0)
)

daily["average_price"] = daily["average_price"].ffill()

daily["day_of_week"] = daily["date"].dt.day_name()
daily["day_index"] = np.arange(len(daily))
```

Catatan metodologis:
- `demand_observed` adalah jumlah unit yang terjual/permintaan terealisasi.
- Data tidak menunjukkan jumlah calon pembeli yang gagal membeli karena stok habis.
- Tanggal tanpa transaksi diberi penjualan nol hanya jika tanggal tersebut memang berada dalam periode observasi dan tidak ada transaksi pada tanggal tersebut. Pastikan tidak ada masalah data atau toko tutup yang membuat interpretasi nol menjadi keliru.
- Harga rata-rata harian dihitung secara tertimbang: total pendapatan dibagi total unit.

## 4.8 Simpan data hasil olahan

```python
from pathlib import Path

Path("dataset/processed").mkdir(
    parents=True,
    exist_ok=True
)

coffee_df.to_csv(
    "coffee_transaction_clean.csv",
    index=False
)

daily.to_csv(
    "coffee_daily_dataset.csv",
    index=False
)
```

Di Colab, unduh:

```python
files.download("coffee_transaction_clean.csv")
files.download("coffee_daily_dataset.csv")
```

## 4.9 Analisis eksploratif wajib

Buat sekurang-kurangnya:
1. Grafik unit kopi terjual per hari.
2. Grafik pendapatan per hari.
3. Grafik rata-rata harga jual per hari.
4. Grafik penjualan berdasarkan hari dalam minggu.
5. Grafik penjualan berdasarkan jam.
6. Grafik penjualan berdasarkan jenis produk kopi.
7. Tabel statistik deskriptif.

Contoh grafik:

```python
plt.figure(figsize=(14, 5))
plt.plot(
    daily["date"],
    daily["demand_observed"]
)
plt.title("Jumlah Unit Kopi Terjual per Hari")
plt.xlabel("Tanggal")
plt.ylabel("Unit Terjual")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

```python
plt.figure(figsize=(14, 5))
plt.plot(
    daily["date"],
    daily["revenue_observed"]
)
plt.title("Pendapatan Kopi per Hari")
plt.xlabel("Tanggal")
plt.ylabel("Pendapatan (USD)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

Jangan menulis interpretasi grafik sebelum grafik benar-benar dihasilkan dari data yang diproses.

---

# 5. Variabel Penelitian dan Parameter

## 5.1 Variabel observasi

| Nama | Simbol | Satuan | Asal |
|---|---|---|---|
| Permintaan terealisasi | `D_obs` | unit/hari | Jumlah `transaction_qty` |
| Penjualan aktual teramati | `S_obs` | unit/hari | Jumlah `transaction_qty` |
| Harga jual rata-rata | `P_obs` | USD/unit | Pendapatan/unit |
| Pendapatan teramati | `R_obs` | USD/hari | Kuantitas × harga |
| Jumlah transaksi | `T_obs` | transaksi/hari | ID transaksi unik |
| Waktu | `t` | hari | Tanggal transaksi |

Catatan: permintaan dan penjualan teramati berasal dari kuantitas transaksi yang sama. Jangan memperlakukannya sebagai dua pengukuran independen.

## 5.2 Parameter eksternal/asumsi

| Nama | Simbol | Satuan | Status |
|---|---|---|---|
| Kebutuhan bahan per unit kopi | `a` | unit bahan/unit kopi | Referensi resep/asumsi |
| Biaya bahan per unit | `C_u` | USD/unit bahan | Referensi/asumsi |
| Persediaan awal | `I_0` | unit bahan | Asumsi |
| Kapasitas produksi | `K` | unit kopi/hari | Asumsi |
| Biaya tetap | `F` | USD/hari | Referensi/asumsi |
| Lead time pemasok | `L` | hari | Referensi/asumsi |
| Stok pengaman | `SS` | unit bahan | Kebijakan/asumsi |
| Target persediaan | `I_target` | unit bahan | Kebijakan/asumsi |
| Faktor permintaan | `M_t` | rasio | Skenario |
| Faktor biaya bahan | `M_c` | rasio | Skenario |

Buat file `research/parameter_sources.md` yang memuat untuk setiap parameter:
- nama parameter;
- nilai;
- satuan;
- sumber atau alasan penetapan;
- tanggal akses sumber;
- status (referensi, asumsi sementara, atau skenario);
- rentang nilai yang akan diuji;
- siapa yang menetapkan parameter.

Jangan menggunakan nilai contoh pada dokumen ini sebagai nilai empiris. Nilai awal harus diisi setelah sumber atau asumsi disepakati.

## 5.3 Variabel hasil simulasi

| Variabel | Simbol | Satuan |
|---|---|---|
| Permintaan skenario | `D_t` | unit/hari |
| Produksi | `Q_t` | unit/hari |
| Penjualan simulasi | `S_t` | unit/hari |
| Pemakaian bahan | `U_t` | unit bahan/hari |
| Pembelian bahan | `B_t` | unit bahan/hari |
| Persediaan bahan | `I_t` | unit bahan |
| Pendapatan | `R_t` | USD/hari |
| Biaya variabel | `VC_t` | USD/hari |
| Biaya tetap | `F` | USD/hari |
| Total biaya | `TC_t` | USD/hari |
| Profit | `Profit_t` | USD/hari |
| Kas | `Cash_t` | USD |
| Service level | `SL` | persen |

---

# 6. Rancangan Sistem Dinamis

## 6.1 Tujuan model

Model menjelaskan hubungan dinamis antara permintaan kopi, produksi, persediaan bahan baku, pembelian bahan, penjualan yang dapat dipenuhi, pendapatan, biaya, dan profitabilitas.

Gunakan langkah waktu satu hari. Horizon simulasi mengikuti tanggal dataset atau periode eksperimen yang dipilih pengguna.

## 6.2 Causal Loop Diagram (CLD)

### Loop R1 — Penguatan kemampuan pemenuhan permintaan

Permintaan meningkat → penjualan meningkat → pendapatan meningkat → kas meningkat → kemampuan membeli bahan meningkat → ketersediaan bahan meningkat → kemampuan memenuhi permintaan meningkat.

### Loop B1 — Pembatas persediaan

Penjualan/produksi meningkat → pemakaian bahan meningkat → persediaan menurun → produksi yang dapat dilakukan menurun → penjualan yang dapat dipenuhi menurun.

### Loop B2 — Tekanan biaya

Biaya bahan baku meningkat → biaya produksi meningkat → total biaya meningkat → profit menurun.

Dokumentasikan polaritas hubungan setiap panah. Jangan memberi label loop reinforcing/balancing tanpa memeriksa polaritas total hubungan.

## 6.3 Stock and Flow Diagram (SFD)

Stock utama:
1. `RawMaterialInventory`: persediaan bahan baku.
2. `CashBalance`: saldo kas.

Flow:
- masuk persediaan: `MaterialPurchases`;
- keluar persediaan: `MaterialUsage`;
- masuk kas: `SalesCashInflow`;
- keluar kas: `PurchaseCashOutflow` dan `FixedCostCashOutflow`.

Auxiliary:
- permintaan;
- kapasitas;
- harga jual;
- kebutuhan bahan per unit;
- biaya bahan per unit;
- produksi;
- penjualan;
- pendapatan;
- biaya produksi;
- profit;
- reorder point;
- target stok.

## 6.4 Persamaan model

Gunakan notasi waktu diskrit harian.

### A. Permintaan

Untuk eksperimen berbasis pola historis:

```text
D_t = D_obs_t * M_t
```

`D_obs_t` berasal dari jumlah unit kopi terjual per hari pada dataset. `M_t` merupakan faktor skenario.

Contoh skenario:
- baseline: `M_t = 1.00`;
- kenaikan permintaan 10%: `M_t = 1.10`;
- penurunan permintaan 10%: `M_t = 0.90`.

Jelaskan bahwa ini adalah simulasi perubahan terhadap pola historis, bukan data permintaan tambahan yang benar-benar diamati.

### B. Kapasitas produksi dan batas bahan

```text
AvailableProductionByMaterial_t = RawMaterialInventory_t / a
Q_t = max(0, min(D_t, K, AvailableProductionByMaterial_t))
```

`Q_t` adalah jumlah unit yang dapat diproduksi pada hari tersebut.

### C. Penjualan aktual dalam simulasi

```text
S_t = min(D_t, Q_t)
```

Pada model awal, asumsikan produksi yang direncanakan tersedia untuk dijual pada hari yang sama. Tidak ada persediaan barang jadi.

### D. Pemakaian bahan

```text
U_t = a * Q_t
```

### E. Persediaan bahan baku

```text
RawMaterialInventory_(t+1) =
    RawMaterialInventory_t
    + MaterialPurchases_t
    - MaterialUsage_t
```

Syarat:
- persediaan tidak boleh negatif;
- pemakaian bahan tidak boleh melebihi persediaan yang tersedia;
- pembelian dan pemakaian harus menggunakan satuan bahan yang sama.

### F. Reorder point

```text
ROP = AverageDailyMaterialUsage * LeadTime + SafetyStock
```

Kebijakan pemesanan sederhana:

```text
If Inventory_t <= ROP:
    Purchases_t = max(0, TargetInventory - Inventory_t)
Else:
    Purchases_t = 0
```

Versi pertama boleh mengasumsikan pembelian tersedia pada awal langkah hari yang sama. Jika menggunakan asumsi ini, sebutkan secara eksplisit. Versi lanjutan dapat menambahkan lead time aktual menggunakan antrean pesanan.

### G. Pendapatan

```text
Revenue_t = Sales_t * SellingPrice_t
```

Jika menggunakan harga rata-rata harian historis, jelaskan bahwa harga harian tersebut diambil dari pendapatan observasi dibagi kuantitas observasi. Jika harga diubah pada skenario, tampilkan nilai skenario secara eksplisit.

### H. Biaya bahan yang dikonsumsi

```text
VariableMaterialCost_t =
    MaterialUsage_t * MaterialUnitCost_t
```

### I. Total biaya operasional

```text
TotalOperatingCost_t =
    VariableMaterialCost_t + FixedOperatingCost_t
```

### J. Profit operasional simulasi

```text
OperatingProfit_t =
    Revenue_t - TotalOperatingCost_t
```

### K. Arus kas

Pisahkan pencatatan biaya profit dan pembayaran pembelian stok.

```text
Cash_(t+1) =
    Cash_t
    + Revenue_t
    - MaterialPurchases_t * MaterialUnitCost_t
    - FixedOperatingCost_t
```

Penting:
- `OperatingProfit` menggunakan biaya bahan yang dikonsumsi.
- `CashBalance` menggunakan pengeluaran pembelian bahan yang dibayar.
- Jangan mengurangi biaya bahan yang dikonsumsi dan pembelian bahan sekaligus pada persamaan kas karena akan menghitung biaya bahan dua kali.
- Model awal mengasumsikan seluruh pendapatan diterima tunai dan pembelian bahan dibayar saat pembelian. Dokumentasikan asumsi ini.
- Jika biaya lain ditambahkan, tentukan apakah biaya tersebut masuk perhitungan profit dan arus kas.

## 6.5 Konsistensi satuan

Sebelum simulasi, buat pemeriksaan:
- `D_t`, `Q_t`, `S_t`: unit kopi/hari;
- `a`: unit bahan/unit kopi;
- `I_t`, `B_t`, `U_t`: unit bahan;
- `P_t`: USD/unit kopi;
- `C_u`: USD/unit bahan;
- `R_t`, `VC_t`, `F`, `TC_t`, `Profit_t`: USD/hari;
- `Cash_t`: USD.

Jika model menggunakan satuan bahan berupa gram, semua parameter bahan harus dikonversi ke gram. Jangan mencampur kilogram dan gram.

---

# 7. Skenario Eksperimen

Implementasikan skenario berikut sebagai konfigurasi yang dapat diubah.

| ID | Nama | Faktor permintaan | Faktor biaya bahan | Tujuan |
|---|---|---:|---:|---|
| S1 | Baseline | 1.00 | 1.00 | Kondisi acuan |
| S2 | Demand Growth | 1.10 | 1.00 | Dampak permintaan naik 10% |
| S3 | Demand Decline | 0.90 | 1.00 | Dampak permintaan turun 10% |
| S4 | Cost Increase | 1.00 | 1.15 | Dampak biaya naik 15% |
| S5 | Combined Stress | 1.10 | 1.15 | Permintaan dan biaya meningkat |
| S6 | Efficiency | 1.10 | 0.95 | Permintaan naik, biaya bahan turun 5% |

Semua faktor di atas adalah **nilai eksperimen awal**, bukan hasil pengamatan dataset. Simpan konfigurasi skenario dan tanggal pelaksanaannya.

Setiap skenario wajib menghasilkan:
- total permintaan;
- total produksi;
- total penjualan;
- total pendapatan;
- total biaya variabel;
- total biaya tetap;
- total profit;
- profit rata-rata per hari;
- stok akhir;
- rata-rata stok;
- total hari kekurangan kapasitas/stok;
- service level;
- saldo kas akhir.

---

# 8. Implementasi Mesin Simulasi Python

## 8.1 Persyaratan implementasi

Buat file Python modular. Hindari menaruh semua logika dalam satu fungsi besar.

Struktur yang disarankan:

```text
backend/
└── app/
    └── simulation/
        ├── __init__.py
        ├── config.py
        ├── demand.py
        ├── inventory.py
        ├── production.py
        ├── finance.py
        ├── system_model.py
        ├── scenarios.py
        └── validation.py
```

## 8.2 Kontrak fungsi

Buat fungsi dengan tanggung jawab berikut:

- `prepare_demand_series(data, scenario)`: membentuk permintaan skenario dari seri historis.
- `calculate_production(demand, capacity, inventory, material_per_unit)`: menghitung batas produksi.
- `calculate_material_usage(production, material_per_unit)`: menghitung pemakaian bahan.
- `calculate_reorder_quantity(inventory, reorder_point, target_inventory)`: menghitung pembelian.
- `calculate_revenue(sales, selling_price)`: menghitung pendapatan.
- `calculate_operating_cost(material_usage, material_cost, fixed_cost)`: menghitung biaya operasional.
- `calculate_cash_flow(...)`: menghitung perubahan kas tanpa double counting.
- `run_simulation(data, parameters, scenario)`: menjalankan simulasi penuh dan mengembalikan hasil harian.
- `compare_scenarios(...)`: membandingkan hasil seluruh skenario.

Gunakan validasi input:
- parameter numerik harus finite;
- harga, biaya, kapasitas, kebutuhan bahan, dan stok awal tidak negatif;
- kebutuhan bahan per unit harus lebih besar dari nol;
- faktor skenario harus lebih besar atau sama dengan nol;
- data harian harus terurut berdasarkan tanggal;
- tanggal tidak boleh duplikat pada seri harian.

## 8.3 Bentuk hasil simulasi

Hasil harian minimal memiliki kolom:

```text
date
demand_observed
scenario_demand
production
sales
selling_price
revenue
material_inventory_opening
material_purchases
material_usage
material_inventory_closing
variable_material_cost
fixed_operating_cost
total_operating_cost
operating_profit
cash_opening
purchase_cash_outflow
sales_cash_inflow
fixed_cost_cash_outflow
cash_closing
capacity_limited
inventory_limited
unmet_demand
```

Tambahkan metadata:
- ID eksperimen;
- nama skenario;
- waktu eksekusi;
- versi model;
- parameter yang digunakan;
- rentang tanggal simulasi.

## 8.4 Aturan perhitungan penting

1. Pastikan stok awal dan stok akhir tidak negatif.
2. Produksi tidak boleh melampaui kapasitas.
3. Produksi tidak boleh menggunakan bahan melebihi stok yang tersedia.
4. Penjualan tidak boleh melampaui permintaan skenario atau produksi.
5. Pembelian bahan harus konsisten dengan kebijakan reorder.
6. Pendapatan harus sama dengan penjualan dikali harga.
7. Profit harus sama dengan pendapatan dikurangi total biaya operasional.
8. Arus kas harus menggunakan pembelian aktual, bukan pemakaian bahan, sebagai arus keluar pembelian stok.
9. Jika pembelian dilakukan sebelum produksi pada hari yang sama, dokumentasikan urutan kejadian.
10. Gunakan urutan waktu yang sama secara konsisten di semua skenario.

---

# 9. Evaluasi dan Validasi Model

## 9.1 Uji kualitas data

- tidak ada tanggal yang gagal dikonversi tanpa penjelasan;
- kuantitas dan harga harus positif;
- tidak ada duplikasi yang tidak dijelaskan;
- agregasi harian konsisten dengan data transaksi;
- total pendapatan hasil agregasi harus sama dengan total pendapatan transaksi dalam toleransi numerik yang wajar.

## 9.2 Uji konsistensi persamaan

Buat automated tests untuk:
- `Revenue = Sales * Price`;
- `MaterialUsage = Production * MaterialPerUnit`;
- `InventoryClosing = InventoryOpening + Purchases - Usage`;
- `OperatingProfit = Revenue - TotalOperatingCost`;
- `CashClosing = CashOpening + SalesCashInflow - PurchaseCashOutflow - FixedCostCashOutflow`.

## 9.3 Uji batas

- stok tidak negatif;
- produksi tidak negatif;
- penjualan tidak negatif;
- produksi tidak melebihi kapasitas;
- penjualan tidak melebihi permintaan;
- penjualan tidak melebihi produksi;
- saldo kas boleh negatif hanya jika model memang mengizinkan defisit kas; jika diizinkan, tandai sebagai kondisi risiko, bukan mengubahnya diam-diam menjadi nol.

## 9.4 Uji perilaku

Jalankan uji berikut:
1. Jika permintaan meningkat dan kapasitas serta bahan mencukupi, penjualan tidak boleh menurun karena kenaikan permintaan saja.
2. Jika biaya bahan naik dan faktor lain tetap, profit tidak boleh meningkat akibat kenaikan biaya tersebut.
3. Jika kapasitas diturunkan, produksi tidak boleh meningkat.
4. Jika stok awal diturunkan dan tidak ada pembelian, kemampuan produksi tidak boleh meningkat.
5. Jika harga jual naik dan penjualan serta biaya tetap, pendapatan harus meningkat.
6. Jika permintaan nol, penjualan dan pendapatan harus nol.

## 9.5 Perbandingan baseline dengan data

Bandingkan seri penjualan simulasi baseline dengan data observasi. Karena model memiliki kendala stok dan kapasitas, hasil baseline dapat berbeda dari penjualan historis.

Laporkan metrik yang relevan, misalnya:
- MAE;
- RMSE;
- MAPE hanya jika nilai aktual tidak nol atau gunakan varian yang sesuai;
- korelasi;
- perbandingan visual.

Jangan mengklaim model prediksi akurat jika model sebenarnya merupakan model simulasi skenario dan parameter operasionalnya belum dikalibrasi dari data historis.

## 9.6 Analisis sensitivitas

Uji perubahan parameter:
- biaya bahan baku;
- kapasitas produksi;
- stok awal;
- stok pengaman;
- kebutuhan bahan per unit;
- faktor permintaan.

Tampilkan pengaruhnya terhadap total profit, service level, dan saldo kas akhir.

---

# 10. Rancangan Aplikasi Web

## 10.1 Tujuan aplikasi

Aplikasi menjadi antarmuka untuk:
- melihat ringkasan data penjualan;
- mengelola dataset;
- mengatur parameter operasional;
- menjalankan simulasi sistem dinamis;
- membandingkan skenario;
- mengevaluasi hasil model;
- menyimpan eksperimen;
- menampilkan referensi penelitian;
- mengekspor hasil.

## 10.2 Rekomendasi teknologi

Teknologi yang dapat digunakan:
- Frontend: React + TypeScript.
- UI: Bootstrap 5 dengan AdminLTE 4 jika template tersebut dipilih secara eksplisit.
- Grafik: Chart.js.
- Backend: Python + FastAPI.
- Validasi: Pydantic.
- Data processing: Pandas, NumPy.
- Database: PostgreSQL/Supabase.
- ORM: SQLAlchemy.
- Testing: Pytest.
- Deployment: Vercel untuk frontend dan API Python sesuai dukungan runtime serta batas platform.

Sebelum implementasi, periksa dokumentasi versi teknologi yang benar-benar digunakan. Jangan mengasumsikan seluruh proses Python berjalan sebagai server selalu aktif pada Vercel. Perhatikan batas waktu eksekusi, memori, ukuran request, dan pola serverless. Jika simulasi terlalu berat, pisahkan worker ke layanan yang sesuai.

## 10.3 Modul halaman

### A. Dashboard

Tampilkan:
- total unit kopi terjual;
- total pendapatan observasi;
- rata-rata penjualan harian;
- rata-rata harga jual;
- tren penjualan;
- tren pendapatan;
- produk kopi terlaris;
- distribusi penjualan per hari;
- tanggal dataset yang sedang aktif.

Label dengan jelas bahwa metrik penjualan dan pendapatan merupakan data observasi.

### B. Dataset Management

Fitur:
- unggah CSV;
- validasi kolom wajib;
- pratinjau data;
- ringkasan missing value;
- deteksi duplikasi;
- ringkasan rentang tanggal;
- filter kategori Coffee;
- proses agregasi harian;
- unduh hasil bersih.

Jangan menimpa dataset sebelumnya tanpa konfirmasi dan pencatatan versi.

### C. Business Parameters

Sediakan input:
- biaya bahan baku per unit;
- kebutuhan bahan per unit kopi;
- persediaan awal;
- kapasitas produksi harian;
- biaya tetap harian;
- lead time;
- stok pengaman;
- target persediaan;
- saldo kas awal.

Setiap parameter wajib menampilkan satuan dan label sumber/status: referensi, asumsi sementara, atau skenario.

### D. Dynamic Simulation

Fitur:
- pilih dataset;
- pilih tanggal awal dan akhir;
- pilih skenario;
- ubah parameter;
- jalankan simulasi;
- tampilkan status proses;
- tampilkan hasil harian;
- tampilkan stok, produksi, penjualan, pendapatan, biaya, profit, dan kas;
- simpan eksperimen.

### E. Scenario Analysis

Tampilkan perbandingan skenario:
- Baseline;
- Demand Growth;
- Demand Decline;
- Cost Increase;
- Combined Stress;
- Efficiency.

Gunakan tabel perbandingan dan grafik yang dapat dibaca. Jangan hanya menggunakan warna untuk membedakan skenario; sertakan nama/legenda yang jelas.

### F. Model Evaluation

Tampilkan:
- status pemeriksaan data;
- hasil uji konsistensi persamaan;
- hasil uji batas;
- hasil uji perilaku;
- metrik perbandingan baseline dengan data;
- analisis sensitivitas;
- catatan keterbatasan model.

Jangan menampilkan badge “Valid” jika pengujian belum dijalankan.

### G. Research References

Simpan:
- judul referensi;
- penulis;
- tahun;
- jurnal/penerbit;
- DOI;
- URL;
- variabel model yang didukung;
- catatan relevansi.

Prioritaskan referensi ilmiah tahun 2020 hingga terbaru sesuai ketentuan tugas. Verifikasi sumber, jangan membuat DOI atau sitasi palsu.

### H. Reports

Fitur:
- ekspor hasil simulasi CSV;
- ekspor ringkasan skenario;
- ekspor grafik;
- ekspor tabel evaluasi;
- catat parameter dan versi model yang digunakan.

## 10.4 Alur pengguna

1. Pengguna membuka dashboard.
2. Pengguna memeriksa dataset aktif.
3. Pengguna membuka Dataset Management untuk memvalidasi atau mengganti dataset.
4. Pengguna membuka Business Parameters dan mengisi parameter.
5. Pengguna memilih periode dan skenario simulasi.
6. Pengguna menjalankan simulasi.
7. Sistem memvalidasi input.
8. Backend menjalankan model.
9. Sistem menyimpan metadata dan hasil.
10. Pengguna membuka Scenario Analysis dan Model Evaluation.
11. Pengguna mengekspor hasil penelitian.

---

# 11. Rancangan Backend API

Gunakan prefix `/api`.

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/health` | Status backend |
| GET | `/api/dashboard` | Ringkasan data |
| GET | `/api/datasets` | Daftar dataset |
| POST | `/api/datasets/upload` | Unggah dataset |
| GET | `/api/datasets/{id}` | Detail dataset |
| POST | `/api/datasets/{id}/process` | Validasi dan proses dataset |
| GET | `/api/parameters` | Daftar parameter |
| POST | `/api/parameters` | Simpan parameter |
| PUT | `/api/parameters/{id}` | Ubah parameter |
| POST | `/api/simulation/run` | Jalankan simulasi |
| GET | `/api/simulation/{id}` | Detail hasil simulasi |
| GET | `/api/simulation/{id}/results` | Hasil harian |
| POST | `/api/scenarios/compare` | Bandingkan skenario |
| POST | `/api/evaluation/run` | Jalankan evaluasi |
| GET | `/api/references` | Daftar referensi |
| POST | `/api/references` | Tambah referensi |
| POST | `/api/reports/export` | Ekspor laporan |

Ketentuan API:
- gunakan Pydantic untuk validasi request dan response;
- gunakan HTTP status code yang tepat;
- tangani kesalahan dengan pesan yang dapat dipahami;
- jangan mengirim traceback internal ke frontend;
- jangan menerima nilai parameter yang tidak finite;
- validasi tipe dan rentang tanggal;
- batasi ukuran upload;
- validasi file berdasarkan isi, bukan hanya ekstensi;
- jangan menaruh secret di kode frontend;
- gunakan environment variables untuk kredensial;
- simpan versi model dan parameter bersama setiap hasil simulasi.

---

# 12. Rancangan Database

Tabel yang disarankan:

| Tabel | Fungsi |
|---|---|
| `users` | Pengguna aplikasi jika autentikasi diterapkan |
| `datasets` | Metadata dataset |
| `dataset_columns` | Metadata kolom dan pemetaan |
| `products` | Produk kopi |
| `ingredients` | Bahan baku |
| `recipes` | Kebutuhan bahan per produk |
| `business_parameters` | Parameter operasional |
| `scenarios` | Konfigurasi skenario |
| `simulation_runs` | Metadata eksekusi |
| `simulation_results` | Hasil harian |
| `model_evaluations` | Hasil pengujian |
| `research_references` | Referensi ilmiah |

Aturan:
1. Gunakan primary key yang konsisten.
2. Gunakan foreign key untuk hubungan antarentitas.
3. Simpan waktu pembuatan dan pembaruan.
4. Simpan parameter sebagai snapshot pada setiap simulation run agar hasil lama dapat direproduksi.
5. Jangan hanya menyimpan parameter terbaru; hasil eksperimen lama harus tetap dapat ditelusuri.
6. Jika autentikasi tidak dibutuhkan untuk versi akademik awal, sederhanakan tabel pengguna tetapi jangan membuat autentikasi palsu.

---

# 13. Struktur Proyek Aplikasi

```text
BeverageBiz-Analytics/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── pages/
│   │   │   ├── Dashboard/
│   │   │   ├── Datasets/
│   │   │   ├── Parameters/
│   │   │   ├── Simulation/
│   │   │   ├── Scenarios/
│   │   │   ├── Evaluation/
│   │   │   ├── References/
│   │   │   └── Reports/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── utils/
│   ├── public/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── simulation/
│   │   ├── evaluation/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── research/
│   ├── notebooks/
│   ├── dataset/
│   ├── references/
│   ├── experiments/
│   ├── figures/
│   └── documentation/
├── docs/
│   ├── architecture.md
│   ├── dataset-documentation.md
│   ├── mathematical-model.md
│   ├── cld-sfd.md
│   ├── api-documentation.md
│   ├── testing-report.md
│   └── deployment.md
├── .env.example
├── .gitignore
└── README.md
```

Jika notebook dan dataset penelitian disimpan di repositori terpisah, dokumentasikan hubungan keduanya di README utama.

---

# 14. Standar Antarmuka dan Pengalaman Pengguna

## 14.1 Prinsip visual

Bangun antarmuka yang:
- profesional;
- konsisten;
- mudah dipahami mahasiswa/dosen;
- memiliki hierarki visual jelas;
- responsif pada desktop dan tablet;
- tidak terlihat seperti kumpulan komponen demo;
- tidak menggunakan terlalu banyak warna aksen;
- memiliki ruang kosong yang cukup;
- menggunakan tipografi dan ukuran komponen konsisten.

## 14.2 Navigasi

Gunakan navigasi yang konsisten:
- Dashboard;
- Dataset;
- Business Parameters;
- Simulation;
- Scenario Analysis;
- Model Evaluation;
- Research References;
- Reports.

## 14.3 Komponen antarmuka

Gunakan:
- KPI cards untuk ringkasan;
- tabel dengan pencarian, sorting, dan pagination jika diperlukan;
- form dengan label, satuan, validasi, dan helper text;
- grafik dengan judul, sumbu, satuan, tooltip, dan legenda;
- loading state saat proses;
- empty state jika belum ada data;
- error state dengan solusi yang jelas;
- confirmation dialog untuk operasi yang menghapus atau mengganti data.

## 14.4 Aturan UX

1. Jangan menggunakan angka dummy pada dashboard produksi.
2. Jika data belum tersedia, tampilkan empty state, bukan angka rekaan.
3. Jangan membuat tombol yang tidak mempunyai aksi.
4. Tampilkan status proses simulasi.
5. Beri tahu pengguna parameter mana yang masih berupa asumsi.
6. Tampilkan satuan pada setiap input numerik.
7. Berikan ringkasan parameter yang digunakan sebelum simulasi dijalankan.
8. Tampilkan pesan validasi di dekat input yang salah.
9. Pastikan grafik dapat dibaca pada layar kecil.
10. Jangan menyembunyikan keterbatasan model.

---

# 15. Pengujian Aplikasi

## 15.1 Pengujian backend

Gunakan Pytest untuk menguji:
- pembacaan dataset;
- validasi kolom;
- agregasi harian;
- fungsi permintaan;
- batas produksi;
- pemakaian bahan;
- persediaan;
- pembelian;
- pendapatan;
- biaya;
- profit;
- arus kas;
- seluruh skenario;
- endpoint API;
- validasi input tidak sah.

## 15.2 Pengujian frontend

Uji:
- semua halaman dapat dibuka;
- navigasi berfungsi;
- form parameter tervalidasi;
- unggah dataset menampilkan hasil;
- tombol simulasi memanggil API;
- loading dan error state tampil;
- tabel dan grafik menampilkan data API;
- filter bekerja;
- ekspor bekerja;
- tampilan responsif.

## 15.3 Pengujian integrasi

Pastikan:
1. Frontend mengirim request dengan format benar.
2. Backend menerima dan memvalidasi request.
3. Backend menjalankan versi model yang benar.
4. Hasil simulasi dikirim dalam struktur response yang konsisten.
5. Frontend menampilkan hasil tanpa mengubah nilai.
6. Hasil yang disimpan dapat dibuka kembali.
7. Parameter yang digunakan dapat ditelusuri.

## 15.4 Kriteria selesai

Jangan menyatakan aplikasi selesai jika:
- ada menu utama yang belum berfungsi;
- hasil masih menggunakan data dummy;
- persamaan model belum diuji;
- simulasi tidak dapat direproduksi;
- API gagal di lingkungan deployment;
- kredensial atau secret terekspos;
- hasil profit tidak dapat ditelusuri ke parameter.

---

# 16. Deployment dan GitHub

## 16.1 Persiapan Git

1. Buat repositori GitHub.
2. Pastikan `.gitignore` mengecualikan:
   - `.env`;
   - `venv/`;
   - `__pycache__/`;
   - `node_modules/`;
   - file sementara;
   - kredensial;
   - file dataset yang tidak boleh didistribusikan.
3. Buat `.env.example` tanpa nilai rahasia.
4. Tambahkan README berisi cara instalasi, menjalankan, dan menguji.
5. Commit per tahap dengan pesan yang jelas.

Contoh:

```bash
git init
git add .
git commit -m "chore: initialize project structure"
git branch -M main
git remote add origin <GITHUB_REPOSITORY_URL>
git push -u origin main
```

Jika repositori sudah ada, periksa remote dan status Git sebelum menambahkan remote baru.

## 16.2 Environment variables

Buat `.env.example` untuk variabel yang diperlukan, misalnya:

```text
DATABASE_URL=
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
API_BASE_URL=
```

Jangan pernah memasukkan nilai asli service role key ke frontend atau repositori publik. Gunakan hanya di lingkungan server yang aman.

## 16.3 Deployment Vercel

Sebelum deployment:
1. Pastikan frontend dapat dibangun secara lokal.
2. Pastikan backend berjalan dan endpoint health merespons.
3. Pastikan CORS mengizinkan domain frontend yang benar.
4. Pastikan environment variables telah disetel pada proyek deployment.
5. Pastikan koneksi database menggunakan konfigurasi produksi.
6. Pastikan file upload dan hasil simulasi sesuai batas platform.
7. Uji endpoint dari domain deployment.
8. Uji alur aplikasi dari awal hingga ekspor.

Jika frontend dan FastAPI dideploy dalam satu proyek Vercel, gunakan konfigurasi yang kompatibel dengan Python Functions dan routing Vercel. Periksa dokumentasi terbaru untuk runtime, batas durasi, memori, dan ukuran payload. Jangan menganggap proses backend sebagai server permanen.

Jika proses simulasi melewati batas serverless:
- pindahkan proses berat ke worker/service terpisah;
- gunakan job ID dan status proses;
- simpan hasil ke database;
- frontend melakukan polling status atau mengambil hasil ketika selesai.

Jangan mengklaim deployment berhasil sebelum URL produksi diuji langsung.

---

# 17. Referensi Ilmiah dan Etika Penelitian

## 17.1 Referensi

Cari jurnal ilmiah yang relevan dan terbit pada 2020 hingga terbaru, terutama:
- sistem dinamis dalam manajemen operasi;
- pengendalian persediaan bahan baku;
- permintaan dan penjualan kedai kopi;
- profitabilitas bisnis makanan/minuman;
- simulasi skenario dan analisis sensitivitas.

Salah satu referensi yang telah ditemukan dalam penelusuran awal:

Panjaitan, S. R. J., Siagian, O. P., Sitorus, A. T. S., & Silalahi, F. T. R. (2025). “Analisis Peningkatan Profit Pada UMKM Jus Kairos dengan Menggunakan Sistem Dinamik.” *Jurnal Ilmiah Wahana Pendidikan*, 11(7.D), 228–242.

URL: https://jurnal.peneliti.net/index.php/JIWP/article/view/11244

Gunakan artikel tersebut sebagai referensi pendekatan sistem dinamis, bukan sebagai sumber data Maven Roasters. Periksa isi lengkap, metadata, dan format sitasi sebelum dimasukkan ke daftar pustaka.

## 17.2 Aturan sitasi dan integritas

1. Gunakan Mendeley untuk mengelola referensi.
2. Catat DOI atau URL yang benar.
3. Baca sumber asli sebelum mengutip.
4. Jangan mengarang kutipan, DOI, penulis, atau tahun.
5. Parafrase dengan pemahaman sendiri dan tetap berikan sitasi.
6. Bedakan temuan penulis lain dari hasil eksperimen sendiri.
7. Jangan menyalin artikel atau laporan mahasiswa lain.
8. Jangan menjanjikan persentase tertentu pada Turnitin atau AI detector.
9. Simpan bukti hasil pemeriksaan sesuai instruksi dosen.
10. Artikel ilmiah harus menggambarkan pekerjaan dan hasil yang benar-benar dilakukan.

---

# 18. Dokumen dan Bukti yang Harus Dikumpulkan

Simpan bukti berikut:

- dataset sumber dan URL;
- catatan versi dataset;
- notebook persiapan data;
- notebook model sistem dinamis;
- notebook evaluasi;
- file CSV hasil pembersihan;
- tabel variabel;
- daftar sumber parameter;
- CLD;
- SFD;
- persamaan matematis;
- hasil uji model;
- hasil enam skenario;
- grafik simulasi;
- screenshot aplikasi;
- URL GitHub;
- URL deployment;
- dokumentasi cara menjalankan aplikasi;
- referensi jurnal dan pustaka Mendeley.

Untuk artikel, ikuti format modul perkuliahan yang berlaku. Jangan mengarang hasil penelitian untuk melengkapi bagian hasil dan pembahasan.

---

# 19. Checklist Tahap demi Tahap

## Tahap 1 — Dataset

- [ ] Dataset diunduh dari sumber yang benar.
- [ ] Versi dan tanggal unduh dicatat.
- [ ] File dapat dibaca.
- [ ] Kolom wajib diverifikasi.
- [ ] Audit missing value selesai.
- [ ] Audit duplikasi selesai.
- [ ] Kategori Coffee berhasil difilter.
- [ ] Data harian berhasil dibuat.
- [ ] Harga rata-rata dihitung secara tertimbang.
- [ ] CSV bersih disimpan.
- [ ] Grafik eksploratif dibuat.

## Tahap 2 — Model

- [ ] Variabel observasi dan asumsi dipisahkan.
- [ ] Parameter memiliki satuan.
- [ ] Parameter memiliki sumber/status.
- [ ] CLD selesai.
- [ ] SFD selesai.
- [ ] Persamaan didokumentasikan.
- [ ] Urutan waktu simulasi ditetapkan.
- [ ] Mesin simulasi Python dibuat.
- [ ] Hasil baseline diperiksa.

## Tahap 3 — Evaluasi

- [ ] Uji satuan selesai.
- [ ] Uji persediaan selesai.
- [ ] Uji kapasitas selesai.
- [ ] Uji penjualan selesai.
- [ ] Uji profit selesai.
- [ ] Uji arus kas selesai.
- [ ] Enam skenario dijalankan.
- [ ] Analisis sensitivitas dilakukan.
- [ ] Keterbatasan model didokumentasikan.

## Tahap 4 — Aplikasi

- [ ] Backend selesai.
- [ ] API terdokumentasi.
- [ ] Database tersambung.
- [ ] Frontend selesai.
- [ ] Semua menu berfungsi.
- [ ] Tidak ada data dummy yang menyamar sebagai data asli.
- [ ] Grafik berasal dari API/hasil yang benar.
- [ ] Pengujian integrasi selesai.
- [ ] Deployment diuji.

## Tahap 5 — Pelaporan

- [ ] Hasil aktual disimpan.
- [ ] Grafik dan tabel diekspor.
- [ ] Referensi diverifikasi.
- [ ] Artikel ditulis berdasarkan hasil aktual.
- [ ] Sitasi dikelola dengan Mendeley.
- [ ] Dokumen DOC dan PDF disiapkan.
- [ ] Bukti pemeriksaan orisinalitas disiapkan sesuai instruksi dosen.

---

# 20. Prompt Eksekusi untuk Kilo/Copilot

Gunakan prompt berikut sebagai instruksi utama ketika memberikan dokumen ini kepada AI coding agent.

```text
Baca seluruh file spesifikasi BeverageBiz Analytics terlebih dahulu.

Tugas Anda adalah membangun proyek sesuai dokumen tersebut secara bertahap dan teruji.

ATURAN:
1. Jangan mengerjakan semua tahap sekaligus.
2. Mulai dari audit struktur proyek dan dataset.
3. Jangan mengarang data, parameter, hasil, atau referensi.
4. Pisahkan data observasi, referensi eksternal, asumsi, dan skenario.
5. Pertahankan persamaan matematis sesuai dokumentasi.
6. Jika menemukan inkonsistensi, jelaskan masalah dan usulkan koreksi sebelum mengubah model.
7. Buat kode modular, dapat diuji, dan terdokumentasi.
8. Jangan gunakan data dummy untuk menggantikan hasil produksi.
9. Jangan membuat UI yang hanya terlihat bagus tetapi tidak berfungsi.
10. Jangan menyatakan tahap selesai sebelum menjalankan pengujian dan melaporkan hasilnya.

URUTAN:
Tahap 1: Audit dataset dan buat notebook persiapan data.
Tahap 2: Implementasikan model sistem dinamis Python.
Tahap 3: Buat unit tests dan evaluasi enam skenario.
Tahap 4: Dokumentasikan hasil dan parameter.
Tahap 5: Bangun backend API.
Tahap 6: Bangun frontend.
Tahap 7: Integrasikan seluruh modul.
Tahap 8: Uji aplikasi sebagai pengguna.
Tahap 9: Siapkan GitHub dan deployment Vercel.

SETIAP TAHAP HARUS MENGHASILKAN:
- daftar file yang dibuat/diubah;
- penjelasan implementasi;
- perintah menjalankan;
- hasil pengujian aktual;
- masalah yang ditemukan;
- keterbatasan yang masih ada;
- checklist tahap berikutnya.

Mulai dengan Tahap 1 saja. Jangan lanjut ke Tahap 2 sebelum saya memeriksa hasil Tahap 1.
```

## Prompt evaluasi dari perspektif pengguna

```text
Lakukan audit menyeluruh terhadap aplikasi BeverageBiz Analytics dari sudut pandang pengguna akhir, mahasiswa, dan dosen penguji.

Jangan hanya menilai desain visual. Uji alur nyata:
1. Membuka dashboard.
2. Memeriksa dataset.
3. Mengunggah atau memproses dataset.
4. Mengubah parameter.
5. Menjalankan simulasi.
6. Membandingkan skenario.
7. Membuka evaluasi model.
8. Melihat referensi.
9. Mengekspor hasil.

Periksa:
- kesesuaian data dan label;
- validitas perhitungan;
- konsistensi satuan;
- keterlacakan parameter;
- kejelasan asumsi;
- keakuratan grafik;
- kegunaan setiap tombol;
- responsivitas;
- aksesibilitas;
- error handling;
- keamanan;
- performa;
- konsistensi tampilan.

Jangan menyatakan fitur berfungsi hanya karena komponennya terlihat. Jalankan alur atau tes yang membuktikannya.

Kelompokkan temuan menjadi:
- Critical;
- High;
- Medium;
- Low.

Untuk setiap temuan tuliskan:
- lokasi/halaman;
- langkah reproduksi;
- masalah;
- dampak terhadap pengguna atau validitas penelitian;
- rekomendasi perbaikan;
- kriteria penerimaan setelah diperbaiki.

Setelah audit, buat rencana perbaikan berdasarkan prioritas. Jangan mengubah kode sebelum melaporkan temuan dan meminta persetujuan saya.
```

---

# 21. Definisi Selesai Proyek

Proyek dianggap memenuhi rancangan ini apabila:

1. Dataset dapat ditelusuri ke sumbernya dan proses pembersihannya terdokumentasi.
2. Data observasi dipisahkan dari parameter asumsi.
3. CLD, SFD, dan persamaan saling konsisten.
4. Mesin simulasi menghasilkan hasil yang dapat direproduksi.
5. Seluruh skenario dapat dijalankan.
6. Pengujian batas dan perilaku model lulus atau setiap kegagalan dijelaskan.
7. Aplikasi menampilkan data dan hasil simulasi yang benar-benar berasal dari backend.
8. Parameter yang digunakan pada eksperimen dapat ditelusuri.
9. Deployment telah diuji melalui URL publik.
10. Artikel dan laporan disusun dari proses serta hasil yang benar-benar dilakukan.

**Prinsip akhir:** validitas penelitian lebih penting daripada banyaknya fitur. Bangun model yang transparan, dapat diuji, dan dapat dijelaskan sebelum memperluas aplikasi.
"""

out = "/mnt/data/BeverageBiz_Analytics_Spesifikasi_Lengkap.md"
pypandoc.convert_text(md, "md", format="md", outputfile=out, extra_args=["--standalone"])
print(out, os.path.getsize(out))
