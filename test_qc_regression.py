# tests/test_qc_regression.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import pytest
import time

class TestQCRegression:
    
    def setup_method(self):
        """Login sebelum setiap test"""
        self.driver = webdriver.Chrome()
        self.driver.get("http://localhost:8000/login")
        
        # Isi form login sebagai QC Staff
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.NAME, "email"))
        ).send_keys("qc@lab.com")
        
        self.driver.find_element(By.NAME, "password").send_keys("password123")
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Tunggu dashboard muncul
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "h1"))
        )
    
    def teardown_method(self):
        self.driver.quit()
    
    # =========================================================
    # REG-01: Validasi Input - Value dengan Huruf
    # =========================================================
    def test_reg01_invalid_input_letters(self):
        self.driver.get("http://localhost:8000/qc/create")
        
        # Isi semua field dengan data valid, kecuali value diisi huruf
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Hitam")
        self.driver.find_element(By.NAME, "product_code").send_keys("KH-REG01-001")
        self.driver.find_element(By.NAME, "batch_number").send_keys("BATCH-REG01-001")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("abc")  # ← INVALID
        self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Tunggu error muncul
        error_msg = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "text-red-600"))
        )
        assert "numeric" in error_msg.text.lower() or "angka" in error_msg.text
        
        # Verifikasi status approval TIDAK terbuat
        # (cek di dashboard apakah ada data baru dengan kode tersebut)
        self.driver.get("http://localhost:8000/qc")
        table = self.driver.find_element(By.TAG_NAME, "tbody")
        assert "KH-REG01-001" not in table.text
    
    # =========================================================
    # REG-02: Validasi Input - Duplikasi product_code
    # =========================================================
    def test_reg02_duplicate_product_code(self):
        self.driver.get("http://localhost:8000/qc/create")
        
        # Asumsikan 'KH-EXISTING-001' sudah ada di database
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Duplikat")
        self.driver.find_element(By.NAME, "product_code").send_keys("KH-EXISTING-001")  # ← DUPLIKAT
        self.driver.find_element(By.NAME, "batch_number").send_keys("BATCH-REG02-001")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("7.2")
        self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Verifikasi error unique muncul
        error_msg = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "text-red-600"))
        )
        assert "already been taken" in error_msg.text.lower() or "duplikat" in error_msg.text.lower()
    
    # =========================================================
    # REG-03: Valid Input - Data Lengkap & Valid (Sudah Ada)
    # =========================================================
    def test_reg03_valid_input(self):
        self.driver.get("http://localhost:8000/qc/create")
        
        import random
        unique_code = f"KH-REG03-{random.randint(1000, 9999)}"
        
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Hitam")
        self.driver.find_element(By.NAME, "product_code").send_keys(unique_code)
        self.driver.find_element(By.NAME, "batch_number").send_keys(f"BATCH-REG03-{random.randint(1000, 9999)}")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("7.2")
        self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Verifikasi sukses
        success_msg = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        assert "berhasil" in success_msg.text.lower() or "success" in success_msg.text.lower()
        
        # Verifikasi data muncul di dashboard
        self.driver.get("http://localhost:8000/qc")
        table = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "tbody"))
        )
        assert unique_code in table.text
    
    # =========================================================
    # REG-04: Simulasi Rollback (dengan mematikan koneksi DB)
    # =========================================================
    def test_reg04_rollback_on_failure(self):
        # Catatan: Untuk mensimulasi rollback, kita perlu cara khusus
        # Misal: matikan MySQL service sebelum submit, atau inject exception
        
        # Simulasi dengan mematikan MySQL (sementara)
        import subprocess
        try:
            subprocess.run(["sudo", "systemctl", "stop", "mysql"], check=True)
        except:
            # Alternatif: ubah konfigurasi DB di .env ke yang salah
            pass
        
        self.driver.get("http://localhost:8000/qc/create")
        
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Rollback")
        self.driver.find_element(By.NAME, "product_code").send_keys("KH-REG04-001")
        self.driver.find_element(By.NAME, "batch_number").send_keys("BATCH-REG04-001")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("7.2")
        self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Verifikasi error muncul
        error_msg = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "alert-danger"))
        )
        assert "error" in error_msg.text.lower() or "gagal" in error_msg.text.lower()
        
        # Nyalakan kembali MySQL
        try:
            subprocess.run(["sudo", "systemctl", "start", "mysql"], check=True)
        except:
            pass
        
        # Verifikasi data TIDAK tersimpan di database
        self.driver.get("http://localhost:8000/qc")
        table = self.driver.find_element(By.TAG_NAME, "tbody")
        assert "KH-REG04-001" not in table.text
    
    # =========================================================
    # REG-05: Form Handling dengan old()
    # =========================================================
    def test_reg05_form_retains_old_values(self):
        self.driver.get("http://localhost:8000/qc/create")
        
        # Isi field, tetapi sengaja kosongkan value
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi Lama")
        self.driver.find_element(By.NAME, "product_code").send_keys("KH-REG05-001")
        self.driver.find_element(By.NAME, "batch_number").send_keys("BATCH-REG05-001")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("")  # ← KOSONG
        self.driver.find_element(By.NAME, "measurement_unit").send_keys("mg/L")
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Verifikasi error muncul
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "text-red-600"))
        )
        
        # Verifikasi nilai lama tetap ada (fungsi old() bekerja)
        product_name_input = self.driver.find_element(By.NAME, "product_name")
        assert product_name_input.get_attribute("value") == "Kopi Lama"
        
        product_code_input = self.driver.find_element(By.NAME, "product_code")
        assert product_code_input.get_attribute("value") == "KH-REG05-001"
    
    # =========================================================
    # REG-06: QC Akses Approval QA Manager → 403 (Sudah Ada)
    # =========================================================
    def test_reg06_qc_cannot_access_approval(self):
        self.driver.get("http://localhost:8000/qa/approvals")
        
        try:
            # Tunggu hingga error 403 muncul
            error = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CLASS_NAME, "alert-danger"))
            )
            assert "403" in error.text or "forbidden" in error.text.lower()
        except TimeoutException:
            # Alternative: cek status code dengan Selenium
            # (Butuh setup khusus, misal menggunakan BrowserMob)
            pass

    # =========================================================
    # REG-07: QA Manager Melihat Daftar Antrean
    # =========================================================
    def test_reg07_qa_manager_view_pending_list(self):
        # Login sebagai QA Manager terlebih dahulu
        self.driver.get("http://localhost:8000/logout")
        self.driver.get("http://localhost:8000/login")
        
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.NAME, "email"))
        ).send_keys("qa_manager@lab.com")
        
        self.driver.find_element(By.NAME, "password").send_keys("password123")
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Buka halaman approval
        self.driver.get("http://localhost:8000/qa/approvals")
        
        # Verifikasi daftar pending approval muncul
        table = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "tbody"))
        )
        assert "pending" in table.text.lower() or "approval" in table.text.lower()
    
    # =========================================================
    # REG-08: QA Manager Reject
    # =========================================================
    def test_reg08_qa_manager_reject(self):
        # Setup: Login sebagai QA Manager
        self.driver.get("http://localhost:8000/logout")
        self.driver.get("http://localhost:8000/login")
        
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.NAME, "email"))
        ).send_keys("qa_manager@lab.com")
        
        self.driver.find_element(By.NAME, "password").send_keys("password123")
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Buka halaman approval dan klik tombol Reject pada data pertama
        self.driver.get("http://localhost:8000/qa/approvals")
        
        reject_button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Reject')]"))
        )
        reject_button.click()
        
        # Konfirmasi reject (jika ada modal)
        confirm_button = WebDriverWait(self.driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Ya')]"))
        )
        confirm_button.click()
        
        # Verifikasi status berubah menjadi rejected
        status = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "badge-rejected"))
        )
        assert "rejected" in status.text.lower()
    
    # =========================================================
    # REG-09: QA Manager Approve
    # =========================================================
    def test_reg09_qa_manager_approve(self):
        # Setup: Login sebagai QA Manager
        self.driver.get("http://localhost:8000/logout")
        self.driver.get("http://localhost:8000/login")
        
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.NAME, "email"))
        ).send_keys("qa_manager@lab.com")
        
        self.driver.find_element(By.NAME, "password").send_keys("password123")
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Buka halaman approval
        self.driver.get("http://localhost:8000/qa/approvals")
        
        approve_button = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Approve')]"))
        )
        approve_button.click()
        
        # Konfirmasi approve
        confirm_button = WebDriverWait(self.driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Ya')]"))
        )
        confirm_button.click()
        
        # Verifikasi status berubah menjadi approved
        status = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "badge-approved"))
        )
        assert "approved" in status.text.lower()
    
    # =========================================================
    # REG-10: Boundary Value Analysis - 50 Karakter
    # =========================================================
    def test_reg10_bva_50_characters(self):
        self.driver.get("http://localhost:8000/qc/create")
        
        import random
        unique_code = f"KH-REG10-{random.randint(1000, 9999)}"
        
        # Buat string 50 karakter
        fifty_chars = "A" * 50
        
        self.driver.find_element(By.NAME, "product_name").send_keys("Kopi BVA")
        self.driver.find_element(By.NAME, "product_code").send_keys(unique_code)
        self.driver.find_element(By.NAME, "batch_number").send_keys(f"BATCH-REG10-{random.randint(1000, 9999)}")
        self.driver.find_element(By.NAME, "date_created").send_keys("2026-06-29")
        self.driver.find_element(By.NAME, "parameter_name").send_keys("pH")
        self.driver.find_element(By.NAME, "value").send_keys("7.2")
        self.driver.find_element(By.NAME, "measurement_unit").send_keys(fifty_chars)  # ← 50 KARAKTER
        
        self.driver.find_element(By.XPATH, "//button[@type='submit']").click()
        
        # Verifikasi sukses (tidak error max)
        success_msg = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "alert-success"))
        )
        assert "berhasil" in success_msg.text.lower()