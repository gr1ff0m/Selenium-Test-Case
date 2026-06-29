---

### 📁 test-case-skenario-selenium.md

```markdown
# Test Case Skenario Selenium - Regression Testing SensoryLab

**Dokumen:** Test Case Skenario Selenium  
**Versi:** 1.0  
**Tanggal:** 29 Juni 2026  
**Penulis:** Avantio Fierza Patria  

---

## 📋 Daftar Skenario

| TC ID  | Nama Skenario                                          | Prioritas |
| ------ | ------------------------------------------------------ | --------- |
| REG-01 | Validasi Input - Value dengan Karakter Huruf           | 🔴 Tinggi |
| REG-02 | Validasi Input - Duplikasi product_code                | 🔴 Tinggi |
| REG-03 | Transaksi Data - Input Lengkap & Valid                 | 🔴 Tinggi |
| REG-04 | Transaksi Data - Simulasi Rollback (Koneksi Gagal)     | 🔴 Tinggi |
| REG-05 | UI & Form Handling - Fungsi old()                      | 🟡 Sedang |
| REG-06 | Manajemen Hak Akses - QC Akses Halaman Approval        | 🟡 Sedang |
| REG-07 | Integrasi Data - QA Manager Melihat Daftar Antrean     | 🟡 Sedang |
| REG-08 | Alur Kerja Approval - QA Manager Reject                | 🟡 Sedang |
| REG-09 | Alur Kerja Approval - QA Manager Approve               | 🟡 Sedang |
| REG-10 | Boundary Value Analysis - 50 Karakter measurement_unit | 🟢 Rendah |

---

## 🔴 REG-01: Validasi Input - Value dengan Karakter Huruf

| Atribut       | Deskripsi                                          |
| ------------- | -------------------------------------------------- |
| **ID**        | REG-01                                             |
| **Modul**     | Validasi Input - QCController::store()             |
| **Prioritas** | Tinggi                                             |
| **Tujuan**    | Memastikan field `value` menolak input non-numerik |

### Langkah Skenario

| #   | Langkah Selenium               | Data Input        | Expected Result                          |
| --- | ------------------------------ | ----------------- | ---------------------------------------- |
| 1   | Buka halaman `/qc/create`      | -                 | Halaman form input muncul                |
| 2   | Isi field `product_name`       | "Kopi Hitam"      | Field terisi                             |
| 3   | Isi field `product_code`       | "KH-REG01-001"    | Field terisi                             |
| 4   | Isi field `batch_number`       | "BATCH-REG01-001" | Field terisi                             |
| 5   | Isi field `date_created`       | "2026-06-29"      | Field terisi                             |
| 6   | Isi field `parameter_name`     | "pH"              | Field terisi                             |
| 7   | Isi field `value`              | **"abc"**         | Field terisi dengan nilai tidak valid    |
| 8   | Isi field `measurement_unit`   | "mg/L"            | Field terisi                             |
| 9   | Klik tombol Submit             | -                 | Form dikirim                             |
| 10  | Verifikasi elemen error muncul | -                 | Error "Nilai harus berupa angka numerik" |

### Verifikasi Tambahan

- ❌ Data TIDAK tersimpan di database
- ❌ Status approval TIDAK terbuat
- ✅ Form tetap di halaman yang sama

### Kode Selenium (Referensi)

```python
def test_reg01_invalid_input_letters(self):
    self.driver.get("http://localhost:8000/qc/create")

    self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Hitam")
    self.driver.find_element(By.NAME, "product_code").send_keys("KH-REG01-001")
    self.driver.find_element(By.NAME, "batch_number").send_keys("BATCH-REG01-001")
    self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
    self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
    self.driver.find_element(By.NAME, "value").send_keys("abc")  # ← INVALID
    self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")

    self.driver.find_element(By.XPATH, "//button[@type='submit']").click()

    error_msg = WebDriverWait(self.driver, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME, "text-red-600"))
    )
    assert "numeric" in error_msg.text.lower()
```
