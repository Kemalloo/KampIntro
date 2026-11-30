# Satır Arası Bülteni

Türkiye ve dünya ekonomisi, Borsa İstanbul, döviz, altın ve gayrimenkul üzerine günlük ve
haftalık bülten.

- **Okumak için:** https://claude.ai/artifact/U2KT1XnW2A9rqZ8JzoKZH5
- **Günlük sayı:** her akşam 22:00'den sonra (Türkiye saati)
- **Haftalık değerlendirme:** her cumartesi 08:00'e kadar

## Klasör yapısı

| Yol | İçerik |
|---|---|
| `TALIMATLAR.md` | Editoryal kurallar, kaynak politikası ve her çalıştırmanın iş akışı |
| `icerik/gunluk/YYYY-MM-DD.md` | Günlük sayılar (kaynak metin) |
| `icerik/haftalik/YYYY-MM-DD.md` | Haftalık sayılar (tarih = yayın cumartesi) |
| `sablon.html` | Sayfa tasarımı |
| `build.py` | İçerikten `site/` klasörünü üreten derleyici (yalnızca Python standart kütüphanesi) |
| `site/` | Yayımlanan dosyalar: `index.html` ve `arsiv/*.json` |

## Elle derlemek

```bash
python3 bulten/build.py            # site/ klasörünü üretir
python3 bulten/build.py --kontrol  # yalnızca içerik dosyalarını doğrular
```
