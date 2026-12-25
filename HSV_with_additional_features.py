
import cv2
import numpy as np
import math
import time

# ==========================================
# 1. WEBCAM INITIALIZATION
# ==========================================

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam")

# ==========================================
# 2. ARUCO INITIALIZATION
# ==========================================

aruco_dict = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_50
)

parameters = cv2.aruco.DetectorParameters()

detector = cv2.aruco.ArucoDetector(
    aruco_dict, parameters
)

marker_functions = {
    0: "START",
    1: "STOP",
    2: "PICKUP STATION",
    3: "DROP STATION",
    4: "CHARGING STATION",
    5: "REDUCE SPEED",
    6: "DESTINATION A",
    7: "DESTINATION B"
}

# ==========================================
# 3. HSV TRACKBAR INITIALIZATION
# ==========================================

cv2.namedWindow("HSV Controls")

cv2.createTrackbar("H Min", "HSV Controls", 29, 179, lambda x: None)
cv2.createTrackbar("H Max", "HSV Controls", 86, 179, lambda x: None)

cv2.createTrackbar("S Min", "HSV Controls", 41, 255, lambda x: None)
cv2.createTrackbar("S Max", "HSV Controls", 231, 255, lambda x: None)

cv2.createTrackbar("V Min", "HSV Controls", 59, 255, lambda x: None)
cv2.createTrackbar("V Max", "HSV Controls", 217, 255, lambda x: None)

# ==========================================
# 4. LANE DETECTION PARAMETERS
# ==========================================

kernel = np.ones((5, 5), np.uint8)

minimum_area = 300

previous_centroid = None

# ==========================================
# 5. MOTOR PWM PARAMETERS
# ==========================================

BASE_PWM = 150

KP = 0.35

MAX_PWM = 255
MIN_PWM = 0

DEADBAND = 8

# ==========================================
# 6. OPTIONAL ARDUINO SERIAL CONNECTION
# ==========================================

# Set to your Arduino COM port to enable serial.
# Example: SERIAL_PORT = "COM5"
# Keep None if you only want to view PWM values.

SERIAL_PORT = None
BAUD_RATE = 9600

arduino = None

if SERIAL_PORT is not None:
    import serial

    arduino = serial.Serial(
        SERIAL_PORT,
        BAUD_RATE,
        timeout=0.1
    )

    time.sleep(2)

# ==========================================
# 7. MAIN PROGRAM
# ==========================================

try:

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        height, width = frame.shape[:2]

        display = frame.copy()

        # ==================================
        # CAMERA CENTRE
        # ==================================

        camera_centre_x = width // 2
        camera_centre_y = height // 2

        cv2.line(
            display,
            (camera_centre_x, 0),
            (camera_centre_x, height),
            (255, 0, 0),
            2
        )

        cv2.circle(
            display,
            (camera_centre_x, camera_centre_y),
            6,
            (255, 0, 0),
            -1
        )

        # ==================================
        # 8. ARUCO MARKER DETECTION
        # ==================================

        corners, ids, rejected = detector.detectMarkers(frame)

        if ids is not None:

            for i in range(len(ids)):

                marker_id = int(ids[i][0])

                if marker_id in marker_functions:

                    function = marker_functions[marker_id]

                    cv2.aruco.drawDetectedMarkers(
                        display,
                        [corners[i]]
                    )

                    c = corners[i][0]

                    marker_cx = int(np.mean(c[:, 0]))
                    marker_cy = int(np.mean(c[:, 1]))

                    label = f"ID: {marker_id} - {function}"

                    cv2.putText(
                        display,
                        label,
                        (marker_cx - 100, marker_cy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

        # ==================================
        # 9. GREEN LANE DETECTION
        # ==================================

        roi_y = height // 2

        roi = frame[roi_y:height, :]

        roi_height = roi.shape[0]

        hsv = cv2.cvtColor(
            roi,
            cv2.COLOR_BGR2HSV
        )

        lower = np.array([
            cv2.getTrackbarPos("H Min", "HSV Controls"),
            cv2.getTrackbarPos("S Min", "HSV Controls"),
            cv2.getTrackbarPos("V Min", "HSV Controls")
        ])

        upper = np.array([
            cv2.getTrackbarPos("H Max", "HSV Controls"),
            cv2.getTrackbarPos("S Max", "HSV Controls"),
            cv2.getTrackbarPos("V Max", "HSV Controls")
        ])

        mask = cv2.inRange(
            hsv,
            lower,
            upper
        )

        # Remove noise
        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel,
            iterations=1
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            kernel,
            iterations=2
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        centroid_found = False

        isolated = np.zeros_like(roi)

        majority_mask = np.zeros_like(mask)

        # ==================================
        # 10. CENTROID CALCULATION
        # ==================================

        if contours:

            largest = max(
                contours,
                key=cv2.contourArea
            )

            area = cv2.contourArea(largest)

            if area > minimum_area:

                cv2.drawContours(
                    majority_mask,
                    [largest],
                    -1,
                    255,
                    cv2.FILLED
                )

                isolated = cv2.bitwise_and(
                    roi,
                    roi,
                    mask=majority_mask
                )

                cv2.drawContours(
                    display,
                    [largest + np.array([0, roi_y])],
                    -1,
                    (0, 255, 0),
                    2
                )

                moments = cv2.moments(largest)

                if moments["m00"] != 0:

                    cx = int(
                        moments["m10"] / moments["m00"]
                    )

                    cy = int(
                        moments["m01"] / moments["m00"]
                    )

                    # Convert ROI Y to full image Y
                    centroid_x = cx
                    centroid_y = cy + roi_y

                    centroid_found = True

                    # Draw centroid
                    cv2.circle(
                        display,
                        (centroid_x, centroid_y),
                        8,
                        (0, 0, 255),
                        -1
                    )

                    # ==================================
                    # 11. STEERING ANGLE CALCULATION
                    # ==================================

                    error = centroid_x - camera_centre_x

                    angle = math.degrees(
                        math.atan2(error, roi_height)
                    )

                    # ==================================
                    # 12. PWM CALCULATION
                    # ==================================

                    if abs(error) < DEADBAND:
                        correction = 0
                    else:
                        correction = KP * error

                    left_pwm = int(
                        np.clip(
                            BASE_PWM + correction,
                            MIN_PWM,
                            MAX_PWM
                        )
                    )

                    right_pwm = int(
                        np.clip(
                            BASE_PWM - correction,
                            MIN_PWM,
                            MAX_PWM
                        )
                    )

                    # ==================================
                    # 13. DISPLAY INFORMATION
                    # ==================================

                    cv2.putText(
                        display,
                        f"Centroid: ({centroid_x}, {centroid_y})",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                    cv2.putText(
                        display,
                        f"Camera Centre: {camera_centre_x}",
                        (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                    cv2.putText(
                        display,
                        f"Error: {error} px",
                        (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        display,
                        f"Steering Angle: {angle:.2f} deg",
                        (10, 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        display,
                        f"Left PWM: {left_pwm}",
                        (10, 150),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        display,
                        f"Right PWM: {right_pwm}",
                        (10, 180),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

                    # Print values in terminal
                    print(
                        f"Centroid: {centroid_x} | "
                        f"Camera Centre: {camera_centre_x} | "
                        f"Angle: {angle:.2f} | "
                        f"Left PWM: {left_pwm} | "
                        f"Right PWM: {right_pwm}"
                    )

                    # ==================================
                    # 14. SEND PWM TO ARDUINO
                    # ==================================

                    if arduino is not None:

                        command = f"{left_pwm},{right_pwm}\n"

                        arduino.write(
                            command.encode()
                        )

        # ==================================
        # 15. NO LANE DETECTED
        # ==================================

        if not centroid_found:

            left_pwm = 0
            right_pwm = 0

            cv2.putText(
                display,
                "GREEN LANE NOT DETECTED",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            cv2.putText(
                display,
                "Left PWM: 0 | Right PWM: 0",
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            if arduino is not None:
                arduino.write(b"0,0\n")

        # ==================================
        # 16. DISPLAY WINDOWS
        # ==================================

        cv2.imshow(
            "Green Lane + ArUco + Steering",
            display
        )

        cv2.imshow(
            "Green Lane Only",
            isolated
        )

        cv2.imshow(
            "Filtered Mask",
            majority_mask
        )

        # Display HSV values
        values = np.zeros(
            (120, 520, 3),
            dtype=np.uint8
        )

        cv2.putText(
            values,
            f"Lower HSV: {lower.tolist()}",
            (10, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.putText(
            values,
            f"Upper HSV: {upper.tolist()}",
            (10, 85),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("HSV Values", values)

        # Press Q to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:

    cap.release()

    if arduino is not None:
        arduino.write(b"0,0\n")
        arduino.close()

    cv2.destroyAllWindows()

    print("Program terminated")
