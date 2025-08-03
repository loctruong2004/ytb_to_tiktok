import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import time
import os
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys


# --- CẤU HÌNH ---
video_path = "/Users/loctruong/API_tiktok/video1.mp4"  # Đường dẫn đến file video
caption_text = "Đây là caption tự"

# --- MỞ CHROME VÀ TRUY CẬP TIKTOK ---
options = uc.ChromeOptions()
options.add_argument("--disable-notifications")
driver = uc.Chrome(options=options)
driver.maximize_window()

# Truy cập trang upload TikTok
driver.get("https://www.tiktok.com/upload?lang=en")

# --- CHỜ BẠN ĐĂNG NHẬP (LẦN ĐẦU) ---
print("⏳ Vui lòng đăng nhập TikTok trong trình duyệt. Sau khi xong nhấn ENTER...")
input()
import json

# Tạo thư mục lưu cookie nếu chưa có
cookie_file = "tiktok_cookies.json"

# Lưu cookies
with open(cookie_file, "w") as f:
    json.dump(driver.get_cookies(), f)
    print("✅ Đã lưu cookies TikTok vào:", cookie_file)

# # --- TẢI VIDEO LÊN ---
# print("📤 Đang tải video...")
# upload_input = driver.find_element(By.XPATH, '//input[@type="file"]')
# upload_input.send_keys(os.path.abspath(video_path))

# # --- CHỜ VIDEO LOAD XONG ---
# time.sleep(10)  # Đợi hệ thống xử lý xong video (tùy tốc độ mạng)

# # --- THÊM CAPTION ---
# caption_box = driver.find_element(By.XPATH, '//div[@role="textbox"]')
# caption_box.click()
# caption_box.send_keys(Keys.CONTROL, 'a')  # Xóa caption cũ (nếu có)
# caption_box.send_keys(caption_text)

# # --- CHỜ 1 TÍ RỒI ĐĂNG ---
# time.sleep(20)
# post_button = driver.find_element(By.XPATH, '//button[contains(text(), "Post")]')
# post_button.click()

# print("✅ Đã đăng video thành công!")

# # --- GIỮ TRÌNH DUYỆT MỞ 1 LÁT ---
time.sleep(15)
driver.quit()
