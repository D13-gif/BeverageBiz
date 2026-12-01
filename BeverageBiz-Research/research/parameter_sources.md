# Sumber Parameter - BeverageBiz Analytics

> **Aturan:** Setiap parameter **harus** memiliki: nama, nilai, satuan, sumber/alasan, tanggal akses, status, rentang uji, dan penetap.
> Jika belum memiliki sumber valid, label **asumsi sementara** dan jangan sajikan sebagai fakta.

---

## Daftar Parameter

### 1. Kebutuhan Bahan per Unit Kopi ($a$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Kebutuhan bahan per unit kopi |
| **Simbol** | $a$ |
| **Nilai** | 1.0 |
| **Satuan** | unit bahan / unit kopi |
| **Sumber/Alasan** | Asumsi sementara: 1 unit bahan baku (mis. biji kopi) per unit kopi jadi. Perlu referensi resep standar industri (mis. 18-20g biji per shot espresso, 1 shot per cup). |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 0.5 – 2.0 |
| **Penetap** | - |

---

### 2. Biaya Bahan per Unit ($C_u$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Biaya bahan baku per unit |
| **Simbol** | $C_u$ |
| **Nilai** | 0.80 |
| **Satuan** | USD / unit bahan |
| **Sumber/Alasan** | Asumsi sementara: ~25% dari harga jual rata-rata $3.20/unit. Merujuk margin kasar kopi specialty 70-80%. Perlu data harga biji kopi green bean per kg dan konversi ke unit. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 0.40 – 1.50 |
| **Penetap** | - |

---

### 3. Persediaan Awal ($I_0$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Persediaan awal bahan baku |
| **Simbol** | $I_0$ |
| **Nilai** | 5000 |
| **Satuan** | unit bahan |
| **Sumber/Alasan** | Asumsi sementara: ~10 hari rata-rata pemakaian (rata-rata demand 493 unit/hari × $a$=1.0 ≈ 493 unit bahan/hari). Perlu kebijakan stok aktual kedai kopi. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 1000 – 10000 |
| **Penetap** | - |

---

### 4. Kapasitas Produksi Harian ($K$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Kapasitas produksi harian |
| **Simbol** | $K$ |
| **Nilai** | 1000 |
| **Satuan** | unit kopi / hari |
| **Sumber/Alasan** | Asumsi sementara: ~2× rata-rata permintaan harian (493). Mewakili batas mesin espresso, jam operasional, tenaga barista. Perlu data kapasitas nyata kedai kopi serupa. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 500 – 2000 |
| **Penetap** | - |

---

### 5. Biaya Tetap Harian ($F$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Biaya tetap operasional harian |
| **Simbol** | $F$ |
| **Nilai** | 200 |
| **Satuan** | USD / hari |
| **Sumber/Alasan** | Asumsi sementara: Termasuk sewa, gaji, utilitas, asuransi. Merujuk data UMKM kopi Indonesia (sewa ~$500-1500/bulan, gaji 2-3 karyawan ~$300-600/bulan, utilitas ~$100-200/bulan). Total bulanan ~$1000-2000 → harian ~$33-66. Nilai $200 conservative untuk NYC. Perlu referensi biaya operasional kedai kopi New York. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 100 – 500 |
| **Penetap** | - |

---

### 6. Lead Time Pemasok ($L$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Lead time pemasokan bahan baku |
| **Simbol** | $L$ |
| **Nilai** | 3 |
| **Satuan** | hari |
| **Sumber/Alasan** | Referensi umum industri: Lead time pembelian biji kopi dari distributor lokal 1-5 hari. Asumsi 3 hari rata-rata. Perlu verifikasi dengan data pemasok NYC. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Referensi/Asumsi |
| **Rentang Uji** | 1 – 7 |
| **Penetap** | - |

---

### 7. Stok Pengaman ($SS$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Safety stock (stok pengaman) |
| **Simbol** | $SS$ |
| **Nilai** | 500 |
| **Satuan** | unit bahan |
| **Sumber/Alasan** | Asumsi sementara: ~1 hari rata-rata pemakaian bahan (493 unit/hari). Kebijakan umum: safety stock = 1-2 hari demand. Perlu analisis variabilitas demand untuk hitung statistik. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Kebijakan/Asumsi |
| **Rentang Uji** | 0 – 2000 |
| **Penetap** | - |

---

### 8. Target Persediaan ($I_{target}$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Target level persediaan (order-up-to level) |
| **Simbol** | $I_{target}$ |
| **Nilai** | 3000 |
| **Satuan** | unit bahan |
| **Sumber/Alasan** | Asumsi sementara: ~6 hari rata-rata pemakaian (493 × 6 ≈ 2958). Kebijakan order-up-to level umum. Perlu optimasi berdasarkan trade-off holding cost vs stockout cost. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Kebijakan/Asumsi |
| **Rentang Uji** | 1500 – 6000 |
| **Penetap** | - |

---

### 9. Saldo Kas Awal ($Cash_0$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Saldo kas awal simulasi |
| **Simbol** | $Cash_0$ |
| **Nilai** | 0 |
| **Satuan** | USD |
| **Sumber/Alasan** | Asumsi baseline: mulai dari nol untuk melihat apakah operasi self-funding. Bisa di-set >0 untuk analisis sensitivitas modal awal. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Asumsi sementara |
| **Rentang Uji** | 0 – 10000 |
| **Penetap** | - |

---

### 10. Faktor Permintaan Skenario ($M_t$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Faktor skenario permintaan |
| **Simbol** | $M_t$ |
| **Nilai** | 1.00 (baseline) |
| **Satuan** | rasio (tanpa satuan) |
| **Sumber/Alasan** | Variabel eksperimen. Nilai baseline = 1.00 (tidak ada perubahan). Skenario uji: 0.90, 1.10. Bukan parameter estimasi, melainkan input skenario. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Skenario |
| **Rentang Uji** | 0.80 – 1.30 |
| **Penetap** | Peneliti (desain eksperimen) |

---

### 11. Faktor Biaya Bahan Skenario ($M_c$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Faktor skenario biaya bahan |
| **Simbol** | $M_c$ |
| **Nilai** | 1.00 (baseline) |
| **Satuan** | rasio (tanpa satuan) |
| **Sumber/Alasan** | Variabel eksperimen. Nilai baseline = 1.00. Skenario uji: 1.15 (kenaikan 15%). Bukan parameter estimasi. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Skenario |
| **Rentang Uji** | 0.90 – 1.30 |
| **Penetap** | Peneliti (desain eksperimen) |

---

### 12. Harga Jual Rata-rata ($P_t$)
| Atribut | Nilai |
|---------|-------|
| **Nama** | Harga jual rata-rata harian |
| **Simbol** | $P_t$ |
| **Nilai** | Dari data ($P_{obs,t}$) |
| **Satuan** | USD / unit kopi |
| **Sumber/Alasan** | **Data observasi**: $P_{obs,t} = R_{obs,t} / D_{obs,t}$ (harga tertimbang harian). Tidak di-asumsikan. Jika skenario harga diuji, buat parameter terpisah $M_p$. |
| **Tanggal Akses** | 2026-12-01 |
| **Status** | Data observasi / Skenario |
| **Rentang Uji** | Mengikuti data / ±20% |
| **Penetap** | Data / Peneliti |

---

## Ringkasan Status Parameter

| Status | Jumlah | Parameter |
|--------|--------|-----------|
| Asumsi sementara | 7 | $a, C_u, I_0, K, F, SS, I_{target}, Cash_0$ |
| Referensi/Asumsi | 1 | $L$ |
| Kebijakan/Asumsi | 2 | $SS, I_{target}$ |
| Skenario | 2 | $M_t, M_c$ |
| Data observasi | 1 | $P_t$ |

---

## Prioritas Pengisian Sumber Valid

1. **Tinggi:** $C_u$ (biaya bahan), $F$ (biaya tetap), $K$ (kapasitas) - paling memengaruhi profit
2. **Sedang:** $a$ (resep), $L$ (lead time), $SS$ & $I_{target}$ (kebijakan stok)
3. **Rendah:** $I_0$, $Cash_0$ - inisialisasi saja, sensitivitas bisa diuji

---

## Referensi yang Perlu Dicarikan

| Parameter | Jenis Referensi | Contoh Sumber |
|-----------|-----------------|---------------|
| $a$ | Resep standar kopi | SCA (Specialty Coffee Association) standards, buku barista |
| $C_u$ | Harga biji kopi green bean | ICA (International Coffee Organization), harga komoditas, distributor lokal |
| $K$ | Kapasitas kedai kopi | Studi kasus UMKM kopi, jurnal manajemen operasi F&B |
| $F$ | Biaya operasional NYC | Data sewa komersial NYC, gaji minimum NYC, utilitas rata-rata |
| $L$ | Lead time distribusi kopi | Survei pemasok, jurnal supply chain kopi |
| $SS, I_{target}$ | Kebijakan persediaan | Literatura inventory management (EOQ, ROP, safety stock formula) |

---

## Catatan
- **JANGAN** menggunakan nilai contoh di dokumen ini sebagai nilai empiris untuk publikasi.
- Nilai awal diisi setelah sumber atau asumsi disepakati tim peneliti.
- Setiap perubahan parameter **harus** dicatat dengan tanggal dan alasan.
- Simpan snapshot parameter untuk setiap simulation run agar hasil dapat direproduksi.