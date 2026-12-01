# Causal Loop Diagram (CLD) & Stock and Flow Diagram (SFD) - BeverageBiz Analytics

---

## 1. Causal Loop Diagram (CLD)

### Loop R1 — Penguatan Kemampuan Pemenuhan Permintaan (Reinforcing)
```
Permintaan ↑
    → Penjualan ↑
        → Pendapatan ↑
            → Kas ↑
                → Kemampuan Membeli Bahan ↑
                    → Ketersediaan Bahan ↑
                        → Kemampuan Memenuhi Permintaan ↑
                            → (kembali ke) Permintaan ↑
```
**Polaritas:** Semua panah positif (+). Total loop: **Reinforcing (R)**.

### Loop B1 — Pembatas Persediaan (Balancing)
```
Penjualan/Produksi ↑
    → Pemakaian Bahan ↑
        → Persediaan ↓
            → Produksi yang Dapat Dilakukan ↓
                → Penjualan yang Dapat Dipenuhi ↓
                    → (menghambat) Penjualan/Produksi ↑
```
**Polaritas:** 
- Penjualan → Pemakaian: +
- Pemakaian → Persediaan: -
- Persediaan → Produksi: +
- Produksi → Penjualan: +
- Total: (-) × (+) × (+) × (+) = **Balancing (B)**

### Loop B2 — Tekanan Biaya (Balancing)
```
Biaya Bahan Baku ↑
    → Biaya Produksi ↑
        → Total Biaya ↑
            → Profit ↓
                → (tekanan pada) Kas ↓
                    → Kemampuan Membeli Bahan ↓
                        → (tidak langsung memengaruhi biaya bahan, tapi kapasitas beli)
```
**Polaritas:** 
- Biaya bahan → Biaya produksi: +
- Biaya produksi → Total biaya: +
- Total biaya → Profit: -
- Profit → Kas: +
- Kas → Kemampuan beli: +
- Kemampuan beli → Ketersediaan bahan: +
- Ketersediaan bahan → Produksi: +
- Produksi → Penjualan: +
- Penjualan → Pendapatan: +
- Pendapatan → Profit: +
- **Loop utuh kompleks** - periksa polaritas total saat diimplementasikan.

---

### Variabel CLD Lengkap

| Variabel | Tipe | Deskripsi |
|----------|------|-----------|
| Demand | Auxiliary | Permintaan harian (skenario) |
| Sales | Auxiliary | Penjualas terealisasi (min demand, production) |
| Production | Auxiliary | Unit yang diproduksi |
| Revenue | Auxiliary | Pendapatan harian |
| Cash | Stock | Saldo kas |
| MaterialPurchaseCapability | Auxiliary | Kemampuan beli bahan (fungsi kas) |
| MaterialPurchases | Flow | Pembelian bahan baku |
| RawMaterialInventory | Stock | Persediaan bahan baku |
| MaterialUsage | Flow | Pemakaian bahan baku |
| ProductionCapacity | Auxiliary | Kapasitas produksi (batas) |
| MaterialPerUnit | Parameter | Kebutuhan bahan per unit kopi |
| MaterialCost | Parameter | Biaya bahan per unit |
| VariableCost | Auxiliary | Biaya variabel harian |
| FixedCost | Parameter | Biaya tetap harian |
| TotalCost | Auxiliary | Total biaya operasional |
| Profit | Auxiliary | Profit operasional harian |
| ServiceLevel | Auxiliary | Tingkat pemenuhan permintaan |
| ReorderPoint | Auxiliary | Titik pesan ulang |
| SafetyStock | Parameter | Stok pengaman |
| LeadTime | Parameter | Waktu tunggu pemasok |
| TargetInventory | Parameter | Target persediaan |

---

## 2. Stock and Flow Diagram (SFD)

### Stock (Level)
```
┌─────────────────────────┐
│   RawMaterialInventory  │  ← Stock utama: Persediaan bahan baku (unit bahan)
└───────────┬─────────────┘
            │ MaterialUsage (keluar)
            ▼
      ┌───────────┐
      │ Material  │
      │ Purchases │  ← Flow masuk
      └───────────┘

┌─────────────────────────┐
│      CashBalance        │  ← Stock utama: Saldo kas (USD)
└───────────┬─────────────┘
            │ PurchaseCashOutflow (keluar)
            │ FixedCostCashOutflow (keluar)
            ▼
      ┌───────────┐
      │ SalesCash │
      │  Inflow   │  ← Flow masuk
      └───────────┘
```

### Flow (Rate)
| Flow | Arah | Rumus | Satuan |
|------|------|-------|--------|
| MaterialPurchases | → RawMaterialInventory | $B_t$ | unit bahan/hari |
| MaterialUsage | RawMaterialInventory → | $U_t = a \times Q_t$ | unit bahan/hari |
| SalesCashInflow | → CashBalance | $R_t = S_t \times P_t$ | USD/hari |
| PurchaseCashOutflow | CashBalance → | $B_t \times C_{u,t}$ | USD/hari |
| FixedCostCashOutflow | CashBalance → | $F$ | USD/hari |

### Auxiliary (Converter)
| Auxiliary | Rumus | Satuan |
|-----------|-------|--------|
| Demand ($D_t$) | $D_{obs,t} \times M_t$ | unit kopi/hari |
| AvailableProductionByMaterial | $I_t / a$ | unit kopi/hari |
| Production ($Q_t$) | $\min(D_t, K, I_t/a)$ | unit kopi/hari |
| Sales ($S_t$) | $\min(D_t, Q_t)$ | unit kopi/hari |
| SellingPrice ($P_t$) | $P_{obs,t}$ atau skenario | USD/unit |
| Revenue ($R_t$) | $S_t \times P_t$ | USD/hari |
| VariableMaterialCost ($VC_t$) | $U_t \times C_{u,t}$ | USD/hari |
| TotalOperatingCost ($TC_t$) | $VC_t + F$ | USD/hari |
| OperatingProfit ($Profit_t$) | $R_t - TC_t$ | USD/hari |
| AverageDailyMaterialUsage | Moving average $U_t$ | unit bahan/hari |
| ReorderPoint (ROP) | $AvgDailyUsage \times L + SS$ | unit bahan |
| MaterialPurchases ($B_t$) | If $I_t \le ROP$: $I_{target} - I_t$ else 0 | unit bahan/hari |
| ServiceLevel | $\sum S_t / \sum D_t$ | % |

### Parameter (Constant)
| Parameter | Simbol | Satuan | Status |
|-----------|--------|--------|--------|
| Material per unit | $a$ | unit bahan/unit kopi | Asumsi |
| Material unit cost | $C_u$ | USD/unit bahan | Asumsi |
| Production capacity | $K$ | unit kopi/hari | Asumsi |
| Fixed operating cost | $F$ | USD/hari | Asumsi |
| Lead time | $L$ | hari | Referensi/Asumsi |
| Safety stock | $SS$ | unit bahan | Kebijakan |
| Target inventory | $I_{target}$ | unit bahan | Kebijakan |
| Initial inventory | $I_0$ | unit bahan | Asumsi |
| Initial cash | $Cash_0$ | USD | Asumsi |
| Demand factor | $M_t$ | rasio | Skenario |
| Cost factor | $M_c$ | rasio | Skenario |

---

## 3. Diagram Visual (Mermaid)

### CLD
```mermaid
graph TD
    D[Permintaan] -->|+| S[Penjualan]
    S -->|+| R[Pendapatan]
    R -->|+| C[Kas]
    C -->|+| MPC[Kemampuan Beli Bahan]
    MPC -->|+| MP[Pembelian Bahan]
    MP -->|+| I[Persediaan Bahan]
    I -->|+| AP[Produksi Tersedia]
    AP -->|+| Q[Produksi]
    Q -->|+| S
    
    Q -->|+| MU[Pemakaian Bahan]
    MU -->|-| I
    
    MC[Biaya Bahan] -->|+| VC[Biaya Variabel]
    VC -->|+| TC[Total Biaya]
    TC -->|-| P[Profit]
    P -->|+| C
    
    classDef reinforcing fill:#ffebee,stroke:#c62828;
    classDef balancing fill:#e3f2fd,stroke:#1565c0;
    class R1 reinforcing;
    class B1,B2 balancing;
```

### SFD
```mermaid
graph LR
    subgraph Stock["Stock (Level)"]
        I[(RawMaterialInventory<br/>unit bahan)]
        C[(CashBalance<br/>USD)]
    end
    
    subgraph Flow["Flow (Rate)"]
        MP[MaterialPurchases<br/>unit bahan/hari]
        MU[MaterialUsage<br/>unit bahan/hari]
        SCI[SalesCashInflow<br/>USD/hari]
        PCO[PurchaseCashOutflow<br/>USD/hari]
        FCO[FixedCostCashOutflow<br/>USD/hari]
    end
    
    subgraph Aux["Auxiliary (Converter)"]
        D[Demand]
        AP[AvailableProdByMaterial]
        Q[Production]
        S[Sales]
        P[SellingPrice]
        R[Revenue]
        VC[VariableCost]
        TC[TotalCost]
        OP[OperatingProfit]
        ADU[AvgDailyUsage]
        ROP[ReorderPoint]
        BP[BuyPolicy]
    end
    
    MP --> I
    I --> MU
    I --> ADU
    ADU --> ROP
    ROP --> BP
    BP --> MP
    D --> Q
    AP --> Q
    K[Capacity] --> Q
    Q --> S
    D --> S
    S --> R
    P --> R
    Q --> MU
    a[MaterialPerUnit] --> MU
    a --> AP
    Mu[MaterialCost] --> VC
    MU --> VC
    F[FixedCost] --> TC
    VC --> TC
    R --> OP
    TC --> OP
    R --> SCI
    MP --> PCO
    Mu --> PCO
    F --> FCO
    SCI --> C
    PCO --> C
    FCO --> C
    
    classDef stock fill:#fff3e0,stroke:#ef6c00;
    classDef flow fill:#e8f5e9,stroke:#2e7d32;
    classDef aux fill:#f3e5f5,stroke:#7b1fa2;
    class I,C stock;
    class MP,MU,SCI,PCO,FCO flow;
    class D,AP,Q,S,P,R,VC,TC,OP,ADU,ROP,BP aux;
```

---

## 4. Validasi Polaritas (Checklist)

- [ ] Setiap panah CLD memiliki label polaritas (+ atau -)
- [ ] Loop R1: Jumlah polaritas negatif = genap (Reinforcing)
- [ ] Loop B1: Jumlah polaritas negatif = ganjil (Balancing)
- [ ] Loop B2: Diverifikasi polaritas total
- [ ] SFD: Setiap flow memiliki arah yang jelas (masuk/keluar stock)
- [ ] SFD: Stock tidak memiliki flow keluar tanpa batas (conservation)
- [ ] Semua auxiliary terhubung ke stock atau flow
- [ ] Parameter tidak memiliki incoming arrow (hanya outgoing)

---

## 5. Catatan Implementasi

1. **Lead Time:** Versi 1 mengasumsikan instant replenishment ($B_t$ tersedia hari yang sama). Dokumentasikan eksplisit.
2. **Harga:** Baseline menggunakan $P_{obs,t}$ dari data. Skenario harga terpisah dari skenario permintaan/biaya.
3. **Double Counting:** Profit pakai $VC_t$ (bahan dikonsumsi), Kas pakai $B_t \times C_u$ (pembelian dibayar). Jangan campur.
4. **Service Level:** Dihitung akhir simulasi sebagai $\sum S_t / \sum D_t$. Bukan rata-rata harian.
5. **Cash Initial:** Default 0, tapi bisa di-set parameter untuk analisis sensitivitas.