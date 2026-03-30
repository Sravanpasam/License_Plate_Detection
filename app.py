from flask import Flask, request, jsonify, send_file, render_template
import os
import cv2
from ultralytics import YOLO
import easyocr
import psycopg2
import pandas as pd
from datetime import datetime
import re

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
EXPORT_FOLDER = "static/exports"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXPORT_FOLDER, exist_ok=True)

model = YOLO("number_plate_detector.pt")  # Ensure this file is in your root dir
reader = easyocr.Reader(['en'])

conn = psycopg2.connect(database="license_plates", user="postgres", password="sravan2003")
cur = conn.cursor()

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_image():
    try:
        if "image" not in request.files:
            return jsonify({"error": "No image provided"}), 400

        file = request.files["image"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        image_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(image_path)

        img = cv2.imread(image_path)
        results = model(img)
        plate_number = "Not detected"

        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            plate_img = img[y1:y2, x1:x2]
            ocr_result = reader.readtext(plate_img)
            if ocr_result:
                combined = " ".join([text[1] for text in ocr_result])
                cleaned = combined.replace(" ", "").upper()
                match = re.search(r'[A-Z]{2}\d{1,2}[A-Z]{0,2}\d{4}', cleaned)
                plate_number = match.group() if match else combined
            break

        cur.execute(
            "INSERT INTO plates (image_path, plate_number, created_at) VALUES (%s, %s, %s) RETURNING id",
            (image_path, plate_number, datetime.now())
        )
        record_id = cur.fetchone()[0]
        conn.commit()

        return jsonify({
            "id": record_id,
            "image_path": image_path,
            "plate_number": plate_number
        })

    except Exception as e:
        print("UPLOAD ERROR:", e)
        conn.rollback()
        return jsonify({"error": "Upload failed", "details": str(e)}), 500

@app.route("/upload_video", methods=["POST"])
def upload_video():
    try:
        if "video" not in request.files:
            return jsonify({"error": "No video provided"}), 400

        file = request.files["video"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        video_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(video_path)

        cap = cv2.VideoCapture(video_path)
        detected_plates = set()

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            results = model(frame)

            for box in results[0].boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                plate_img = frame[y1:y2, x1:x2]
                ocr_result = reader.readtext(plate_img)

                if ocr_result:
                    combined = " ".join([text[1] for text in ocr_result])
                    cleaned = combined.replace(" ", "").upper()
                    match = re.search(r'[A-Z]{2}\d{1,2}[A-Z]{0,2}\d{4}', cleaned)
                    plate_number = match.group() if match else combined

                    if plate_number not in detected_plates:
                        detected_plates.add(plate_number)
                        cur.execute(
                            "INSERT INTO plates (image_path, plate_number, created_at) VALUES (%s, %s, %s) RETURNING id",
                            (video_path, plate_number, datetime.now())
                        )
                        conn.commit()

        cap.release()

        return jsonify({
            "message": f"Video processed. {len(detected_plates)} plate(s) detected.",
            "plates": list(detected_plates)
        })

    except Exception as e:
        print("VIDEO UPLOAD ERROR:", e)
        conn.rollback()
        return jsonify({"error": "Video upload failed", "details": str(e)}), 500

@app.route("/records", methods=["GET"])
def list_records():
    try:
        date_filter = request.args.get("date")
        plate_filter = request.args.get("plate")
        query = "SELECT id, image_path, plate_number, created_at FROM plates"
        params = []
        conditions = []

        if date_filter:
            conditions.append("DATE(created_at) = %s")
            params.append(date_filter)
        if plate_filter:
            conditions.append("plate_number ILIKE %s")
            params.append(f"%{plate_filter}%")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        cur.execute(query, params)
        records = [
            {"id": r[0], "image_path": r[1], "plate_number": r[2], "created_at": r[3].isoformat()}
            for r in cur.fetchall()
        ]
        return jsonify(records)

    except Exception as e:
        print("LIST ERROR:", e)
        conn.rollback()
        return jsonify({"error": "Failed to fetch records", "details": str(e)}), 500

@app.route("/export", methods=["GET"])
def export_records():
    try:
        ids = request.args.getlist("ids")
        if not ids:
            return jsonify({"error": "No records selected"}), 400

        cur.execute(
            "SELECT image_path, plate_number, created_at FROM plates WHERE id = ANY(%s)",
            ([int(id) for id in ids],)
        )
        records = cur.fetchall()
        df = pd.DataFrame(records, columns=["Image Path", "Plate Number", "Created At"])
        excel_path = os.path.join(EXPORT_FOLDER, "records.xlsx")
        df.to_excel(excel_path, index=False)
        return send_file(excel_path, as_attachment=True)

    except Exception as e:
        print("EXPORT ERROR:", e)
        conn.rollback()
        return jsonify({"error": "Export failed", "details": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
