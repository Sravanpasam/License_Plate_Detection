import cv2
from ultralytics import YOLO
import easyocr
import re

# Load models
model = YOLO("number_plate_detector.pt")  # or yolov8n.pt
reader = easyocr.Reader(['en'])

# Use webcam (0) or video file path
cap = cv2.VideoCapture(0)  # Replace with "video.mp4" for file

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    for box in results[0].boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        plate_img = frame[y1:y2, x1:x2]

        ocr_result = reader.readtext(plate_img)
        plate_number = "Not detected"

        if ocr_result:
            combined = " ".join([text[1] for text in ocr_result])
            cleaned = combined.replace(" ", "").upper()

            match = re.search(r'[A-Z]{2}\d{1,2}[A-Z]{0,2}\d{4}', cleaned)
            if match:
                plate_number = match.group()
            else:
                plate_number = combined

            # Draw results
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, plate_number, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    # Show frame
    cv2.imshow("License Plate Detection", frame)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
