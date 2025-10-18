import requests
import numpy as np
import cv2  # pip install opencv-python

merchant_id = "788853"
API_URL = f"https://mtp.ghipss.com:6060/api/v1/ghqr/img/generate_qr_image_with_terminal_id/300591/{merchant_id}/earhen"
BEARER_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJlYXJoZW4iLCJleHAiOjE3NTkzMjU4MzQsImlhdCI6MTc1OTIzOTQzNH0.q6bIsuYjKktp9BTUXRpxciJQchdPJS_hI0ayb4s5OWg"

def fetch_and_decode_qr(api_url: str, token: str) -> str | None:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "image/png, image/*;q=0.8,*/*;q=0.5"
    }
    r = requests.get(api_url, headers=headers, timeout=15)
    r.raise_for_status()

    # Verify we actually got an image
    ctype = r.headers.get("Content-Type", "")
    if "image" not in ctype.lower():
        raise ValueError(f"Expected an image but got Content-Type: {ctype}")

    # Convert PNG bytes -> numpy array -> OpenCV image
    img_array = np.frombuffer(r.content, dtype=np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_GRAYSCALE)

    # Decode QR
    detector = cv2.QRCodeDetector()
    data, points, _ = detector.detectAndDecode(img)

    # If detection failed, try light preprocessing
    if not data:
        # Improve contrast / binarize to help the detector
        th = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                   cv2.THRESH_BINARY, 35, 10)
        data, points, _ = detector.detectAndDecode(th)

    return data or None

qr_string = fetch_and_decode_qr(API_URL, BEARER_TOKEN)
print("QR payload:", qr_string)
