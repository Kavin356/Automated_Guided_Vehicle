import cv2
from flask import Flask, Response

app = Flask(__name__)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    raise RuntimeError("Laptop camera not detected")

def generate_frames():
    while True:
        success, frame = camera.read()

        if not success:
            break

        ret, buffer = cv2.imencode(
            '.jpg', frame,
            [cv2.IMWRITE_JPEG_QUALITY, 80]
        )

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n'
            + frame_bytes + b'\r\n'
        )

@app.route('/video')
def video():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/')
def home():
    return "Laptop Camera Server Running!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)