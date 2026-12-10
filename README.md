# Virtual File Explorer CLI

Aplikasi simulasi sistem berkas berbasis antarmuka baris perintah (*Command-Line Interface*) yang dibangun menggunakan Python murni tanpa pustaka `dict`/map maupun graf eksternal. Proyek ini mengintegrasikan empat struktur data kustom untuk menangani pengindeksan jalur, pengurutan isi direktori, pencarian rentang ukuran berkas, serta pelacakan *symbolic link* beserta deteksi siklus.

## Anggota Kelompok
1. **Elpa Padila** — NIM 1519625020
2. **Tsabita Nuriska Ramadhani** — NIM 1519625050

## Arsitektur & Struktur Data
* **`CustomHashTable` (`data_structures/hash_table.py`)**: Menggunakan *separate chaining* untuk memetakan `full_path` ke objek `FSNode` dengan waktu akses rata-rata $O(1)$ (`cd`, `stat`, `rm`).
* **`CustomBST` (`data_structures/bst.py`)**: Menyimpan entri anak pada setiap direktori sehingga perintah `ls` selalu menampilkan isi folder secara terurut alfabetis melalui *inorder traversal*.
* **`CustomBTree` (`data_structures/btree.py`)**: Mengindeks pasangan `(size, node_id)` secara global untuk mempercepat kueri rentang ukuran berkas (`find --size min..max`).
* **`CustomDirectedGraph` (`data_structures/graph.py`)**: Memodelkan relasi hierarki direktori (`containment`) dan pintasan (`symlink`) menggunakan *adjacency list*, mendeteksi siklus (`[CYCLE DETECTED]`) pada `tree --follow-links`, serta menandai tautan rusak (`[BROKEN]`) ketika target dihapus.

## Struktur Direktori Proyek
```text
Virtual-file-exflorer/
├── data_structures/
│   ├── __init__.py       # Ekspor paket struktur data kustom
│   ├── hash_table.py     # Implementasi Hash Table (separate chaining)
│   ├── bst.py            # Implementasi Binary Search Tree
│   ├── btree.py          # Implementasi B-Tree (configurable order)
│   └── graph.py          # Implementasi Directed Graph & deteksi siklus
├── models.py             # Definisi kelas FSNode (file, dir, symlink)
├── file_system.py        # Orkestrasi logika Virtual File System
├── main.py               # Antarmuka interaktif CLI (REPL)
├── experiments.py        # Pengujian empiris BST & B-Tree
├── AI_DISCLOSURE.md      # Dokumentasi penggunaan AI
└── README.md             # Dokumentasi proyek