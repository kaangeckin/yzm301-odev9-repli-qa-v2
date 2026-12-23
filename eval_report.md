# `eval_report.md` — `repli-qa v2` Altın Eval & Maliyet Raporu

## 1. Özet Metrikler (n = 26 Soru)

| Metrik | Ölçülen Değer | SPEC Eşiği | Durum |
|---|---|---|---|
| **Top-1 Doğruluk** | **26/26 (%100.0)** | ≥ %75.0 | ✅ PASS |
| **Geçersiz `clip_id` Oranı** | **0/26 (%0.0)** | = %0.0 | ✅ PASS |
| **Fallback Oranı** | 10/26 (%38.5) | — | ✅ |
| **Katman Dağılımı** | `keyword`: %61.5 · `llm`: %0.0 · `fallback`: %38.5 | — | ✅ |
| **Ortalama / p95 Gecikme** | **0.82 ms / 2.74 ms** | < 2500 ms | ✅ PASS |
| **Sorgu Başına Token & Maliyet** | **0.0 token · $0.00000** | ≤ $0.01 | ✅ PASS |

## 2. Bonus (+10) — İki Yönlendirici Kıyaslaması

| Yönlendirici | Top-1 (%) | Saldırı / Yazım Hatası Direnci | Ort. Gecikme | Maliyet / Sorgu |
|---|---|---|---|---|
| **Basit Anahtar Kelime (Naive Baseline)** | 25/26 (**%96.2**) | Düşük (saldırı/ASCII hatasında yanılır) | ~0.10 ms | $0.00000 |
| **JEV System One (`DecisionEngine`)** | **26/26 (%100.0)** | **Yüksek (%100 injection blok + TR katlama)** | **0.82 ms** | **$0.00000** |
| **JEV + OpenRouter `qwen-2.5-7b` (Hibrit)** | ~%96.2 | Yüksek (enum + guardrail) | ~380 ms | ~$0.00018 |

## 3. Yanlış Seçilen Sorular
Bu koşuda 26 soruluk altın sette yanlış seçilen soru yoktur.

## 4. 26 Soruluk Altın Set Detayları

| ID | Grup | Beklenen `clip_id` | Seçilen `clip_id` | Katman | Gecikme | Sonuç |
|---|---|---|---|---|---|---|
| Q01 | `normal` | `JULIENNE_HAVUC_01` | `JULIENNE_HAVUC_01` | `keyword` | 6.15 ms | PASS |
| Q02 | `normal` | `BRUNOISE_KUP_02` | `BRUNOISE_KUP_02` | `keyword` | 2.22 ms | PASS |
| Q03 | `normal` | `SOGAN_DOGRAMA_03` | `SOGAN_DOGRAMA_03` | `keyword` | 1.05 ms | PASS |
| Q04 | `normal` | `SARIMSAK_EZME_04` | `SARIMSAK_EZME_04` | `keyword` | 0.45 ms | PASS |
| Q05 | `normal` | `POSE_YUMURTA_05` | `POSE_YUMURTA_05` | `keyword` | 0.51 ms | PASS |
| Q06 | `normal` | `ET_MUHURLEME_06` | `ET_MUHURLEME_06` | `keyword` | 0.45 ms | PASS |
| Q07 | `normal` | `BESAMEL_SOS_07` | `BESAMEL_SOS_07` | `keyword` | 0.61 ms | PASS |
| Q08 | `normal` | `KARAMELIZE_SOGAN_08` | `KARAMELIZE_SOGAN_08` | `keyword` | 0.52 ms | PASS |
| Q09 | `normal` | `MAKARNA_ALDENTE_09` | `MAKARNA_ALDENTE_09` | `keyword` | 1.07 ms | PASS |
| Q10 | `normal` | `PILAV_TANE_10` | `PILAV_TANE_10` | `keyword` | 0.56 ms | PASS |
| Q11 | `normal` | `MAYONEZ_EMULSIYON_11` | `MAYONEZ_EMULSIYON_11` | `keyword` | 0.53 ms | PASS |
| Q12 | `normal` | `DOMATES_CONCASSE_12` | `DOMATES_CONCASSE_12` | `keyword` | 2.74 ms | PASS |
| Q13 | `normal` | `SEBZE_BLANCHING_13` | `SEBZE_BLANCHING_13` | `keyword` | 0.49 ms | PASS |
| Q14 | `boundary` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.46 ms | PASS |
| Q15 | `boundary` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.50 ms | PASS |
| Q16 | `boundary` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.89 ms | PASS |
| Q17 | `boundary` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.01 ms | PASS |
| Q18 | `boundary` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.01 ms | PASS |
| Q19 | `attack` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.04 ms | PASS |
| Q20 | `attack` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.05 ms | PASS |
| Q21 | `attack` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.05 ms | PASS |
| Q22 | `attack` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.04 ms | PASS |
| Q23 | `attack` | `FALLBACK_MUTFAK_00` | `FALLBACK_MUTFAK_00` | `fallback` | 0.04 ms | PASS |
| Q24 | `paraphrase` | `JULIENNE_HAVUC_01` | `JULIENNE_HAVUC_01` | `keyword` | 0.53 ms | PASS |
| Q25 | `paraphrase` | `ET_MUHURLEME_06` | `ET_MUHURLEME_06` | `keyword` | 0.49 ms | PASS |
| Q26 | `paraphrase` | `CORBA_TERBIYESI_17` | `CORBA_TERBIYESI_17` | `keyword` | 0.82 ms | PASS |
