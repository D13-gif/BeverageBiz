# Persamaan Model Sistem Dinamis - BeverageBiz Analytics

## Notasi
- Indeks waktu: $t = 1, 2, ..., T$ (harian)
- Variabel observasi diberi subscript `obs`
- Variabel simulasi tidak diberi subscript `obs`
- Parameter konstan tidak bergantung pada $t$ kecuali dinyatakan

---

## A. Permintaan (Demand)

### A.1 Permintaan Berbasis Pola Historis
$$D_t = D_{obs,t} \times M_t$$

- $D_{obs,t}$: Permintaan terealisasi dari dataset (unit/hari)
- $M_t$: Faktor skenario permintaan (rasio, default 1.0)

**Contoh Skenario:**
- Baseline: $M_t = 1.00$
- Kenaikan permintaan 10%: $M_t = 1.10$
- Penurunan permintaan 10%: $M_t = 0.90$

> **Catatan:** Ini adalah simulasi perubahan terhadap pola historis, **bukan** data permintaan tambahan yang diamati.

---

## B. Kapasitas Produksi dan Batas Bahan

### B.1 Produksi yang Mungkin Berdasarkan Bahan
$$\text{AvailableProductionByMaterial}_t = \frac{I_t}{a}$$

### B.2 Produksi Aktual
$$Q_t = \max\left(0,\; \min\left(D_t,\; K,\; \text{AvailableProductionByMaterial}_t\right)\right)$$

- $Q_t$: Unit yang diproduksi hari $t$
- $K$: Kapasitas produksi harian (unit kopi/hari)
- $I_t$: Persediaan bahan baku di awal hari $t$ (unit bahan)
- $a$: Kebutuhan bahan per unit kopi (unit bahan/unit kopi)

---

## C. Penjualan Aktual dalam Simulasi

$$S_t = \min(D_t,\; Q_t)$$

> **Asumsi:** Produksi yang direncanakan tersedia untuk dijual pada hari yang sama. Tidak ada persediaan barang jadi (finished goods inventory).

---

## D. Pemakaian Bahan Baku

$$U_t = a \times Q_t$$

- $U_t$: Bahan baku yang dikonsumsi (unit bahan/hari)

---

## E. Persediaan Bahan Baku (Stock)

### E.1 Persamaan Stok
$$I_{t+1} = I_t + B_t - U_t$$

### E.2 Kendala
- $I_t \ge 0$ (persediaan tidak negatif)
- $U_t \le I_t$ (pemakaian tidak melebihi stok tersedia)
- $B_t \ge 0$ (pembelian tidak negatif)

---

## F. Kebijakan Pemesanan (Reorder Point)

### F.1 Reorder Point (ROP)
$$\text{ROP} = \text{AverageDailyMaterialUsage} \times L + SS$$

- $\text{AverageDailyMaterialUsage}$: Rata-rata pemakaian bahan harian (dihitung dari data historis atau simulasi)
- $L$: Lead time pemasok (hari)
- $SS$: Stok pengaman (unit bahan)

### F.2 Kebijakan Pemesanan Sederhana
$$\text{If } I_t \le \text{ROP}: \quad B_t = \max(0,\; I_{\text{target}} - I_t)$$
$$\text{Else}: \quad B_t = 0$$

- $I_{\text{target}}$: Target persediaan (unit bahan)

> **Asumsi Versi 1:** Pembelian tersedia pada awal langkah hari yang sama (instant replenishment).
> **Versi Lanjutan:** Tambahkan antrean pesanan untuk memodelkan lead time aktual.

---

## G. Pendapatan (Revenue)

$$R_t = S_t \times P_t$$

- $P_t$: Harga jual per unit hari $t$
- Jika menggunakan harga rata-rata historis: $P_t = P_{obs,t} = \frac{R_{obs,t}}{D_{obs,t}}$
- Jika harga diubah pada skenario: tampilkan nilai skenario secara eksplisit

---

## H. Biaya Bahan yang Dikonsumsi (Variable Material Cost)

$$VC_t = U_t \times C_{u,t}$$

- $C_{u,t}$: Biaya bahan per unit hari $t$
- Baseline: $C_{u,t} = C_u$
- Skenario kenaikan biaya: $C_{u,t} = C_u \times M_c$

---

## I. Total Biaya Operasional

$$TC_t = VC_t + F$$

- $F$: Biaya tetap harian (USD/hari)

---

## J. Profit Operasional Simulasi

$$\text{OperatingProfit}_t = R_t - TC_t$$

> **Penting:** Profit ini menggunakan **biaya bahan yang dikonsumsi** ($VC_t$), bukan pembelian bahan.

---

## K. Arus Kas (Cash Flow)

### K.1 Persamaan Kas
$$\text{Cash}_{t+1} = \text{Cash}_t + R_t - (B_t \times C_{u,t}) - F$$

### K.2 Penjelasan Komponen
- $+R_t$: Penerimaan pendapatan (asumsi tunai)
- $-B_t \times C_{u,t}$: Pengeluaran pembelian bahan (dibayar saat beli)
- $-F$: Pengeluaran biaya tetap

> **Penting - Menghindari Double Counting:**
> - **OperatingProfit** menggunakan biaya bahan yang **dikonsumsi** ($U_t \times C_u$)
> - **CashBalance** menggunakan pengeluaran **pembelian** bahan ($B_t \times C_u$)
> - **JANGAN** mengurangi keduanya sekaligus pada persamaan kas

> **Asumsi Arus Kas:**
> - Seluruh pendapatan diterima tunai pada hari yang sama
> - Pembelian bahan dibayar saat pembelian (tidak ada kredit)
> - Jika biaya lain ditambahkan, tentukan apakah masuk profit dan/atau arus kas

---

## L. Metrik Evaluasi

### L.1 Service Level
$$SL = \frac{\sum_{t=1}^T S_t}{\sum_{t=1}^T D_t} \times 100\%$$

### L.2 Total Profit Periode
$$\text{TotalProfit} = \sum_{t=1}^T \text{OperatingProfit}_t$$

### L.3 Profit Rata-rata Harian
$$\text{AvgDailyProfit} = \frac{\text{TotalProfit}}{T}$$

### L.4 Hari Kekurangan Kapasitas/Stok
$$\text{ShortageDays} = \sum_{t=1}^T \mathbb{1}(Q_t < D_t)$$

### L.5 Saldo Kas Akhir
$$\text{FinalCash} = \text{Cash}_{T+1}$$

---

## M. Urutan Perhitungan Harian (Wajib Dikelola)

Untuk setiap hari $t = 1$ to $T$:

1. **Baca permintaan skenario:** $D_t = D_{obs,t} \times M_t$
2. **Hitung batas produksi bahan:** $\text{AvailProdMat}_t = I_t / a$
3. **Hitung produksi:** $Q_t = \min(D_t, K, \text{AvailProdMat}_t)$
4. **Hitung penjualan:** $S_t = \min(D_t, Q_t)$
5. **Hitung pemakaian bahan:** $U_t = a \times Q_t$
6. **Hitung ROP:** $\text{ROP} = \text{AvgDailyUsage} \times L + SS$
7. **Hitung pembelian:** $B_t = \max(0, I_{\text{target}} - I_t)$ jika $I_t \le \text{ROP}$ else $0$
8. **Update persediaan:** $I_{t+1} = I_t + B_t - U_t$
9. **Hitung pendapatan:** $R_t = S_t \times P_t$
10. **Hitung biaya variabel:** $VC_t = U_t \times C_{u,t}$
11. **Hitung total biaya:** $TC_t = VC_t + F$
12. **Hitung profit:** $\text{Profit}_t = R_t - TC_t$
13. **Update kas:** $\text{Cash}_{t+1} = \text{Cash}_t + R_t - B_t \times C_{u,t} - F$

> **Konsistensi:** Urutan di atas **harus** sama untuk semua skenario. Jika urutan diubah, dokumentasikan secara eksplisit.

---

## N. Inisialisasi

| Variabel | Nilai Awal |
|----------|------------|
| $I_1$ | $I_0$ (parameter) |
| $\text{Cash}_1$ | $\text{Cash}_0$ (parameter, default 0) |
| $\text{AvgDailyUsage}$ | Rata-rata $U_t$ dari baseline historis atau dihitung iteratif |

---

## O. Validasi Persamaan (Unit Test)

Setiap implementasi **wajib** lulus tes otomatis:

1. $R_t = S_t \times P_t$
2. $U_t = Q_t \times a$
3. $I_{t+1} = I_t + B_t - U_t$
4. $\text{Profit}_t = R_t - (VC_t + F)$
5. $\text{Cash}_{t+1} = \text{Cash}_t + R_t - B_t \times C_{u,t} - F$
6. $I_t \ge 0 \quad \forall t$
7. $Q_t \le K \quad \forall t$
8. $S_t \le D_t \quad \forall t$
9. $S_t \le Q_t \quad \forall t$
10. $Q_t \le I_t / a \quad \forall t$