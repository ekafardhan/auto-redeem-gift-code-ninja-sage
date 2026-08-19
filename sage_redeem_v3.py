from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

PASSWORD = "pass_anda"

LOGIN_URL = "https://ninjasage.id/en/player/login"
REDEEM_URL = "https://ninjasage.id/en/player/character?redeem-code=SAGE-SHAD-OWCI-RCUS"

options = Options()
options.add_argument("--start-maximized")

prefs = {
    "credentials_enable_service": False,
    "profile.password_manager_enabled": False
}
options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 15)

with open("akun.txt", "r", encoding="utf8") as f:
    accounts = [x.strip() for x in f if x.strip()]

failed_accounts = []


def clear_session():
    try:
        driver.delete_all_cookies()

        driver.execute_script("""
            window.localStorage.clear();
            window.sessionStorage.clear();
        """)
    except:
        pass

    driver.get(LOGIN_URL)
    time.sleep(2)


def process_account(email):

    try:

        print("=" * 50)
        print(f"Processing : {email}")

        # Login
        driver.get(LOGIN_URL)

        email_box = wait.until(
            EC.element_to_be_clickable((By.ID, "email"))
        )

        pass_box = wait.until(
            EC.element_to_be_clickable((By.ID, "password"))
        )

        email_box.clear()
        email_box.send_keys(email)

        pass_box.clear()
        pass_box.send_keys(PASSWORD)

        pass_box.send_keys(Keys.ENTER)

        print("Login berhasil dikirim...")

        time.sleep(5)

        # Masuk halaman redeem
        driver.get(REDEEM_URL)

        time.sleep(3)

        # Klik tombol Claim
        claim_btn = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//button[contains(., 'Claim')]")
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView(true);",
            claim_btn
        )

        time.sleep(1)

        driver.execute_script(
            "arguments[0].click();",
            claim_btn
        )

        print("Claim diklik...")

        # ==========================
        # Cek hasil redeem
        # ==========================

        success = False

        for i in range(10):  # tunggu maksimal 10 detik

            page = driver.page_source

            # Redeem berhasil
            if "Success, you get" in page:

                print(f"[SUCCESS] {email}")

                success = True
                break

            # Sudah pernah claim
            if "You already own this" in page:

                print(f"[ALREADY CLAIMED] {email}")

                success = True
                break

            time.sleep(1)

        if not success:
            print(f"[FAILED] Popup tidak muncul : {email}")

        time.sleep(2)

        clear_session()

        return success

    except Exception as e:

        print(f"[ERROR] {email}")
        print(e)

        clear_session()

        return False


# ==========================
# PUTARAN PERTAMA
# ==========================

for email in accounts:

    success = process_account(email)

    if not success:
        failed_accounts.append(email)


# ==========================
# PUTARAN KEDUA
# ==========================

print()
print("=" * 50)
print("PUTARAN PERTAMA SELESAI")
print(f"Akun gagal : {len(failed_accounts)}")

final_failed = []

if len(failed_accounts) > 0:

    print()
    print("===== MEMULAI PUTARAN KEDUA =====")

    retry_accounts = failed_accounts.copy()

    failed_accounts.clear()

    for email in retry_accounts:

        success = process_account(email)

        if not success:
            final_failed.append(email)


# ==========================
# SIMPAN HASIL
# ==========================

if len(final_failed) > 0:

    with open("gagal.txt", "w", encoding="utf8") as f:

        for email in final_failed:
            f.write(email + "\n")

    print()
    print("=" * 50)
    print(f"{len(final_failed)} akun masih gagal.")
    print("Daftar disimpan di gagal.txt")

else:

    print()
    print("=" * 50)
    print("Semua akun berhasil diredeem.")

driver.quit()