import os
import json
import ssl
import time
from fastapi import FastAPI, BackgroundTasks
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import undetected_chromedriver as uc
from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.responses import JSONResponse
from typing import List
import yt_dlp
import os
import subprocess
import pathlib
ssl._create_default_https_context = ssl._create_unverified_context

app = FastAPI()

# Biến toàn cục lưu trình duyệt
driver = None
cookie_file = "tiktok_cookies.json"

# upload video 
def init_driver():
    global driver
    if driver is None:
        print("🚀 Khởi tạo trình duyệt...")
        options = uc.ChromeOptions()
        options.add_argument("--disable-notifications")
        driver = uc.Chrome(options=options)
        driver.maximize_window()
        driver.get("https://www.tiktok.com/")
        # Load cookie
        if os.path.exists(cookie_file):
            with open(cookie_file, "r") as f:
                cookies = json.load(f)
                for cookie in cookies:
                    cookie.pop("sameSite", None)
                    try:
                        driver.add_cookie(cookie)
                    except Exception as e:
                        print("Lỗi khi nạp cookie:", e)
        driver.get("https://www.tiktok.com/upload?lang=en")
        time.sleep(5)  # chờ trang ổn định


def upload_video(video_path: str, caption: str):
    print("🚀 Bắt đầu đăng video lên TikTok...")
    options = uc.ChromeOptions()
    options.add_argument("--disable-notifications")
    driver = uc.Chrome(options=options)
    driver.maximize_window()
    driver.get("https://www.tiktok.com/")

    # Load cookie nếu có
    if os.path.exists(cookie_file):
        with open(cookie_file, "r") as f:
            cookies = json.load(f)
            for cookie in cookies:
                cookie.pop("sameSite", None)
                try:
                    driver.add_cookie(cookie)
                except Exception as e:
                    print("⚠️ Lỗi khi nạp cookie:", e)

    driver.get("https://www.tiktok.com/upload?lang=en")
    time.sleep(5)

    # Tải video lên
    print("Tải video lên:", video_path)
    upload_input = driver.find_element(By.XPATH, '//input[@type="file"]')
    upload_input.send_keys(os.path.abspath(video_path))
    time.sleep(15)  # chờ load

    caption_box = driver.find_element(By.XPATH, '//div[@role="textbox"]')
    caption_box.click()
    caption_box.send_keys(Keys.CONTROL, 'a')
    caption_box.send_keys(caption)

    time.sleep(5)
    post_button = driver.find_element(By.XPATH, '//button[contains(text(), "Post")]')
    post_button.click()

    print("✅ Đã đăng video thành công!")
    driver.quit()



# @app.on_event("startup")
# def startup_event():  
#     init_driver()


@app.post("/upload-video/")
def post_video(background_tasks: BackgroundTasks):
    video_path = "/Users/loctruong/API_tiktok/video1.mp4"
    caption = "Đây là caption tự động từ FastAPI"
    background_tasks.add_task(upload_video, video_path, caption)
    return {"message": "Đang tiến hành đăng video..."}

# uvicorn main:app --reload
# --- CẤU HÌNH ---
# dowload video

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# Dữ liệu từng video
class VideoRequest(BaseModel):
    title: str
    description: str
    urlvideo: str

# Danh sách nhiều video

class VideoListRequest(BaseModel):
    videos: List[VideoRequest]

def sanitize_filename(name: str) -> str:
    return "".join(c for c in name if c.isalnum() or c in (" ", "_", "-")).rstrip()

@app.post("/download-all")
async def download_all_videos(data: VideoListRequest):
    results = []
    for video in data.videos:
        title = video.title
        url = video.urlvideo
        safe_title = sanitize_filename(title)
        output_path = os.path.join(DOWNLOAD_DIR, f"{safe_title}.mp4")

        ydl_opts = {
            'outtmpl': output_path,
            'format': 'bv*+ba/b',
            'merge_output_format': 'mp4',
            'quiet': True,
            'noplaylist': True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            results.append({
                "status": "success",
                "title": title,
                "file_path": output_path
            })
        except Exception as e:
            results.append({
                "status": "error",
                "title": title,
                "error": str(e)
            })

    return {"results": results}

DOWNLOAD_DIR = "downloads"
SPLIT_DIR = "splits"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(SPLIT_DIR, exist_ok=True)

# SCOPES = ['https://www.googleapis.com/auth/drive.file']
CREDENTIALS_FILE = './client_secret.json'
TOKEN_FILE = 'token.json'

class VideoRequest(BaseModel):
    title: str
    description: str
    urlvideo: str

def sanitize_filename(name: str) -> str:
    return "".join(c for c in name if c.isalnum() or c in (" ", "_", "-")).rstrip()

def split_video(input_path: str, output_prefix: str, segment_duration: int = 90) -> List[str]:
    output_base = os.path.join(SPLIT_DIR, output_prefix)
    os.makedirs(output_base, exist_ok=True)

    output_pattern = os.path.join(output_base, f"{output_prefix}_%03d.mp4")

    cmd = [
        "ffmpeg",
        "-i", input_path,
        "-c", "copy",
        "-f", "segment",
        "-segment_time", str(segment_duration),
        "-reset_timestamps", "1",
        output_pattern
    ]

    try:
        subprocess.run(cmd, check=True)
        output_files = sorted([
            os.path.join(output_base, f)
            for f in os.listdir(output_base)
            if f.endswith(".mp4")
        ])
        return output_files
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to split video: {e}")
@app.post("/download")
async def download_video(data: VideoRequest):
    title = data.title
    url = data.urlvideo
    safe_title = sanitize_filename(title)
    output_path = os.path.join(DOWNLOAD_DIR, f"{safe_title}.mp4")

    try:
        # Lấy thông tin video trước
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)
            duration = info.get('duration', 0)  # giây

        # Nếu dài hơn 30 phút thì không cho tải
        if duration > 1800:
            return {
                "status": "failed",
                "title": None
            }
        print("Bắt đầu tải video...")
        ydl_opts = {
            'outtmpl': output_path,
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'quiet': True,
            'noplaylist': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("Đã tải xong.")

        print("Bắt đầu cắt video...")
        segments = split_video(output_path, safe_title, segment_duration=150)
        print(f"Đã cắt video thành {len(segments)} đoạn.")

        return {
            "status": "success",
            "title": title,
            "original_file": output_path,
            "duration_minutes": round(duration / 60, 2),
            "segments": segments
        }

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
#  dowload manny video