#!/usr/bin/env python3
"""Buduje stronę przekierowań ze starego adresu (kanthakdominik.github.io/<Repo>/) na nowy
(kanthakdominik.github.io/bazy-wiedzy/<slug>/).

Strona tej bazy jest budowana i publikowana przez repozytorium bazy-wiedzy. To repozytorium
publikuje pod starym adresem już tylko przekierowania, żeby stare linki i zakładki działały:
dla każdego pliku .html zbudowanej strony powstaje plik-zaślepka z <meta refresh> i rel=canonical
pod tą samą ścieżką, a 404.html przekierowuje wszystko inne (np. pliki PDF) na tę samą ścieżkę
pod nowym adresem.
Użycie: python3 tools/przekierowania.py _site/public _site/przekierowania https://kanthakdominik.github.io/bazy-wiedzy/fizyka/
"""
import html
import os
import shutil
import sys

ZBUDOWANA, WYJSCIE, NOWY = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/") + "/"

ZASLEPKA = """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Strona przeniesiona</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({js} + location.search + location.hash);</script>
</head>
<body>
<p>Ta strona jest teraz pod adresem <a href="{url}">{url}</a>.</p>
</body>
</html>
"""

# 404.html: GitHub Pages podaje go dla każdej nieistniejącej ścieżki; skrypt przenosi ją pod nowy adres
NIEZNANA = """<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Strona przeniesiona</title>
<meta name="robots" content="noindex">
<script>
  var stara = location.pathname.replace(/^\\/[^\\/]+\\/?/, "");
  location.replace({js} + stara + location.search + location.hash);
</script>
</head>
<body>
<p>Ta baza wiedzy jest teraz pod adresem <a href="{url}">{url}</a>.</p>
</body>
</html>
"""


def zapisz(sciezka, tekst):
    os.makedirs(os.path.dirname(sciezka), exist_ok=True)
    with open(sciezka, "w", encoding="utf-8") as f:
        f.write(tekst)


shutil.rmtree(WYJSCIE, ignore_errors=True)
liczba = 0
for katalog, _, pliki in os.walk(ZBUDOWANA):
    for nazwa in pliki:
        if not nazwa.endswith(".html") or nazwa == "404.html":
            continue
        rel = os.path.relpath(os.path.join(katalog, nazwa), ZBUDOWANA).replace(os.sep, "/")
        cel = NOWY + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
        zapisz(os.path.join(WYJSCIE, rel), ZASLEPKA.format(url=html.escape(cel), js=repr(cel)))
        liczba += 1
zapisz(os.path.join(WYJSCIE, "404.html"), NIEZNANA.format(url=html.escape(NOWY), js=repr(NOWY)))
print(f"przekierowań: {liczba} → {NOWY}")
