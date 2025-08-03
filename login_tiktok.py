import json
import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import time
import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
cookie_file = "tiktok_cookies.json"
options = uc.ChromeOptions()
options.add_argument("--disable-notifications")
driver = uc.Chrome(options=options)
driver.maximize_window()
# Truy cập TikTok để có thể thêm cookie vào đúng domain
driver.get("https://www.tiktok.com/")

# Đọc cookie từ file
if os.path.exists(cookie_file):
    with open(cookie_file, "r") as f:
        cookies = json.load(f)
        for cookie in cookies:
            # Xóa trường sameSite nếu có (tránh lỗi trên mac)
            cookie.pop('sameSite', None)
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                print("Lỗi khi nạp cookie:", e)

# Truy cập lại trang upload
driver.get("https://www.tiktok.com/upload?lang=en")



input("✅ Script hoàn tất. Nhấn ENTER để đóng trình duyệt...")
driver.quit()