# Laporan Pengujian

## Pengujian Data
- 149.116 baris mentah; 11 kolom; tidak ada missing value kritis.
- Tidak ada duplikasi identik pada data mentah.
- 58.416 transaksi kategori Coffee.
- 181 baris agregasi harian.
- Total demand Coffee: 89.250 unit.
- Total revenue Coffee: USD 269.952,45.

## Pengujian Simulasi
- Keenam skenario S1 sampai S6 dapat dijalankan.
- 62 pengujian persamaan, batas, dan perilaku lulus.
- Baseline reproduksi sales: MAE/RMSE/MAPE mendekati nol pada parameter kapasitas/asumsi yang mencukupi.

## Pengujian Otomatis
Perintah:

```bash
cd BeverageBiz-Research/backend
python -m pytest -q
```

## Pengujian Frontend
Perintah:

```bash
cd BeverageBiz-Research/frontend
npm run build
```

Kondisi selesai memerlukan backend aktif dan pengujian browser manual pada seluruh delapan halaman.
