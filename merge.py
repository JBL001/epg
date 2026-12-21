#!/usr/bin/env python3
"""Unisce più guide XMLTV in un unico file guide.xml.gz (solo libreria standard)."""
import gzip
import sys
import urllib.request
import xml.etree.ElementTree as ET

SOURCES = [
    # Italia completa: Rai, Mediaset, Sky, DAZN (263 canali)
    "https://iptv-epg.org/files/epg-it.xml",
    # Riserva: canali italiani di EPGShare01
    "https://epgshare01.online/epgshare01/epg_ripper_IT1.xml.gz",
    # DAZN (Italia e altri Paesi)
    "https://raw.githubusercontent.com/exdelins/epg-dazn/guide/dazn.xml",
]
OUTPUT = "guide.xml.gz"


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 epg-merge"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":  # file compresso gzip
        data = gzip.decompress(data)
    return ET.fromstring(data)


def main():
    out = ET.Element("tv", {"generator-info-name": "epg-italia-merge"})
    channels, programmes = [], []
    seen_channels, seen_progs = set(), set()
    ok = 0

    for url in SOURCES:
        try:
            root = download(url)
        except Exception as e:  # una fonte giù non blocca l'altra
            print(f"ATTENZIONE: impossibile scaricare {url}: {e}", file=sys.stderr)
            continue
        ok += 1
        n_ch = n_pr = 0
        for ch in root.findall("channel"):
            cid = ch.get("id")
            if cid and cid not in seen_channels:
                seen_channels.add(cid)
                channels.append(ch)
                n_ch += 1
        for pr in root.findall("programme"):
            key = (pr.get("channel"), pr.get("start"))
            if key not in seen_progs:
                seen_progs.add(key)
                programmes.append(pr)
                n_pr += 1
        print(f"{url}: {n_ch} canali, {n_pr} programmi")

    if ok == 0:
        sys.exit("ERRORE: nessuna fonte scaricata, file non aggiornato.")

    out.extend(channels)
    out.extend(programmes)
    xml = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(out, encoding="utf-8")
    with gzip.open(OUTPUT, "wb") as f:
        f.write(xml)
    print(f"Creato {OUTPUT}: {len(channels)} canali, {len(programmes)} programmi")


if __name__ == "__main__":
    main()
