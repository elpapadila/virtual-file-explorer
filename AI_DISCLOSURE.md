# AI Use Disclosure

## Log Penggunaan AI

| Anggota | File / Function | Tool dan Prompt Persis | Output AI | Kesalahan atau Keterbatasan (Input, Expected vs. Actual) | Perubahan (Commit Subject) | Verifikasi |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Elpa | Arsitektur Proyek (`data_structures/__init__.py`, `models.py`) | Gemini; "Saya dan rekan kelompok sedang merancang proyek CLI Virtual File Explorer... Apakah pemisahan tanggung jawab (separation of concerns) antarfile di atas sudah cukup modular... Tolong berikan saran evaluasi desainnya saja tanpa menuliskan kode implementasinya." | AI menyarankan menjaga dependensi satu arah (DAG), menambahkan `data_structures/__init__.py`, dan memisahkan pengujian fungsional dari `experiments.py`. | Saran AI belum menyesuaikan penamaan file lokal (`btree.py` vs `b_tree.py`) serta belum menentukan parameter method secara spesifik. | Menyiapkan kerangka awal file dan mengisi catatan penggunaan AI | Mengecek struktur folder di VS Code dan memastikan tidak ada error impor saat modul dipanggil. |

## Tautan Sesi Chat AI
* **Sesi Elpa Padila:** https://share.gemini.google/gtynBc8Me9rY
* **Sesi Tsabita Nuriska R:** 