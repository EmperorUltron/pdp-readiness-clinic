# Retrieval evaluation

24 section queries, 41 gold articles, corpus of 225 articles.

| Variant | recall@3 | hit@3 | recall@5 | hit@5 | recall@8 | hit@8 | MRR |
|---|---|---|---|---|---|---|---|
| stem off, elucidation off | 0.42 | 0.54 | 0.51 | 0.67 | 0.53 | 0.67 | 0.44 |
| stem off, elucidation on | 0.39 | 0.54 | 0.52 | 0.67 | 0.54 | 0.71 | 0.47 |
| stem on, elucidation off | 0.49 | 0.67 | 0.50 | 0.71 | 0.57 | 0.75 | 0.59 |
| stem on, elucidation on | 0.44 | 0.67 | 0.54 | 0.75 | 0.61 | 0.79 | 0.58 |
| stem on, elucidation on, **+ glossary** | 0.76 | 0.92 | 0.83 | 0.96 | 0.97 | 1.00 | 0.75 |
| held-out queries, no glossary | 0.26 | 0.42 | 0.38 | 0.54 | 0.50 | 0.67 | 0.43 |
| held-out queries, **+ glossary** | 0.52 | 0.62 | 0.67 | 0.79 | 0.73 | 0.79 | 0.54 |

## Remaining misses at k=5 (stem + elucidation + glossary, main queries)

- `notice.hapus` missed [84, 85]; got [79, 86, 87, 82, 89]
- `notice.tarik` missed [37]; got [90, 91, 92, 95, 83]
- `consent.bukti` missed [34]; got [36, 40, 98, 72, 35]
- `vendor.perjanjian` missed [13]; got [15, 14, 16, 144, 139]
- `vendor.kewajiban` missed [141]; got [139, 15, 13, 29, 16]
- `breach.dokumentasi` missed [116]; got [117, 9, 115, 36, 119]
- `security.ppdp` missed [142, 144]; got [143, 146, 145, 136, 44]
