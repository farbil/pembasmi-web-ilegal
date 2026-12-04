#!/usr/bin/env python3
"""Cari domain judi online -> file txt.

    python cari_judi.py                 # unduh blocklist publik -> daftar_judi.txt
    python cari_judi.py --cari          # cari kandidat baru via Bing -> kandidat.txt
    python cari_judi.py --cari --kata "slot dana" --kata "maxwin138"
    python cari_judi.py --self-test

Verifikasi kandidat dengan tools1:
    python ..\\tools\\cek_judi.py --file kandidat.txt --workers 6 --csv hasil.csv

shortcut: satu halaman hasil per kata kunci; Bing mengabaikan count/first.
Upgrade path: tambah kata kunci lewat --kata atau KATA saat Bing mulai kosong.
"""
import argparse
import datetime as dt
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SUMBER = [
    "https://raw.githubusercontent.com/blocklistproject/Lists/master/gambling.txt",
    "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/gambling-onlydomains.txt",
]
KATA = [
    "situs judi online", "slot gacor", "togel online", "maxwin slot",
    "bandar togel", "judi bola", "rtp slot", "link alternatif slot",
    "casino online", "tembak ikan", "togel", "gacor", "maxwin", "slot88",
    "togel88", "pragmatic play", "4d",
]
BING = "https://www.bing.com/search"
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36",
    "Accept-Language": "id,en;q=0.8",
}
DOMAIN = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9-]{2,}$")
NAMA_JUDI = re.compile(
    r"slot|togel|judi|casino|poker|bet|maxwin|gacor|bookie|taruhan|4d|zeus|olympus")
TLD_JUDI = (".xyz", ".top", ".cc", ".vip", ".bet", ".win", ".club", ".site",
            ".online", ".fun", ".icu", ".buzz", ".live", ".link")
BUANG = {
    "bing.com", "microsoft.com", "google.com", "google.co.id", "youtube.com",
    "wikipedia.org", "facebook.com", "instagram.com", "tiktok.com",
    "twitter.com", "x.com", "linkedin.com", "pinterest.com", "reddit.com",
    "quora.com", "medium.com", "github.com", "cloudflare.com", "apple.com",
    "amazon.com", "mozilla.org", "adobe.com",
}
BUANG_AKHIR = (".gov", ".go.id", ".mil", ".edu", ".ac.id", ".sch.id", ".or.id")


def ambil(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def domain_dari(teks):
    for baris in teks.splitlines():
        baris = baris.split("#", 1)[0].strip().lower()
        if not baris:
            continue
        nama = baris.split()[-1].lstrip("*.")
        if DOMAIN.match(nama):
            yield nama


def kandidat_dari(teks):
    try:
        root = ET.fromstring(teks)
    except ET.ParseError:
        return []
    hasil = []
    for item in root.iter("item"):
        link = (item.findtext("link") or "").strip()
        host = (urllib.parse.urlparse(link).hostname or "").lower()
        if not host or host in BUANG or host.endswith(BUANG_AKHIR):
            continue
        if NAMA_JUDI.search(host) or host.endswith(TLD_JUDI):
            hasil.append(host)
    return hasil


def cari(kata_list):
    hasil = set()
    for kata in kata_list:
        url = BING + "?" + urllib.parse.urlencode(
            {"q": kata, "format": "rss", "cc": "id", "setlang": "id"})
        try:
            bagian = kandidat_dari(ambil(url))
            hasil |= set(bagian)
            print(f"{len(bagian):>3} kandidat <- {kata}")
        except Exception as e:
            print(f"  gagal <- {kata}: {type(e).__name__}")
        time.sleep(1)
    return sorted(hasil)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--output")
    ap.add_argument("--cari", action="store_true", help="cari kandidat baru via Bing")
    ap.add_argument("--kata", action="append", default=[],
                    help="kata kunci tambahan (boleh diulang)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        contoh = "# header\n0.0.0.0 Slot88.xyz\n*.togel.cc\nbukan domain\n"
        assert list(domain_dari(contoh)) == ["slot88.xyz", "togel.cc"]
        rss = ("<rss><channel><item><link>https://slot88.xyz/a</link></item>"
               "<item><link>https://bing.com/x</link></item>"
               "<item><link>https://kemenkeu.go.id/slot</link></item></channel></rss>")
        assert kandidat_dari(rss) == ["slot88.xyz"]
        print("self-test ok")
        return

    if args.cari:
        hasil = cari(KATA + args.kata)
        if not hasil:
            sys.exit("tidak ada kandidat")
        keluar = args.output or "kandidat.txt"
        with open(keluar, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# {len(hasil)} kandidat judi, {dt.date.today()}\n")
            f.write("\n".join(hasil) + "\n")
        print(f"{len(hasil)} kandidat unik -> {keluar}")
        return

    semua = set()
    for url in SUMBER:
        host = url.split("/")[2]
        try:
            bagian = set(domain_dari(ambil(url, timeout=90)))
            semua |= bagian
            print(f"{len(bagian):>7} domain  <- {host}")
        except Exception as e:
            print(f"  gagal  <- {host}: {type(e).__name__}")

    if not semua:
        sys.exit("tidak ada domain terambil")

    keluar = args.output or "daftar_judi.txt"
    with open(keluar, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {len(semua)} domain judi, {dt.date.today()}\n")
        f.write("\n".join(sorted(semua)) + "\n")
    print(f"{len(semua)} domain unik -> {keluar}")


if __name__ == "__main__":
    main()
