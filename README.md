# License Plate Detector 🔍🚗

A simple full-stack web application that lets you upload a vehicle image, detects the license plate using YOLOv8 + EasyOCR, saves the result into a PostgreSQL database, and allows you to filter and export the results as an Excel sheet.

---

## 🛠️ Features

- 📷 Upload an image with a vehicle.
- 🤖 Detect the number plate using YOLOv8.
- 🧠 Extract text from the plate using EasyOCR.
- 🗃 Save image + plate number + date to PostgreSQL DB.
- 📅 Filter records by date or plate.
- 📄 Export selected results to Excel.
- 💻 Simple frontend (HTML + JS).
- 🔒 (Optional) Add user login & deployment later.

---

## 📦 Tech Stack

| Layer     | Tech                     |
|-----------|--------------------------|
| Frontend  | HTML, CSS, JS (Vanilla)  |
| Backend   | Flask (Python)           |
| AI Model  | YOLOv8 for detection + EasyOCR for text |
| Database  | PostgreSQL               |
| Export    | Pandas (Excel writer)    |

---

## 🧠 How it Works

1. **Upload** an image using the web interface.
2. Flask receives the image and saves it to `/static/uploads`.
3. YOLOv8 locates the license plate in the image.
4. EasyOCR extracts text from the detected region.
5. Plate number, image path, and timestamp are stored in the DB.
6. Records are shown on the frontend (via `/records` API).
7. You can **filter** by plate/date and **export** to Excel.

