# Dataset Documentation

## Sumber Dataset
- **Nama:** Coffee Shop Sales – Maven Roasters
- **Platform:** Kaggle
- **URL:** https://www.kaggle.com/datasets/ahmedabbas757/coffee-sales
- **Periode:** 1 Januari – 30 Juni 2023
- **Lokasi:** Tiga cabang di New York (Hell's Kitchen, Astoria, Lower Manhattan)

## File Dataset
| File | Deskripsi | Baris | Kolom |
|------|-----------|-------|-------|
| `raw/coffee_original.xlsx` | Dataset mentah dari Kaggle | 149.116 | 11 |
| `processed/coffee_transaction_clean.csv` | Transaksi kategori Coffee bersih | 58.416 | 15 |
| `processed/coffee_daily_dataset.csv` | Agregasi harian kategori Coffee | 181 | 7 |

## Kolom Dataset Mentah
| Kolom | Tipe | Deskripsi |
|-------|------|-----------|
| transaction_id | int64 | Identitas transaksi unik |
| transaction_date | datetime64 | Tanggal transaksi |
| transaction_time | object | Waktu transaksi (HH:MM:SS) |
| transaction_qty | int64 | Jumlah unit produk |
| store_id | int64 | Identitas cabang |
| store_location | object | Lokasi cabang |
| product_id | int64 | Identitas produk |
| unit_price | float64 | Harga per unit (USD) |
| product_category | object | Kategori produk |
| product_type | object | Jenis produk |
| product_detail | object | Detail produk |

## Kategori Produk
| Kategori | Jumlah Transaksi |
|----------|------------------|
| Coffee | 58.416 |
| Tea | 45.449 |
| Bakery | 22.796 |
| Drinking Chocolate | 11.468 |
| Flavours | 6.790 |
| Coffee beans | 1.753 |
| Loose Tea | 1.210 |
| Branded | 747 |
| Packaged Chocolate | 487 |

## Lokasi Toko
| Lokasi | Jumlah Transaksi |
|--------|------------------|
| Hell's Kitchen | 50.735 |
| Astoria | 50.599 |
| Lower Manhattan | 47.782 |

## Proses Pembersihan (Notebook 01_data_preparation.ipynb)
1. **Normalisasi kolom**: lowercase, strip whitespace
2. **Validasi kolom wajib**: Semua 11 kolom ditemukan
3. **Konversi tipe data**: transaction_date → datetime, transaction_qty/unit_price → numeric
4. **Hapus duplikasi**: 0 baris duplikat identik
5. **Hapus missing values**: 0 missing values pada kolom kritis
6. **Filter nilai positif**: transaction_qty > 0, unit_price > 0
7. **Filter kategori Coffee**: Case-insensitive match "coffee"
8. **Fitur turunan**: revenue, day_of_week, month, hour
9. **Agregasi harian**: demand_observed, revenue_observed, transaction_count, average_price (tertimbang)
10. **Lengkapi kalender**: Isi tanggal tanpa transaksi dengan 0, forward-fill average_price

## Catatan Metodologis
- `demand_observed` = jumlah unit kopi terjual (permintaan terealisasi)
- Data **tidak** menunjukkan calon pembeli yang gagal beli karena stok habis
- Tanggal tanpa transaksi diberi 0 hanya jika dalam periode observasi
- Harga rata-rata harian dihitung tertimbang: total pendapatan / total unit
- Dataset utama penelitian: kategori **Coffee** saja (58.416 transaksi)

## Tanggal Proses
- Unduh dataset: 2026-12-01
- Proses pembersihan: 2026-12-01
- Versi notebook: 1.0