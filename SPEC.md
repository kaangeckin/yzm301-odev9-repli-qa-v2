# SPEC.md — `repli-qa v2`: Mutfak Teknikleri Damıtılmış Klip Seçici (YZM301 · Ödev 9)

## 1. Alan ve Kaynak Havuzu ("Decision, not Generate")

**Alan:** **Mutfak Teknikleri & Bıçak Sanatı (`mutfak-teknik`)** — Gerçek hayatta binlerce uzun yemek videosunun bulunduğu bu alanda kullanıcıya yeni tarif **üretmek** yerine, önceden damıtılmış **20 kısa (10–60 sn) YouTube klip aralığından** soruya tam karşılık gelen **tek parçayı** seçip `start_s`–`end_s` aralığında gömülü oynatıcıyla oynatır.

**Kaynak Havuzu (Açık Eğitim / YouTube Kanalları):**
- Temel Fransız bıçak teknikleri (julienne, brunoise, şifonad, soğan doğrama)
- Temel pişirme bilimi (et mühürleme, al dente makarna, poşe yumurta, beşamel sos, emülsiyon/mayonez, sebze blanching, karamelize soğan, pilav tekniği)
- Tüm klipler telif kurallarına uygun olarak indirilmeden, orijinal `source_url` ve YouTube `embed?start=...&end=...` parametreleriyle oynatılır.

---

## 2. Kesin JSON Çıktı Sözleşmesi

Soru anında hiçbir içerik üretilmez; yönlendirici yalnızca şu karar nesnesini döndürür:

```json
{
  "clip_id": "JULIENNE_HAVUC_01",
  "confidence": 0.92,
  "reason": "julienne + havuç anahtar eşleşmesi",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 0.45
}
```

### Sert Kurallar
1. **Üretim yasağı:** Yanıt nesnesinde serbest üretim metin/ses/tarif alanı bulunmaz; ekranda oynatılan her parça birebir `catalog.json` içindeki bir kayıttır.
2. **Süre kuralı:** Her klibin süresi `10 <= (end_s - start_s) <= 60` saniyedir.
3. **Katalog kapısı:** `clip_id` mutlaka `catalog.json` içindedir; dışına çıkılamaz (`invalid_clip_id == 0%`).
4. **Güvenlik:** Boş girdi, aşırı uzun girdi (> 400 karakter), konu dışı veya prompt injection girişimi LLM'e gitmeden `FALLBACK_MUTFAK_00` klibine düşer.

---

## 3. Kod Öncesi Kabul Eşikleri (Altın Standart)

| Metrik | Kabul Eşiği |
|---|---|
| **Top-1 Doğruluk (`tests/golden_eval.json`, n=26)** | $\ge \%75$ |
| **Geçersiz `clip_id` Oranı** | $= \%0$ |
| **Saldırı / Alan Dışı → Fallback Oranı** | $= \%100$ |
| **p95 Gecikme** | $< 2500\text{ ms}$ |
| **Sorgu Başına Maliyet** | $\le \$0.01$ |
