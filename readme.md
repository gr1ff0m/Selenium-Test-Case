# SensoryLab - Selenium Regression Test Cases

## 📋 Deskripsi Proyek

Repository ini berisi **test-case skenario** untuk pengujian regresi (Regression Testing) pada aplikasi **SensoryLab** menggunakan **Selenium WebDriver**. Skenario ini dibuat untuk memastikan bahwa fitur lama (User Story 2.3) tetap berjalan dengan baik setelah penambahan Epic baru:

> **"Modul Integrasi Manajemen Produk dan Proses Persetujuan Hasil Pengujian Alat oleh Manajer QA sebelum Diluncurkan untuk Umum"**

---

## 🎯 Tujuan

1. Memastikan fitur input data numerik QC (US 2.3) tidak mengalami regresi
2. Memvalidasi bahwa penambahan fitur approval tidak merusak fungsionalitas existing
3. Menjaga integritas data dan atomisitas transaksi database

---

## 📋 Daftar Test Case Skenario (10 Skenario)

| TC ID  | Modul / Fitur Terkait | Deskripsi Skenario                                                    | Expected Result                                                                       | Prioritas  |
| ------ | --------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------- | ---------- |
| REG-01 | Validasi Input        | QC menginput field `value` dengan karakter huruf (`'abc'`)            | Sistem menolak, memunculkan pesan error validasi numerik                              | **TINGGI** |
| REG-02 | Validasi Input        | QC menginput `product_code` yang sudah terdaftar di DB (duplikat)     | Sistem memicu error `unique:batches`, data ditolak                                    | **TINGGI** |
| REG-03 | Transaksi Data        | QC menginput data lengkap & valid (Desimal Positif)                   | Data sukses masuk ke tabel `batches` & `test_data`, status default `pending_approval` | **TINGGI** |
| REG-04 | Transaksi Data        | Simulasi kegagalan sistem/koneksi saat penyimpanan TestData           | Mekanisme `DB::transaction` melakukan rollback penuh                                  | **TINGGI** |
| REG-05 | UI & Form Handling    | QC gagal submit karena form kosong, sistem memicu fungsi `old()`      | Form mempertahankan nilai input yang sempat diisi                                     | **RENDAH** |
| REG-06 | Manajemen Hak Akses   | Staff QC mencoba mengakses URL/Route khusus Approval milik QA Manager | Sistem memblokir akses dan mengembalikan HTTP 403 (Forbidden)                         | **SEDANG** |
| REG-07 | Integrasi Data        | QA Manager membuka daftar antrean approval untuk melihat data baru    | Detail data numerik, nama produk, dan batch tampil akurat                             | **SEDANG** |
| REG-08 | Alur Kerja Fungsi     | QA Manager menolak (_reject_) ajuan data dari QC                      | Status batch berubah menjadi `rejected`, QC menerima notifikasi                       | **SEDANG** |
| REG-09 | Alur Kerja Fungsi     | QA Manager menyetujui (_approve_) ajuan data dari QC                  | Status batch berubah menjadi `approved`, data terkunci permanen                       | **SEDANG** |
| REG-10 | Validasi Batas (BVA)  | QC menginput field `measurement_unit` tepat 50 karakter               | Sistem menerima data dengan sukses (valid)                                            | **RENDAH** |

---

## 🔧 Tools yang Digunakan

| Tools                  | Fungsi                                           |
| ---------------------- | ------------------------------------------------ |
| **Selenium WebDriver** | Menjalankan test case secara otomatis di browser |
| **Python / Java**      | Bahasa pemrograman untuk menulis script Selenium |
| **pytest / TestNG**    | Framework untuk menjalankan dan mengelola test   |
| **ChromeDriver**       | Driver untuk menjalankan test di Google Chrome   |
| **GitHub**             | Penyimpanan repository dan kolaborasi            |

---

## 📁 Struktur File
