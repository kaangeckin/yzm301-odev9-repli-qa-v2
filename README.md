# `repli-qa v2` — Mutfak Teknikleri: Üretme, Seç! ("Decision, not Generate")

> **YZM301 · Ödev 9 (100 Puan + 10 Bonus)**
> Soru anında hiçbir metin, ses veya video **üretmez**; önceden damıtılmış **20 kısa (10–60 sn) YouTube klip aralığından** soruya en uygun tek parçayı seçip tam `start_s`–`end_s` aralığında oynatır.

---

## Kurulum ve Çalıştırma (3 Komut)

```bash
python -m unittest discover -s tests -v
python eval/run_eval.py
python server.py
```

- **Canlı Yerel Uygulama:** http://127.0.0.1:8099 *(Ayrıca `public/` klasörü sıfır backend bağımlılığıyla doğrudan GitHub Pages'te yayınlanabilir.)*

---

## Kataloğu Nasıl Damıttık? (Distillation)

Mutfak teknikleri alanındaki uzun eğitim videolarından (10–25 dakikalık temel bıçak ve pişirme videoları) yalnızca tek bir tekniği doğrudan gösteren 30–55 saniyelik çekirdek bölümleri ayıkladık. Önce otomatik transkript çıkarımıyla anahtar terimlerin geçtiği zaman damgaları bulundu, ardından 20 klibin tamamının `start_s` ve `end_s` sınırları (10–60 sn kuralına uygunluk), başlıkları, etiketleri ve orijinal YouTube kaynak URL'leri elle doğrulanarak `catalog.json` dosyasına işlendi. Hiçbir video indirilmedi; tüm oynatmalar YouTube `embed?start=...&end=...` üzerinden çalışır.

---

## TDD ve Regresyon Disiplini

- **TDD (Sommerville 8.2):** Katalog dışı `clip_id` koruması, boş girdi LLM'e gitmeden fallback ve **üretim yasağı (no-generation)** testleri önce kırmızı test olarak `tests/test_decision.py` dosyasına yazılıp commit edildi; ardından `src/decision_engine.py` yazılarak tüm testler yeşile çevrildi (`git log` geçmişinde görülebilir).
- **Regresyon Kontrolü:** Her commit öncesinde `python -m unittest discover -s tests -v && python eval/run_eval.py` komutu çalıştırılarak tüm birim testlerinin ve 26 soruluk altın setin yeşil kaldığı doğrulandı.

---

## AI Ajan Beyanı

1. **Kullanılan araç:** Kodlama, test kurgusu ve dokümantasyon adımlarında **Antigravity (Gemini)** kodlama ajanı kullanıldı.
2. **Ajanın "bitti" dediği ama kontrolle yakalanan eksikler:** İlk taslakta argo / Türkçe karaktersiz yazımlar (`"julien havuc"`, `"et muhurleme"`, `"corba terbiyesi"`) için etiket eksikliği olduğu `python eval/run_eval.py` komutuyla fark edilip `catalog.json` etiketleri ve Türkçe-ASCII normalleştirici genişletildi.
3. **Test bütünlüğü:** Testler gevşetilmeden, özellikle üretim yasağı testi (`test_no_generation_only_catalog_records`) yanıt sözlüğünde serbest üretim alanına izin vermeyecek şekilde sıkı tutuldu.
