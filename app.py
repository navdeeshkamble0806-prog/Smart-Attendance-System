import os
import cv2
import face_recognition
import pandas as pd
import numpy as np
import requests

from datetime import datetime
import pytz

from flask import Flask, request
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Border, Side
from openpyxl.drawing.image import Image as XLImage


# ================= CONFIG =================

ESP32_CAM_URL = "http://192.168.43.236/capture"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STORED_FOLDER = os.path.join(BASE_DIR, "stored_faces")
SCANNED_FOLDER = os.path.join(BASE_DIR, "scanned_faces")

EXCEL_FILE = os.path.join(BASE_DIR, "attendance.xlsx")
USERS_FILE = os.path.join(BASE_DIR, "users.csv")

os.makedirs(STORED_FOLDER, exist_ok=True)
os.makedirs(SCANNED_FOLDER, exist_ok=True)

app = Flask(__name__)

IST = pytz.timezone("Asia/Kolkata")

CAMERA_ENABLED = True

HEADERS = [
    "Date", "Time-In", "Roll No", "Name",
    "Status", "Time-Out", "Stored Face", "Scanned Face"
]


# ================= LOAD USERS =================

users_df = pd.read_csv(USERS_FILE)

user_map = {
    str(row["UID"]).strip().upper(): {
        "roll": str(row["RollNo"]),
        "name": str(row["Name"])
    }
    for _, row in users_df.iterrows()
}


# ================= CREATE EXCEL =================

if not os.path.exists(EXCEL_FILE):

    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    ws.append(HEADERS)

    wb.save(EXCEL_FILE)


# ================= LOAD STORED FACES =================

known_encodings = {}

for file in os.listdir(STORED_FOLDER):

    if file.lower().endswith(".jpg"):

        path = os.path.join(STORED_FOLDER, file)

        try:
            image = face_recognition.load_image_file(path)
            encodings = face_recognition.face_encodings(image)

            if encodings:
                uid = os.path.splitext(file)[0].upper()
                known_encodings[uid] = encodings[0]

        except Exception as e:
            print("Stored face error:", file, e)


# ================= CAMERA =================

def capture():

    try:

        response = requests.get(
            ESP32_CAM_URL,
            timeout=(5, 60)
        )

        response.raise_for_status()

        img_arr = np.frombuffer(response.content, np.uint8)

        frame = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        if frame is None:
            print("Camera image decoding failed")
            return None

        return frame

    except Exception as e:

        print("Camera exception:", e)
        return None


# ================= SAVE EXCEL =================

def save_excel(df, image_rows=None):

    image_rows = image_rows or []

    wb = load_workbook(EXCEL_FILE)
    ws = wb.active

    # Update cell values without deleting existing images
    for index, row in df.iterrows():

        excel_row = index + 2

        for col_num, column in enumerate(df.columns, start=1):

            value = row[column]

            if pd.isna(value):
                value = None

            ws.cell(
                row=excel_row,
                column=col_num
            ).value = value

    thin = Side(style="thin")

    border = Border(
        left=thin,
        right=thin,
        top=thin,
        bottom=thin
    )

    for row in ws.iter_rows():

        for cell in row:
            cell.border = border

    for col in ws.columns:

        column_letter = col[0].column_letter
        ws.column_dimensions[column_letter].width = 20

    # Insert images ONLY for unauthorized entries
    for row_num, stored_img, scanned_img in image_rows:

        if os.path.exists(stored_img):

            img1 = XLImage(stored_img)

            img1.width = 70
            img1.height = 70

            ws.add_image(img1, f"G{row_num}")

        if os.path.exists(scanned_img):

            img2 = XLImage(scanned_img)

            img2.width = 70
            img2.height = 70

            ws.add_image(img2, f"H{row_num}")

        ws.row_dimensions[row_num].height = 65

        ws[f"E{row_num}"].font = Font(
            color="FF8B0000",
            bold=True
        )

    wb.save(EXCEL_FILE)


# ================= MAIN LOGIC =================

def mark_attendance(uid):

    uid = uid.strip().upper()

    print("\n----------------------------")
    print("Card UID:", uid)

    # Capture camera image
    if CAMERA_ENABLED:

        frame = capture()

        if frame is None:

            print("Status: CAMERA ERROR")
            return "CAMERA ERROR"

    else:
        frame = None

    now = datetime.now(IST)

    date_today = now.strftime("%d-%m-%Y")
    time_now = now.strftime("%H:%M:%S")

    df = pd.read_excel(EXCEL_FILE)

    roll = str(user_map.get(uid, {}).get("roll", "N/A"))
    name = str(user_map.get(uid, {}).get("name", "Unknown"))

    # ================= RFID ONLY MODE =================

    if not CAMERA_ENABLED:

        existing = df[
            (df["Roll No"].astype(str).str.strip() == roll.strip()) &
            (df["Date"].astype(str).str.strip() == date_today)
        ]

        if not existing.empty:

            row_index = existing.index[-1]

            timeout_value = str(
                df.loc[row_index, "Time-Out"]
            ).strip()

            if timeout_value == "" or timeout_value.lower() == "nan":

                df.loc[row_index, "Time-Out"] = time_now

                save_excel(df)

                print("Status: TIME OUT")
                return "TIME OUT"

        df.loc[len(df)] = [
            date_today,
            time_now,
            roll,
            name,
            "Present",
            "",
            "",
            ""
        ]

        save_excel(df)

        print("Status: PRESENT")
        return "PRESENT"

    # ================= FACE DETECTION =================

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    faces = face_recognition.face_locations(rgb)

    if not faces:

        print("Status: NO FACE DETECTED")
        return "NO FACE"

    encodings = face_recognition.face_encodings(rgb, faces)

    if not encodings:

        print("Status: FACE ENCODING FAILED")
        return "FACE ERROR"

    encoding = encodings[0]

    # ================= FACE MATCHING =================

    match = False

    if uid in known_encodings:

        match = face_recognition.compare_faces(
            [known_encodings[uid]],
            encoding,
            tolerance=0.5
        )[0]

    # ================= AUTHORIZED =================

    if match:

        existing = df[
            (df["Roll No"].astype(str).str.strip() == roll.strip()) &
            (df["Date"].astype(str).str.strip() == date_today)
        ]

        if not existing.empty:

            row_index = existing.index[-1]

            timeout_value = str(
                df.loc[row_index, "Time-Out"]
            ).strip()

            if timeout_value == "" or timeout_value.lower() == "nan":

                df.loc[row_index, "Time-Out"] = time_now

                save_excel(df)

                print("Status: TIME OUT")
                return "TIME OUT"

        df.loc[len(df)] = [
            date_today,
            time_now,
            roll,
            name,
            "Present",
            "",
            "",
            ""
        ]

        save_excel(df)

        print("Status: PRESENT")
        return "PRESENT"

    # ================= UNAUTHORIZED =================

    status = "UNAUTHORIZED ACCESS"

    # Save scanned face ONLY for unauthorized access
    scanned_filename = (
        f"{uid}_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
    )

    scanned_path = os.path.join(
        SCANNED_FOLDER,
        scanned_filename
    )

    saved = cv2.imwrite(scanned_path, frame)

    if not saved:

        print("Scanned image could not be saved")
        return "IMAGE SAVE ERROR"

    # Add unauthorized attendance row
    df.loc[len(df)] = [
        date_today,
        time_now,
        roll,
        name,
        status,
        "",
        "",
        ""
    ]

    # Excel row = dataframe row count + header row
    row_number = len(df) + 1

    # Original stored face of the card owner
    stored_path = os.path.join(
        STORED_FOLDER,
        f"{uid}.jpg"
    )

    # Add both images ONLY for this unauthorized row
    save_excel(
        df,
        [(row_number, stored_path, scanned_path)]
    )

    print("Status: UNAUTHORIZED ACCESS")

    if os.path.exists(stored_path):
        print("Stored face image added to Excel")
    else:
        print("Stored face not found for this UID")

    print("Scanned face saved:", scanned_path)

    return "UNAUTHORIZED"


# ================= ROUTE =================

@app.route("/receive", methods=["POST"])
def receive_uid():

    uid = request.form.get("uid")

    if not uid:
        return "INVALID UID"

    return mark_attendance(uid)


# ================= RUN =================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )
