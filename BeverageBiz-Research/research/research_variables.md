# Variabel Penelitian BeverageBiz Analytics

## 1. Variabel Observasi (Dari Dataset)

| Nama | Simbol | Satuan | Deskripsi | Sumber |
|------|--------|--------|-----------|--------|
| Permintaan terealisasi | $D_{obs}$ | unit/hari | Jumlah `transaction_qty` harian kategori Coffee | Agregasi dataset |
| Penjualan aktual teramati | $S_{obs}$ | unit/hari | Sama dengan $D_{obs}$ (kuantitas transaksi yang sama) | Agregasi dataset |
| Harga jual rata-rata | $P_{obs}$ | USD/unit | Pendapatan harian / kuantitas harian | Perhitungan tertimbang |
| Pendapatan teramati | $R_{obs}$ | USD/hari | Kuantitas × harga per transaksi, lalu dijumlahkan harian | Agregasi dataset |
| Jumlah transaksi | $T_{obs}$ | transaksi/hari | ID transaksi unik per hari | Agregasi dataset |
| Waktu | $t$ | hari | Tanggal transaksi (1–181) | Dataset |

> **Catatan:** Permintaan dan penjualan teramati berasal dari kuantitas transaksi yang sama. **Jangan** memperlakukannya sebagai dua pengukuran independen.

## 2. Parameter Eksternal / Asumsi (Perlu Sumber)

| Nama | Simbol | Satuan | Status | Nilai Awal | Sumber/Alasan |
|------|--------|--------|--------|------------|---------------|
| Kebutuhan bahan per unit kopi | $a$ | unit bahan/unit kopi | Asumsi sementara | 1.0 | Asumsi: 1 unit bahan per unit kopi (perlu referensi resep) |
| Biaya bahan per unit | $C_u$ | USD/unit bahan | Asumsi sementara | 0.80 | Asumsi: ~25% dari harga jual rata-rata $3.00 |
| Persediaan awal | $I_0$ | unit bahan | Asumsi sementara | 5000 | Asumsi: ~10 hari rata-rata penjualan |
| Kapasitas produksi | $K$ | unit kopi/hari | Asumsi sementara | 1000 | Asumsi: ~2x rata-rata permintaan harian |
| Biaya tetap harian | $F$ | USD/hari | Asumsi sementara | 200 | Asumsi: sewa, gaji, utilitas (perlu referensi UMKM kopi) |
| Lead time pemasok | $L$ | hari | Referensi/Asumsi | 3 | Referensi umum lead time bahan kopi |
| Stok pengaman | $SS$ | unit bahan | Kebijakan/Asumsi | 500 | Asumsi: 1 hari rata-rata pemakaian |
| Target persediaan | $I_{target}$ | unit bahan | Kebijakan/Asumsi | 3000 | Asumsi: 6 hari rata-rata pemakaian |
| Faktor permintaan skenario | $M_t$ | rasio | Skenario | 1.0 (baseline) | Variabel eksperimen |
| Faktor biaya bahan skenario | $M_c$ | rasio | Skenario | 1.0 (baseline) | Variabel eksperimen |

> **Aturan:** Setiap parameter asumsi **harus** memiliki sumber, alasan, satuan, dan status yang jelas. Jika belum memiliki sumber, beri label **asumsi sementara** dan jangan menyajikannya sebagai fakta.

## 3. Variabel Hasil Simulasi

| Variabel | Simbol | Satuan | Deskripsi |
|----------|--------|--------|-----------|
| Permintaan skenario | $D_t$ | unit/hari | $D_{obs,t} \times M_t$ |
| Produksi | $Q_t$ | unit/hari | $\min(D_t, K, I_t / a)$ |
| Penjualan simulasi | $S_t$ | unit/hari | $\min(D_t, Q_t)$ |
| Pemakaian bahan | $U_t$ | unit bahan/hari | $a \times Q_t$ |
| Pembelian bahan | $B_t$ | unit bahan/hari | Kebijakan reorder point |
| Persediaan bahan | $I_t$ | unit bahan | $I_{t-1} + B_t - U_t$ |
| Pendapatan | $R_t$ | USD/hari | $S_t \times P_t$ |
| Biaya variabel | $VC_t$ | USD/hari | $U_t \times C_u$ |
| Biaya tetap | $F$ | USD/hari | Tetap per hari |
| Total biaya | $TC_t$ | USD/hari | $VC_t + F$ |
| Profit operasional | $Profit_t$ | USD/hari | $R_t - TC_t$ |
| Kas | $Cash_t$ | USD | Akumulasi arus kas |
| Service level | $SL$ | % | $\frac{\sum S_t}{\sum D_t} \times 100\%$ |

## 4. Konsistensi Satuan (Pemeriksaan Wajib)

| Variabel | Satuan | Konsistensi |
|----------|--------|-------------|
| $D_t, Q_t, S_t$ | unit kopi/hari | ✅ |
| $a$ | unit bahan/unit kopi | ✅ |
| $I_t, B_t, U_t$ | unit bahan | ✅ |
| $P_t$ | USD/unit kopi | ✅ |
| $C_u$ | USD/unit bahan | ✅ |
| $R_t, VC_t, F, TC_t, Profit_t$ | USD/hari | ✅ |
| $Cash_t$ | USD | ✅ |

> **Peringatan:** Jika model menggunakan satuan bahan berupa gram, **semua** parameter bahan harus dikonversi ke gram. Jangan mencampur kilogram dan gram.

## 5. Status Parameter (Update Saat Disepakati)

| Parameter | Status | Tanggal Update | Penetap |
|-----------|--------|----------------|---------|
| $a$ | Asumsi sementara | 2026-12-01 | - |
| $C_u$ | Asumsi sementara | 2026-12-01 | - |
| $I_0$ | Asumsi sementara | 2026-12-01 | - |
| $K$ | Asumsi sementara | 2026-12-01 | - |
| $F$ | Asumsi sementara | 2026-12-01 | - |
| $L$ | Asumsi sementara | 2026-12-01 | - |
| $SS$ | Asumsi sementara | 2026-12-01 | - |
| $I_{target}$ | Asumsi sementara | 2026-12-01 | - |