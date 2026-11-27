# Pernyataan Ketersediaan Data dan Kode (Data & Code Availability)

Kode analisis, konfigurasi *prompt* beku (`config/PROMPT_BEKU.json`), panduan anotasi (`docs/Panduan_Anotasi_Sentimen_Gojek.pdf`), tabel hasil statistik (`results/tables/`), serta seluruh data publik yang telah disamarkan (*anonymized*) tersedia secara terbuka di repositori GitHub pada tautan berikut:

* **Repositori:** https://github.com/ossa-dev/analisis-sentimen-gojek-llm (rilis `v1.0`)

## Pembatasan Data Mentah
Data mentah hasil *web scraping* Google Maps (`TA_DATA_PRIVAT/`) dan berkas *staging* yang masih memuat teks ulasan asli secara utuh (`_staging_privat/`) tidak dipublikasikan secara terbuka untuk menjaga privasi pengguna dan mematuhi ketentuan penggunaan platform sumber. Berkas CSV pada direktori `data/` memuat ID ulasan teracak, metadata wilayah/rating, hasil pelabelan tiga anotator manusia independen, serta hasil pelabelan dari seluruh model *Large Language Model* (LLM) yang diuji sehingga seluruh perhitungan statistik dan metrik kesepakatan dalam naskah dapat direproduksi sepenuhnya tanpa memerlukan akses API.

Permintaan akses terbatas terhadap data mentah untuk keperluan verifikasi akademik dapat diajukan kepada penulis korespondensi (`O.S.`).
