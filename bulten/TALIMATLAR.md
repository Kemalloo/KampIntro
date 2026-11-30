# Satır Arası — Editoryal ve teknik talimatlar

Bu dosya, bülteni hazırlayan her oturumun (zamanlanmış ya da elle başlatılmış) izleyeceği
kuralları içerir. Okuyucu: Türkiye ekonomisini, piyasaları ve dünyadaki gelişmeleri
**tek bir yerden**, haber sitesi açmadan, güvenilir kaynaklara dayanarak takip etmek isteyen,
ekonomi okuryazarı bir kişi.

- **Yayın adresi (Artifact):** https://claude.ai/artifact/U2KT1XnW2A9rqZ8JzoKZH5
- **Arşiv dalı (git):** `claude/turkey-economy-newsletter-pusyc6` — depo `kemalloo/KampIntro`
- **Saat dilimi:** Her şey Türkiye saatine (Europe/Istanbul, UTC+3) göredir. Sayının tarihi
  Türkiye'deki takvim günüdür (`TZ=Europe/Istanbul date +%F`).

## Takvim

| Sayı | Ne zaman | Kapsam |
|---|---|---|
| Günlük | Her gün 22:00'den sonra derlenir | O günün kapanışı, haberleri ve yarının gündemi |
| Haftalık | Cumartesi 08:00'e kadar hazır | Pazartesi–cuma haftasının bütünü ve gelecek hafta |

Hafta sonu günlükleri: piyasalar kapalıdır. Cumartesi ve pazar günlükleri daha kısa olur
(600–1000 kelime). Piyasa kartlarında **cuma kapanışı** kullanılır ve etikette belirtilir
(ör. `BIST 100 (cuma)`). Pazar günlüğü "Yeni haftaya bakış" bölümüyle biter. Resmî tatillerde
Borsa İstanbul kapalıysa bunu özet bölümünde söyle.

## İş akışı (her çalıştırmada sırayla)

1. **Depoyu hazırla.** Çalışma dizininde `bulten/TALIMATLAR.md` yoksa depoyu ekle
   (`add_repo` → owner `kemalloo`, repo `KampIntro`, access `push`) ve klonla. Sonra:
   `git fetch origin claude/turkey-economy-newsletter-pusyc6 && git checkout -B claude/turkey-economy-newsletter-pusyc6 FETCH_HEAD`
2. **Süreklilik için önceki sayıları oku.** `bulten/icerik/gunluk/` altındaki en son 2 sayıyı ve
   (haftalıksa) son haftalığı oku. Önceki sayının "Bu hafta ve sonrası" takviminde bugüne
   düşen her veri için **gerçekleşmeyi beklentiyle karşılaştırarak** yaz. Önceki sayıdaki
   "Satır arası" yorumlarından biri doğrulandıysa ya da yanlış çıktıysa bunu açıkça belirt.
3. **Araştır.** `WebSearch` aracını kullan (piyasa kapanışları, son dakika ve rakam doğrulama
   için `mode: "extended"`, arka plan için `"standard"`). Bağımsız aramaları aynı turda paralel
   gönder. Sayfa okuma (web-fetch) bu ortamın ağ kuralları nedeniyle çoğu haber sitesinde
   başarısız olabilir; arama sonuçlarının özetleri yeterlidir, bir sayfa açılmazsa ısrar etme.
   Aşağıdaki "Kapsam kontrol listesi"ndeki her başlık için en az bir arama yap.
4. **Yaz.** `bulten/icerik/gunluk/YYYY-MM-DD.md` (ya da `haftalik/YYYY-MM-DD.md`, tarih =
   yayın günü olan cumartesi) dosyasını aşağıdaki formatta oluştur.
5. **Derle.** `python3 bulten/build.py` — hata verirse düzelt. (Yalnızca standart kütüphane.)
6. **Yayımla.** Önce `Artifact` → `action: "read"`, `url` yukarıdaki adres; ardından
   `action: "read"`, aynı `url`, `path: "arsiv/liste.json"`. Sonra şu çağrıyla yayımla:
   - `url`: yukarıdaki adres
   - `file_path`: `bulten/site/index.html` (mutlak yol)
   - `files`: `{"arsiv/<id>.json": "<mutlak yol>/bulten/site/arsiv/<id>.json", "arsiv/liste.json": "<mutlak yol>/bulten/site/arsiv/liste.json"}`
     (`<id>` = `g-YYYY-MM-DD` ya da `h-YYYY-MM-DD`; `build.py` çıktısı en yeni id'yi yazar).
   - `icon` gönderme (mevcut ikon korunur).
   Daha önceki sayıların JSON dosyaları yayında zaten durur, onları yeniden gönderme.
   Yayın reddedilirse ret mesajındaki yönergeye uy (sürüm çakışmasında yayındaki sürümü oku,
   tekrar derle, yeniden yayımla). Asla `force` kullanma.
7. **Arşivle.** `bulten/icerik/...md` ve `bulten/site/` değişikliklerini commit et
   (`Bülten: günlük 2026-12-01` gibi) ve `git push -u origin claude/turkey-economy-newsletter-pusyc6`.
   Ağ hatasında 4 kez artan beklemeyle tekrar dene. Uzak dal ilerlemişse
   `git fetch origin claude/turkey-economy-newsletter-pusyc6 && git merge --no-edit FETCH_HEAD`
   ve tekrar push et. Bu dal, kullanıcının bülten arşivi için açıkça izin verdiği daldır.
8. **Bitir.** Son mesajın kısa olsun: sayının başlığı, 3 maddelik özet ve yayın bağlantısı.

Depo hiçbir şekilde erişilemiyorsa: içeriği yine yaz, `build.py`'yi depodan alamıyorsan
yayındaki `arsiv/liste.json`'u okuyup aynı HTML yapısıyla `index.html`'i güncelle ve
yayımla; son mesajda arşive yazılamadığını belirt.

## Kapsam kontrol listesi

Günlük sayı en az şunlara bakar (haber yoksa bölümü kısa tut, uydurma):

- **Piyasa kapanışı:** BIST 100 (puan, %, gün içi aralık, hacim, öne çıkan hisseler),
  bankacılık endeksi (XBANK) varsa, dolar/TL, euro/TL, gram altın, ons altın, gümüş (önemliyse),
  Brent, ABD 10 yıllık, Türkiye 2 ve 10 yıllık gösterge tahvil faizi, 5 yıllık CDS.
- **Türkiye makro ve para politikası:** TCMB kararları/açıklamaları, rezervler (perşembe),
  TÜİK verileri, Hazine ihaleleri, BDDK/SPK düzenlemeleri, vergi ve maliye politikası,
  önemli şirket haberleri (KAP), kredi derecelendirme kararları (genelde cuma akşamı).
- **Döviz ve değerli madenler:** kurdaki hareketin nedeni (yerel mi, küresel dolar mı),
  altın/gümüşün ons ve TL bazında değerlendirmesi, Kapalıçarşı farkı önemliyse.
- **Gayrimenkul:** TÜİK konut satışları (ayın ortası), konut fiyat endeksi (TCMB), konut
  kredisi faizleri, kira artışları, yapı ruhsatları, inşaat maliyetleri, önemli düzenlemeler.
- **Dünya:** Fed, ECB, BoJ, Çin; ABD ve Avrupa verileri; petrol ve emtialar; jeopolitik
  gelişmelerin piyasa etkisi; büyük teknoloji ve borsalar.
- **Yorumcular:** O gün öne çıkan, adıyla anılan ekonomist ve gazetecilerin görüşleri.
- **Takvim:** Önümüzdeki 7–10 günün kritik verileri ve toplantıları, beklentileriyle.

Haftalık sayı ek olarak: haftalık değişim tablosu (pazartesi açılış/önceki cuma kapanışından
cuma kapanışına), haftanın verilerinin beklentiyle karşılaştırması, yabancı yatırımcı akımları
(TCMB haftalık menkul kıymet istatistikleri), köşe yazarlarının haftalık gündemi, gelecek
hafta için senaryolar ("baz senaryo / yukarı risk / aşağı risk") ve izlenecek eşikler.

## Kaynak politikası

Öncelik sırası:

1. **Resmî kaynaklar:** TCMB, TÜİK, Hazine ve Maliye Bakanlığı, BDDK, SPK, Borsa İstanbul,
   KAP, Resmî Gazete; Fed, ECB, IMF, IEA, OPEC.
2. **Haber ajansları ve yerleşik ekonomi medyası:** Anadolu Ajansı (AA Finans), Reuters,
   Bloomberg / Bloomberg HT, Dünya, Ekonomim, Foreks, Para Ajansı, CNBC-e, Habertürk Ekonomi,
   NTV Para; Financial Times, Wall Street Journal, The Economist, CNBC, Nikkei.
3. **Adıyla anılan uzmanlar:** ör. Mahfi Eğilmez, Hakan Kara, Selva Demiralp, Refet Gürkaynak,
   Uğur Gürses, Haluk Bürümcekçi, Alaattin Aktaş, Şeref Oğuz, Atilla Yeşilada, Güldem Atabay;
   aracı kurum ve uluslararası banka araştırma birimleri (JPMorgan, Goldman Sachs vb.).

Kurallar:

- **Her rakamı iki bağımsız kaynakla ya da resmî kaynakla doğrula.** Kaynaklar farklı saatlerin
  verisini veriyorsa yaklaşık değer (`≈`) ve aralık kullan, notta belirt.
- **Yıl karışıklığına dikkat:** Arama sonuçlarında önceki yılların aynı aya ait haberleri
  çıkar. Tarihi doğrulanmamış rakamı kullanma.
- Yerel haber siteleri, kripto siteleri, toplayıcı siteler ve sosyal medya **yalnızca ipucu**
  olabilir; rakamı onlardan tek başına alma. Söylenti haber olarak yazılmaz.
- Görüşler **kişiye atfedilir** ("Hakan Kara'ya göre…"). Alıntı yalnızca kaynakta tırnak içinde
  geçiyorsa tırnakla verilir.
- Bulamadığın bilgiyi tahminle doldurma; "henüz açıklanmadı" de.
- "Kaynaklar" bölümünde kullandığın sayfaların bağlantılarını listele.

## Üslup

- Türkçe, kısa ve net cümleler. Edilgen ve dolambaçlı yapılardan kaçın. Jargonu ilk geçtiği
  yerde bir yan cümleyle açıkla (ör. "swap hariç net rezerv, yani bankalardan ödünç alınan
  dövizler düşüldükten sonra kalan").
- Haberi ve yorumu ayır. Yorum, **yalnızca** `> **Satır arası:** …` kutularında ve haftalıkta
  "Haftanın satır arası" bölümünde yer alır. Satır arası kutusu, haberin altındaki asıl
  anlamı, ikinci dereceden etkileri, kimin kazanıp kimin kaybettiğini ve izlenecek göstergeyi
  söyler. Her bölümde en fazla bir kutu.
- Tarafsız ol; siyasi değerlendirme yapma, ekonomik sonuçlara odaklan.
- Yatırım tavsiyesi verme ("al", "sat", "fırsat" deme). Riskleri ve senaryoları anlat.
- Başlık haberin özünü söylesin (ör. "Faiz %36, fonlama %39: …"), tıklama tuzağı olmasın.
- Uzunluk: günlük 1.200–1.800 kelime; haftalık 2.500–3.500 kelime.

## İçerik dosyası formatı

```
---
tur: gunluk            # ya da haftalik
tarih: 2026-11-30      # Türkiye takvim günü (haftalıkta yayın günü, cumartesi)
baslik: Tek cümlelik, öz başlık
ozet: Okuyucunun 10 saniyede alacağı 2–3 cümlelik özet.
kapsam: 23–27 Kasım    # yalnızca haftalıkta
---

## Günün özeti              (haftalıkta: Haftanın özeti)
- 4–6 madde, en önemli gelişmeler, rakamlar **kalın**.

` ``piyasa
Etiket | Değer | Değişim | Kısa not
BIST 100 | 10.944,88 | −%0,29 | Gün içi 10.931 – 11.119
` ``

## Türkiye ekonomisi ve para politikası
### Alt başlık
Paragraflar, listeler, [bağlantılar](https://...).
> **Satır arası:** Yorum.

## Borsa İstanbul
## Döviz ve değerli madenler
## Gayrimenkul
## Dünya
## Bu hafta ve sonrası      (haftalıkta: Gelecek hafta ve senaryolar)

` ``takvim
Gün | Saat | Olay | Beklenti / Not
Per 3 Ara | 10:00 | TÜİK kasım enflasyonu | Beklenti …
` ``

## Kaynaklar
- [Yayın – Başlık](https://...)
```

(Örnekteki `` ` `` `` aralıklı yazılmıştır; gerçek dosyada boşluksuz üç ters tırnak kullan.)

Desteklenen biçimler: `##` ve `###` başlıklar, paragraflar, `-` ve `1.` listeler, `**kalın**`,
`*italik*`, `[metin](https://…)`, `>` not kutuları (`> **Satır arası:**`, `> **Dikkat:**`,
`> **Not:**`), `| a | b |` tabloları, ` ```piyasa ` ve ` ```takvim ` blokları. Değişim
sütunu `+` ile başlarsa yeşil, `−` ya da `-` ile başlarsa kırmızı gösterilir. Haftalıkta
haftalık değişim tablosu için normal Markdown tablosu ya da `piyasa` bloğu kullan
(değişim = haftalık değişim, notta "haftalık" yaz).

## Haftalık sayının bölümleri

1. Haftanın özeti (5–7 madde) ve haftalık piyasa kartları
2. Türkiye: makro veriler (gerçekleşme / beklenti tablosu) ve para politikası
3. Borsa İstanbul: endeks, sektörler, yabancı akımları
4. Döviz ve değerli madenler
5. Gayrimenkul
6. Dünya: merkez bankaları, büyük ekonomiler, emtia, jeopolitik
7. Kalemlerden: haftanın öne çıkan köşe yazıları ve uzman görüşleri (kişiye atfen, bağlantılı)
8. Haftanın satır arası: 3–5 derin gözlem
9. Gelecek hafta ve senaryolar: takvim + baz / yukarı / aşağı senaryo ve izlenecek eşikler
10. Kaynaklar
