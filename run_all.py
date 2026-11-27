#!/usr/bin/env python3
"""Jalankan seluruh analisis yang dapat direproduksi dari CSV publik.

Perilaku:
  * Tidak memanggil API (semua sakelar JALANKAN* di notebook bernilai False).
  * Tidak menimpa berkas yang sudah ada (FORCE_OVERWRITE=False di notebook);
    angka dihitung ulang di memori, dicetak, lalu diverifikasi terhadap berkas di results/.
  * Notebook asli tidak diubah; salinan hasil eksekusi ditulis ke results/executed_notebooks/.

Pemakaian:
  python run_all.py                 # mode publik (reviewer)
  python run_all.py --with-private  # tambah notebook 00-03 bila TA_DATA_PRIVAT ada
  python run_all.py --check-only    # hanya periksa kelengkapan berkas, tanpa eksekusi
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NB = ROOT / "notebooks"
OUT_NB = ROOT / "results" / "executed_notebooks"

# Notebook yang hanya butuh data publik (urutan mengikuti ketergantungan).
PUBLIK = [
    "04_kesepakatan_pelabel_manusia.ipynb",
    "05a_validasi_gptoss_nemotron_gemini.ipynb",
    "05b_validasi_qwen_pengganti_gemini.ipynb",
    "06_analisis_kesalahan_qwen.ipynb",
    "07_pelabelan_penuh_qwen.ipynb",      # hanya bagian reproduksi distribusi
    "08_analisis_statistik_final.ipynb",
    "09_pemeriksaan_ulang_qwen.ipynb",
]
# Butuh data privat (teks asli / data mentah).
PRIVAT = [
    "01_pembersihan_data.ipynb",
    "02_sampling_pilot_validasi.ipynb",
    "03_penyaringan_data_sensitif.ipynb",
]

# Berkas publik yang dibaca notebook (path relatif root repo).
WAJIB = [
    "config/PROMPT_BEKU.json",
    "data/01_clean/ulasan_bersih_publik.csv",
    "data/02_sampling/sampel_pilot_publik.csv",
    "data/02_sampling/sampel_validasi_publik.csv",
    "data/03_label_manusia/label_acuan_final.csv",
    "data/03_label_manusia/pelabel_A.csv",
    "data/03_label_manusia/pelabel_B.csv",
    "data/03_label_manusia/pelabel_C.csv",
    "data/04_validasi_llm/validasi_200_publik.csv",
    "data/05_label_qwen_full/label_qwen_seluruh_publik.csv",
]
for model in ("gpt-oss-20b", "nemotron-3.5-lightning", "qwen-3.8-27b"):
    for r in (1, 2):
        WAJIB.append(f"data/04_validasi_llm/validasi_{model}_run{r}.csv")
for r_file in ("validasi_qwen-3.8-27b_run3.csv", "validasi_qwen-3.8-27b_jsonobj.csv"):
    WAJIB.append(f"data/04_validasi_llm/{r_file}")

# Angka kunci yang harus cocok dengan naskah (sumber: results/tables).
CEK_ANGKA = [
    ("results/tables/tabel_4_5_4_6_metrik_llm.csv", "Pelabel", "Qwen run 1", "Cohen's kappa", 0.827),
    ("results/tables/tabel_4_5_4_6_metrik_llm.csv", "Pelabel", "Qwen run 2", "Cohen's kappa", 0.820),
    ("results/tables/tabel_4_5_4_6_metrik_llm.csv", "Pelabel", "gpt-oss-20b run 1", "Cohen's kappa", 0.759),
    ("results/tables/tabel_4_5_4_6_metrik_llm.csv", "Pelabel", "Nemotron run 2", "Cohen's kappa", 0.631),
]


def periksa_berkas():
    hilang = [p for p in WAJIB if not (ROOT / p).exists()]
    print(f"Berkas publik wajib: {len(WAJIB) - len(hilang)}/{len(WAJIB)} tersedia")
    for p in hilang:
        print("  [HILANG]", p)
    return hilang


def jalankan_notebook(nama):
    OUT_NB.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
        "--ExecutePreprocessor.timeout=1800",
        "--output-dir", str(OUT_NB), str(NB / nama),
    ]
    print(f"\n=== {nama} ===")
    # cwd = notebooks/ karena notebook mendeteksi root dari folder kerja dan memakai path relatif.
    return subprocess.run(cmd, cwd=NB).returncode == 0


def verifikasi_angka():
    try:
        import pandas as pd
    except ImportError:
        print("pandas tidak tersedia; verifikasi angka dilewati.")
        return True
    ok = True
    for f, kol_kunci, kunci, kol_nilai, harapan in CEK_ANGKA:
        p = ROOT / f
        if not p.exists():
            print(f"[LEWATI] {f} tidak ada")
            continue
        d = pd.read_csv(p, encoding="utf-8-sig")
        v = float(d.loc[d[kol_kunci] == kunci, kol_nilai].iloc[0])
        cocok = abs(v - harapan) < 0.0006
        ok &= cocok
        print(f"[{'OK' if cocok else 'BEDA'}] {kunci} {kol_nilai}: {v:.3f} (naskah {harapan:.3f})")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-private", action="store_true")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()

    hilang = periksa_berkas()
    if a.check_only:
        sys.exit(1 if hilang else 0)
    if hilang:
        print("\nBerkas di atas dibutuhkan notebook. Lengkapi dulu atau jalankan --check-only.")
        sys.exit(1)

    daftar = list(PUBLIK)
    if a.with_private:
        if not (ROOT / "TA_DATA_PRIVAT").is_dir():
            print("TA_DATA_PRIVAT tidak ditemukan; notebook 01-03 dilewati.")
        else:
            daftar = PRIVAT + daftar

    gagal = [n for n in daftar if not jalankan_notebook(n)]
    print("\n=== Verifikasi angka kunci terhadap naskah ===")
    angka_ok = verifikasi_angka()

    print("\nRINGKASAN")
    print("  Notebook gagal:", gagal or "tidak ada")
    print("  Angka kunci  :", "cocok" if angka_ok else "ADA YANG BEDA")
    sys.exit(0 if not gagal and angka_ok else 1)


if __name__ == "__main__":
    main()
