#!/usr/bin/env python3
"""Pengantar artefak ni28 v6.

Mengantar entry.png dari folder repo ke folder keluaran lomba, lalu
memastikan berkas yang diantar itu PNG 1024x1024 yang utuh dan tidak
melebihi 1 MiB. Hanya memakai pustaka standar, tanpa dependensi luar.
"""

import hashlib
import os
import shutil
import struct
import sys

NAMA_ARTEFAK = "entry.png"
BATAS_UKURAN = 1024 * 1024
SISI_WAJIB = 1024
TANDA_PNG = b"\x89PNG\r\n\x1a\n"


def _folder_repo():
    """Folder tempat naskah ini berada."""
    return os.path.dirname(os.path.abspath(__file__))


def _folder_tujuan():
    """Tujuan penyalinan; pakai /output bila variabelnya kosong."""
    tujuan = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return tujuan if tujuan else "/output"


def _sidik_jari(isi):
    """Sidik SHA-256 dari sekumpulan byte."""
    return hashlib.sha256(isi).hexdigest()


def _periksa_png(isi):
    """Kembalikan pesan kesalahan bila isi bukan PNG 1024x1024 yang sah."""
    if len(isi) > BATAS_UKURAN:
        return "ukuran %d byte melebihi batas %d byte" % (len(isi), BATAS_UKURAN)
    if isi[:8] != TANDA_PNG:
        return "tanda PNG tidak cocok"
    if len(isi) < 24 or isi[12:16] != b"IHDR":
        return "blok IHDR tidak ditemukan"
    lebar, tinggi = struct.unpack(">II", isi[16:24])
    if lebar != SISI_WAJIB or tinggi != SISI_WAJIB:
        return "dimensi %dx%d, bukan %dx%d" % (lebar, tinggi, SISI_WAJIB, SISI_WAJIB)
    return None


def _jalankan():
    asal = os.path.join(_folder_repo(), NAMA_ARTEFAK)
    folder_sasaran = _folder_tujuan()
    sasaran = os.path.join(folder_sasaran, NAMA_ARTEFAK)
    try:
        with open(asal, "rb") as pegangan:
            isi = pegangan.read()
    except OSError as galat:
        print("FAIL: tidak bisa membaca %s: %s" % (asal, galat), file=sys.stderr)
        return 1
    masalah = _periksa_png(isi)
    if masalah:
        print("FAIL: %s tidak lolos pemeriksaan: %s" % (NAMA_ARTEFAK, masalah),
              file=sys.stderr)
        return 1
    try:
        os.makedirs(folder_sasaran, exist_ok=True)
        shutil.copyfile(asal, sasaran)
    except OSError as galat:
        print("FAIL: tidak bisa menyalin ke %s: %s" % (sasaran, galat), file=sys.stderr)
        return 1
    print("OK %s %d %s" % (NAMA_ARTEFAK, len(isi), _sidik_jari(isi)))
    return 0


if __name__ == "__main__":
    sys.exit(_jalankan())
