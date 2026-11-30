#!/usr/bin/env python3
"""Satır Arası bülten derleyicisi.

icerik/gunluk/*.md ve icerik/haftalik/*.md dosyalarını okur, site/ altına
yayımlanmaya hazır dosyaları üretir:

  site/index.html          Artifact sayfası (son günlük + son haftalık gömülü)
  site/arsiv/<id>.json     Her sayının tek başına yüklenebilen hali
  site/arsiv/liste.json    Tüm sayıların listesi

Yalnızca Python standart kütüphanesi kullanılır.  Kullanım:

  python3 bulten/build.py              # derle
  python3 bulten/build.py --kontrol    # sadece içerik dosyalarını doğrula
"""

from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent
ICERIK = KOK / "icerik"
SITE = KOK / "site"
SABLON = KOK / "sablon.html"

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def tarih_yazi(d: date) -> str:
    return f"{d.day} {AYLAR[d.month - 1]} {d.year}, {GUNLER[d.weekday()]}"


# --------------------------------------------------------------------------
# Satır içi biçimlendirme
# --------------------------------------------------------------------------

_LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITAL = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_CODE = re.compile(r"`([^`]+)`")


def satir_ici(metin: str) -> str:
    """Kaçışlı HTML üretir; **kalın**, *italik*, [bağlantı](url), `kod`."""
    linkler: list[str] = []

    def link_sakla(m: re.Match) -> str:
        etiket = satir_ici(m.group(1))
        url = html.escape(m.group(2), quote=True)
        linkler.append(f'<a href="{url}" target="_blank" rel="noopener">{etiket}</a>')
        return f"\x00{len(linkler) - 1}\x00"

    metin = _LINK.sub(link_sakla, metin)
    metin = html.escape(metin, quote=False)
    metin = _CODE.sub(r"<code>\1</code>", metin)
    metin = _BOLD.sub(r"<strong>\1</strong>", metin)
    metin = _ITAL.sub(r"<em>\1</em>", metin)
    metin = re.sub(r"\x00(\d+)\x00", lambda m: linkler[int(m.group(1))], metin)
    return metin


def yon(degisim: str) -> str:
    d = degisim.strip()
    if not d or d in {"—", "-", "0", "%0", "%0,00", "yatay"}:
        return "duz"
    if d.startswith("+") or d.startswith("▲"):
        return "art"
    if d.startswith(("−", "-", "–", "▼")):
        return "azal"
    return "duz"


def slug(metin: str) -> str:
    tablo = str.maketrans("çğıöşüÇĞİÖŞÜâÂîÎûÛ", "cgiosuCGIOSUaAiIuU")
    s = metin.translate(tablo).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "bolum"


# --------------------------------------------------------------------------
# Blok düzeyi: küçük ve kasıtlı olarak sınırlı bir Markdown lehçesi
# --------------------------------------------------------------------------

def piyasa_blogu(satirlar: list[str]) -> str:
    kartlar = []
    for s in satirlar:
        if not s.strip():
            continue
        parca = [p.strip() for p in s.split("|")]
        parca += [""] * (4 - len(parca))
        etiket, deger, degisim, not_ = parca[:4]
        y = yon(degisim)
        ok = {"art": "▲", "azal": "▼", "duz": ""}[y]
        if degisim.strip() in {"", "—", "-"}:
            degisim = "—"
        ok_html = f'<span aria-hidden="true">{ok}</span> ' if ok else ""
        kart = (
            f'<div class="kart {y}">'
            f'<div class="k-etiket">{satir_ici(etiket)}</div>'
            f'<div class="k-deger">{satir_ici(deger)}</div>'
            f'<div class="k-degisim">{ok_html}{satir_ici(degisim)}</div>'
        )
        if not_:
            kart += f'<div class="k-not">{satir_ici(not_)}</div>'
        kart += "</div>"
        kartlar.append(kart)
    return f'<div class="piyasa">{"".join(kartlar)}</div>'


def takvim_blogu(satirlar: list[str]) -> str:
    satir_html = []
    for s in satirlar:
        if not s.strip():
            continue
        parca = [p.strip() for p in s.split("|")]
        parca += [""] * (4 - len(parca))
        gun, saat, olay, beklenti = parca[:4]
        satir_html.append(
            "<tr>"
            f'<td class="t-gun">{satir_ici(gun)}</td>'
            f'<td class="t-saat">{satir_ici(saat)}</td>'
            f"<td>{satir_ici(olay)}</td>"
            f'<td class="t-bek">{satir_ici(beklenti)}</td>'
            "</tr>"
        )
    return (
        '<div class="tablo-kap"><table class="takvim"><thead><tr>'
        "<th>Gün</th><th>Saat</th><th>Olay</th><th>Beklenti / Not</th>"
        f'</tr></thead><tbody>{"".join(satir_html)}</tbody></table></div>'
    )


def tablo_blogu(satirlar: list[str]) -> str:
    def hucreler(s: str) -> list[str]:
        s = s.strip().strip("|")
        return [h.strip() for h in s.split("|")]

    bas = hucreler(satirlar[0])
    govde = [hucreler(s) for s in satirlar[2:] if s.strip()]
    th = "".join(f"<th>{satir_ici(h)}</th>" for h in bas)
    tr = "".join(
        "<tr>" + "".join(f"<td>{satir_ici(h)}</td>" for h in r) + "</tr>" for r in govde
    )
    return f'<div class="tablo-kap"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def markdown_html(metin: str) -> tuple[str, list[tuple[str, str]]]:
    """Gövde HTML'i ve (id, başlık) bölüm listesini döndürür."""
    satirlar = metin.splitlines()
    cikti: list[str] = []
    bolumler: list[tuple[str, str]] = []
    kullanilan: set[str] = set()
    i = 0
    paragraf: list[str] = []

    def paragraf_bosalt():
        if paragraf:
            cikti.append(f"<p>{satir_ici(' '.join(paragraf))}</p>")
            paragraf.clear()

    while i < len(satirlar):
        s = satirlar[i]
        st = s.strip()

        if not st:
            paragraf_bosalt()
            i += 1
            continue

        # Çitli bloklar
        m = re.match(r"^```\s*(\w+)?\s*$", st)
        if m:
            paragraf_bosalt()
            tur = (m.group(1) or "").lower()
            i += 1
            blok = []
            while i < len(satirlar) and not satirlar[i].strip().startswith("```"):
                blok.append(satirlar[i])
                i += 1
            i += 1
            if tur == "piyasa":
                cikti.append(piyasa_blogu(blok))
            elif tur == "takvim":
                cikti.append(takvim_blogu(blok))
            else:
                cikti.append(f"<pre>{html.escape(chr(10).join(blok))}</pre>")
            continue

        # Başlıklar
        m = re.match(r"^(#{2,3})\s+(.*)$", st)
        if m:
            paragraf_bosalt()
            seviye = len(m.group(1))
            baslik = m.group(2).strip()
            if seviye == 2:
                sid = slug(baslik)
                n = 2
                while sid in kullanilan:
                    sid = f"{slug(baslik)}-{n}"
                    n += 1
                kullanilan.add(sid)
                bolumler.append((sid, baslik))
                cikti.append(f'<h2 data-bolum="{sid}">{satir_ici(baslik)}</h2>')
            else:
                cikti.append(f"<h3>{satir_ici(baslik)}</h3>")
            i += 1
            continue

        # Yatay çizgi
        if re.match(r"^(-{3,}|\*{3,})$", st):
            paragraf_bosalt()
            cikti.append("<hr>")
            i += 1
            continue

        # Alıntı / not kutusu
        if st.startswith(">"):
            paragraf_bosalt()
            blok = []
            while i < len(satirlar) and satirlar[i].strip().startswith(">"):
                blok.append(satirlar[i].strip()[1:].strip())
                i += 1
            ic, _ = markdown_html("\n".join(blok))
            sinif = "not"
            ilk = blok[0] if blok else ""
            if re.match(r"^\*\*Satır arası", ilk, re.I):
                sinif = "not satir-arasi"
            elif re.match(r"^\*\*(Dikkat|Uyarı|Risk)", ilk, re.I):
                sinif = "not uyari"
            cikti.append(f'<aside class="{sinif}">{ic}</aside>')
            continue

        # Tablo
        if st.startswith("|") and i + 1 < len(satirlar) and re.match(r"^\|?\s*:?-{3,}", satirlar[i + 1].strip()):
            paragraf_bosalt()
            blok = []
            while i < len(satirlar) and satirlar[i].strip().startswith("|"):
                blok.append(satirlar[i])
                i += 1
            cikti.append(tablo_blogu(blok))
            continue

        # Listeler
        m = re.match(r"^([-*]|\d+[.)])\s+(.*)$", st)
        if m:
            paragraf_bosalt()
            sirali = m.group(1)[0].isdigit()
            ogeler: list[str] = []
            while i < len(satirlar):
                st2 = satirlar[i].strip()
                m2 = re.match(r"^([-*]|\d+[.)])\s+(.*)$", st2)
                if m2:
                    ogeler.append(m2.group(2))
                elif st2 and ogeler and satirlar[i].startswith(("  ", "\t")):
                    ogeler[-1] += " " + st2
                else:
                    break
                i += 1
            etiket = "ol" if sirali else "ul"
            li = "".join(f"<li>{satir_ici(o)}</li>" for o in ogeler)
            cikti.append(f"<{etiket}>{li}</{etiket}>")
            continue

        paragraf.append(st)
        i += 1

    paragraf_bosalt()
    return "\n".join(cikti), bolumler


# --------------------------------------------------------------------------
# Sayılar
# --------------------------------------------------------------------------

ZORUNLU = ["tur", "tarih", "baslik", "ozet"]


def on_bilgi_ayir(metin: str, yol: Path) -> tuple[dict, str]:
    if not metin.startswith("---"):
        raise ValueError(f"{yol}: dosya '---' ön bilgi bloğuyla başlamalı")
    _, bas, govde = metin.split("---", 2)
    bilgi = {}
    for s in bas.strip().splitlines():
        if ":" in s:
            k, v = s.split(":", 1)
            bilgi[k.strip()] = v.strip()
    eksik = [k for k in ZORUNLU if not bilgi.get(k)]
    if eksik:
        raise ValueError(f"{yol}: eksik ön bilgi alanları: {', '.join(eksik)}")
    if bilgi["tur"] not in {"gunluk", "haftalik"}:
        raise ValueError(f"{yol}: tur 'gunluk' ya da 'haftalik' olmalı")
    return bilgi, govde


def sayi_oku(yol: Path) -> dict:
    bilgi, govde = on_bilgi_ayir(yol.read_text(encoding="utf-8"), yol)
    d = date.fromisoformat(bilgi["tarih"])
    on = "g" if bilgi["tur"] == "gunluk" else "h"
    govde_html, bolumler = markdown_html(govde)
    kelime = len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", govde_html)))
    return {
        "id": f"{on}-{d.isoformat()}",
        "tur": bilgi["tur"],
        "tarih": d.isoformat(),
        "tarih_yazi": tarih_yazi(d),
        "baslik": bilgi["baslik"],
        "ozet": bilgi["ozet"],
        "kapsam": bilgi.get("kapsam", ""),
        "okuma": max(1, round(kelime / 200)),
        "bolumler": bolumler,
        "html": govde_html,
    }


def sayi_html(s: dict, gomulu: bool = True) -> str:
    tur_ad = "Günlük bülten" if s["tur"] == "gunluk" else "Haftalık değerlendirme"
    kapsam = f' · {html.escape(s["kapsam"])}' if s["kapsam"] else ""
    icindekiler = "".join(
        f'<li><a href="#{s["id"]}" data-hedef="{sid}">{satir_ici(b)}</a></li>'
        for sid, b in s["bolumler"]
    )
    return (
        f'<article class="sayi" data-sayi="{s["id"]}">'
        f'<header class="sayi-bas">'
        f'<p class="ust-etiket">{tur_ad}{kapsam}</p>'
        f'<h1>{satir_ici(s["baslik"])}</h1>'
        f'<p class="sayi-ozet">{satir_ici(s["ozet"])}</p>'
        f'<p class="sayi-meta"><time datetime="{s["tarih"]}">{s["tarih_yazi"]}</time>'
        f' · yaklaşık {s["okuma"]} dk okuma</p>'
        f'</header>'
        f'<nav class="icindekiler" aria-label="Bu sayıda"><p>Bu sayıda</p><ol>{icindekiler}</ol></nav>'
        f'<div class="govde">{s["html"]}</div>'
        f"</article>"
    )


def derle(sadece_kontrol: bool = False) -> int:
    dosyalar = sorted(ICERIK.glob("gunluk/*.md")) + sorted(ICERIK.glob("haftalik/*.md"))
    sayilar = []
    hatalar = 0
    for f in dosyalar:
        try:
            sayilar.append(sayi_oku(f))
        except Exception as e:  # noqa: BLE001
            print(f"HATA: {e}", file=sys.stderr)
            hatalar += 1
    if hatalar:
        return 1
    if sadece_kontrol:
        print(f"{len(sayilar)} sayı doğrulandı.")
        return 0

    sayilar.sort(key=lambda s: (s["tarih"], s["tur"]), reverse=True)
    son_gunluk = next((s for s in sayilar if s["tur"] == "gunluk"), None)
    son_haftalik = next((s for s in sayilar if s["tur"] == "haftalik"), None)

    (SITE / "arsiv").mkdir(parents=True, exist_ok=True)
    liste = []
    for s in sayilar:
        kayit = {k: s[k] for k in ("id", "tur", "tarih", "tarih_yazi", "baslik", "ozet", "kapsam", "okuma")}
        liste.append(kayit)
        (SITE / "arsiv" / f'{s["id"]}.json').write_text(
            json.dumps({**kayit, "html": sayi_html(s)}, ensure_ascii=False), encoding="utf-8"
        )
    (SITE / "arsiv" / "liste.json").write_text(
        json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8"
    )

    bos = '<div class="bos"><p>Bu bölümün ilk sayısı hazırlandığında burada görünecek.</p></div>'
    sablon = SABLON.read_text(encoding="utf-8")
    sayfa = (
        sablon.replace("{{GUNLUK}}", sayi_html(son_gunluk) if son_gunluk else bos)
        .replace("{{HAFTALIK}}", sayi_html(son_haftalik) if son_haftalik else
                 '<div class="bos"><p>İlk haftalık değerlendirme cumartesi sabahı 08:00\'de burada olacak.</p></div>')
        .replace("{{LISTE}}", json.dumps(liste, ensure_ascii=False).replace("</", "<\\/"))
        .replace("{{GUNLUK_ID}}", son_gunluk["id"] if son_gunluk else "")
        .replace("{{HAFTALIK_ID}}", son_haftalik["id"] if son_haftalik else "")
        .replace("{{GUNCELLEME}}", sayilar[0]["tarih_yazi"] if sayilar else "")
    )
    (SITE / "index.html").write_text(sayfa, encoding="utf-8")
    print(f"{len(sayilar)} sayı derlendi → {SITE / 'index.html'}")
    if sayilar:
        print(f"En yeni sayı: {sayilar[0]['id']}  (arsiv/{sayilar[0]['id']}.json)")
    return 0


if __name__ == "__main__":
    sys.exit(derle("--kontrol" in sys.argv))
