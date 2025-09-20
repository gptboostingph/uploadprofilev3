import requests
import os
import random
import time
import shutil

# ────────────── COLORS ────────────── #
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"

# ────────────── FILE PATHS ────────────── #
TOKEN_FILE = r"/sdcard/boostphere/no_profile.txt"
FOLDER_PATH = r"/sdcard/Pictures/Female"
USED_FOLDER = r"/sdcard/Pictures/used_images"
SUCCESS_FILE = r"/sdcard/Pictures/success_accounts.txt"

# Create directories if they don't exist
os.makedirs(FOLDER_PATH, exist_ok=True)
os.makedirs(USED_FOLDER, exist_ok=True)

# Create empty files if they don't exist
for file in [TOKEN_FILE, SUCCESS_FILE]:
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8") as f:
            pass

# ────────────── USER AGENT ────────────── #
def user_agentv1():
    if random.choice([True, False]):
        # Mobile
        android_versions = ["8.1.0", "9", "10", "11", "12", "13", "14"]
        ios_versions = ["14_0", "15_0", "16_0", "17_0", "17_5"]
        if random.choice([True, False]):
            # Android Chrome
            chrome_major = random.randint(100, 124)
            chrome_minor = random.randint(0, 5)
            build = random.randint(4000, 5999)
            patch = random.randint(40, 150)
            android_version = random.choice(android_versions)
            return (
                f"Mozilla/5.0 (Linux; Android {android_version}; Mobile) "
                f"AppleWebKit/537.36 (KHTML, like Gecko) "
                f"Chrome/{chrome_major}.{chrome_minor}.{build}.{patch} "
                f"Mobile Safari/537.36"
            )
        else:
            # iOS Safari
            ios_version = random.choice(ios_versions)
            webkit_version = random.randint(600, 999)
            safari_version = random.randint(14, 17)
            return (
                f"Mozilla/5.0 (iPhone; CPU iPhone OS {ios_version} like Mac OS X) "
                f"AppleWebKit/{webkit_version}.1.15 (KHTML, like Gecko) "
                f"Version/{safari_version}.0 Mobile/15E148 Safari/{webkit_version}.1"
            )
    else:
        # Desktop Chrome
        chrome_major = random.randint(100, 124)
        chrome_minor = random.randint(0, 5)
        build = random.randint(4000, 5999)
        patch = random.randint(40, 150)
        windows_version = random.choice(["8.1", "10.0", "11.0"])
        return (
            f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) "
            f"AppleWebKit/537.36 (KHTML, like Gecko) "
            f"Chrome/{chrome_major}.{chrome_minor}.{build}.{patch} "
            f"Safari/537.36"
        )

# ────────────── TOKEN PARSER ────────────── #
def parse_token_line(line):
    parts = line.strip().split("|")
    if len(parts) < 3:
        return None, None, None, None
    uid = parts[0]
    pw = parts[1]
    token = parts[2]
    user_agent = user_agentv1()
    return uid, pw, token, user_agent

# ────────────── PROFILE UPLOAD ────────────── #
def upload_user_profile_pic(user_access_token, folder_path, uid, pw, used_folder, user_agent=None):
    try:
        files_in_folder = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
        if not files_in_folder:
            return {"success": False, "error": "No files found in folder"}

        chosen_file = random.choice(files_in_folder)
        file_path = os.path.join(folder_path, chosen_file)
        file_ext = os.path.splitext(chosen_file)[1]  # Keep original extension
        new_file_name = f"{uid}_{pw}{file_ext}"
        new_path = os.path.join(used_folder, new_file_name)

        # Upload to Facebook
        with open(file_path, "rb") as file:
            files = {"source": file}
            data = {"access_token": user_access_token}
            headers = {"User-Agent": user_agent} if user_agent else {}

            url = "https://graph.facebook.com/me/picture"
            response = requests.post(url, files=files, data=data, headers=headers)
            response.raise_for_status()
            try:
                result = response.json()
            except:
                result = response.text

        # Move and rename the file after successful upload
        shutil.move(file_path, new_path)

        return {"success": True, "file": new_file_name, "result": result}

    except Exception as e:
        return {"success": False, "error": str(e)}

# ────────────── MAIN ────────────── #
if __name__ == "__main__":
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        token_lines = [line.strip() for line in f if line.strip()]

    for line in token_lines:
        parsed = parse_token_line(line)
        if not parsed:
            continue
        uid, pw, access_token, user_agent = parsed

        result = upload_user_profile_pic(access_token, FOLDER_PATH, uid, pw, USED_FOLDER, user_agent)
        if result.get("success"):
            print(f"{GREEN}✅ Success upload profile ---> {YELLOW}{uid}{RESET}")

            # Save uid|password|renamed_image
            with open(SUCCESS_FILE, "a", encoding="utf-8") as sf:
                sf.write(f"{uid}|{pw}|{result['file']}\n")
        else:
            print(f"{RED}❌ Failed upload profile ---> {YELLOW}{uid}{RESET}")
            print(f"   Error: {result.get('error')}")

        time.sleep(random.uniform(2, 5))
