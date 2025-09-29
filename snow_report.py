import cv2
import numpy as np
from datetime import datetime
import openai
import os
from git import Repo  # pip install GitPython

# ---- SETTINGS ----
WEBCAM_URL = 0  # 0 for built-in webcam, or your IP cam URL
REPORT_FILE = "snow_report.txt"
OPENAI_API_KEY = "your_api_key_here"  # Replace with your key
REPO_PATH = "/path/to/your/local/repo"  # Replace with path to your cloned GitHub Pages repo
COMMIT_MESSAGE = "Auto-update snow report"

openai.api_key = OPENAI_API_KEY

def capture_frame():
    cap = cv2.VideoCapture(WEBCAM_URL)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        raise ValueError("Could not capture image from webcam")
    return frame

def analyze_snow(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_white = np.array([0, 0, 200])
    upper_white = np.array([180, 50, 255])
    mask = cv2.inRange(hsv, lower_white, upper_white)
    snow_pixels = cv2.countNonZero(mask)
    total_pixels = frame.shape[0] * frame.shape[1]
    return round((snow_pixels / total_pixels) * 100, 2)

def generate_report(snow_coverage):
    if snow_coverage > 70:
        condition = "Heavy snow coverage"
    elif snow_coverage > 40:
        condition = "Moderate snow coverage"
    else:
        condition = "Light or patchy snow"

    prompt = f"""
    Write a short, fun ski mountain condition report based on:
    - Snow coverage: {snow_coverage}% ({condition})
    - Date: {datetime.now().strftime('%Y-%m-%d')}
    Keep it under 3 sentences.
    """

    response = openai.Completion.create(
        model="text-davinci-003",
        prompt=prompt,
        max_tokens=80,
        temperature=0.7
    )
    return response.choices[0].text.strip()

def save_report(report_text):
    with open(os.path.join(REPO_PATH, REPORT_FILE), "w") as f:
        f.write(report_text)

def push_to_github():
    repo = Repo(REPO_PATH)
    repo.git.add(REPORT_FILE)
    repo.index.commit(COMMIT_MESSAGE)
    origin = repo.remote(name="origin")
    origin.push()

if __name__ == "__main__":
    frame = capture_frame()
    snow_coverage = analyze_snow(frame)
    report = generate_report(snow_coverage)
    save_report(report)
    push_to_github()
    print("✅ Snow report updated and pushed to website!")
