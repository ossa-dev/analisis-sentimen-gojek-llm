# Validasi Large Language Model (LLM) sebagai Pelabel Sentimen Ulasan Google Maps Kantor Gojek

Repositori ini berisi kode, konfigurasi *prompt* beku, panduan anotasi, data publik tersamarkan (*anonymized*), serta skrip reproduksi untuk penelitian evaluasi kesesuaian, stabilitas antar-*run*, dan kecenderungan label (*bias*) tiga *Large Language Model* (LLM) dibandingkan penilaian tiga pelabel manusia independen pada ulasan Google Maps kantor atau titik layanan Gojek di Indonesia.

## Ringkasan Penelitian

* **Sumber Data:** 30.190 baris ulasan mentah dari 15 lokasi kantor Gojek di Google Maps (cut-off 15 Oktober 2026), disaring menjadi 16.730 ulasan bersih dan 16.689 ulasan kerangka sampel ($\le 1.000$ karakter).
* **Pembagian Sampel:**
  * **Sampel Pilot ($n = 30$):** Digunakan untuk penyusunan *codebook* (`docs/Panduan_Anotasi_Sentimen_Gojek.pdf`) dan perumusan *prompt* (`config/PROMPT_BEKU.json`).
  * **Sampel Validasi ($n = 200$):** Diambil secara acak berstrata dan dilabeli secara independen oleh 3 pelabel manusia (A, B, C) serta 3 LLM dalam 2 *run*.
  * **Pelabelan Penuh ($n = 16.459$):** Dilabeli menggunakan model terbaik yang lolos ambang kelayakan (batas bawah CI 95% Cohen's $\kappa \ge 0,61$ pada kedua *run*).
* **Model yang Diuji:**
  * `qwen/qwen3.8-27b` (Groq) — **Terpilih** (Cohen's $\kappa$ Run 1 = `0,827`, Run 2 = `0,820`, rerata = `0,823`, stabilitas antar-*run* = 95,0%).
  * `openai/gpt-oss-20b` (Groq) — Cohen's $\kappa$ Run 1 = `0,759`, Run 2 = `0,700`.
  * `nvidia/nemotron-3.5-lightning:free` (OpenRouter) — Cohen's $\kappa$ Run 1 = `0,713`, Run 2 = `0,631` (tidak memenuhi ambang batas bawah CI).
  * *(Catatan: `gemini-3.8-flash` pada rancangan awal digantikan oleh Qwen3.8 27B akibat galat berulang HTTP 503).*

## Struktur Repositori

```text
├── config/                  # Prompt beku (PROMPT_BEKU.json) dan manifest integritas proses
├── data/                    # Dataset publik tersamarkan (tanpa identitas & teks sensitif)
│   ├── 01_clean/            # Metadata ulasan bersih publik
│   ├── 02_sampling/         # Metadata sampel pilot dan sampel validasi publik
│   ├── 03_label_manusia/    # Hasil anotasi pelabel A, B, C dan label acuan final
│   ├── 04_validasi_llm/     # Keluaran pelabelan LLM pada sampel validasi (run 1, run 2, uji ulang)
│   └── 05_label_qwen_full/  # Hasil pelabelan penuh 16.459 ulasan oleh Qwen3.8 27B
├── docs/                    # Panduan Anotasi Sentimen Gojek (codebook)
├── notebooks/               # Notebook analisis berurutan (00 s.d. 09)
├── results/                 # Tabel statistik utama (results/tables/) dan notebook ter-eksekusi
├── DATA_AVAILABILITY.md     # Pernyataan ketersediaan data dan kode
├── requirements.txt         # Daftar pustaka Python yang dibutuhkan
└── run_all.py               # Skrip utama untuk menjalankan reproduksi dan verifikasi angka kunci