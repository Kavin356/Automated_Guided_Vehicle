import cv2
import numpy as np

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam")

cv2.namedWindow("HSV Controls")
cv2.createTrackbar("H Min", "HSV Controls", 29, 179, lambda x: None)
cv2.createTrackbar("H Max", "HSV Controls", 86, 179, lambda x: None)
cv2.createTrackbar("S Min", "HSV Controls", 41, 255, lambda x: None)
cv2.createTrackbar("S Max", "HSV Controls", 231, 255, lambda x: None)
cv2.createTrackbar("V Min", "HSV Controls", 59, 255, lambda x: None)
cv2.createTrackbar("V Max", "HSV Controls", 217, 255, lambda x: None)

kernel = np.ones((5, 5), np.uint8)
previous_centroid = None
minimum_area = 300

try:
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        # Use the lower part of the camera image.
        roi = frame[240:480, :]
        if roi.size == 0:
            break

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

        lower = np.array([
            cv2.getTrackbarPos("H Min", "HSV Controls"),
            cv2.getTrackbarPos("S Min", "HSV Controls"),
            cv2.getTrackbarPos("V Min", "HSV Controls"),
        ])
        upper = np.array([
            cv2.getTrackbarPos("H Max", "HSV Controls"),
            cv2.getTrackbarPos("S Max", "HSV Controls"),
            cv2.getTrackbarPos("V Max", "HSV Controls"),
        ])

        # Detect green and clean small noise.
        mask = cv2.inRange(hsv, lower, upper)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        majority_mask = np.zeros_like(mask)
        isolated = np.zeros_like(roi)
        display = roi.copy()
        centroid_found = False

        if contours:
            largest = max(contours, key=cv2.contourArea)

            if cv2.contourArea(largest) > minimum_area:
                # Keep only the largest connected green region.
                cv2.drawContours(
                    majority_mask, [largest], -1, 255, thickness=cv2.FILLED
                )
                isolated = cv2.bitwise_and(roi, roi, mask=majority_mask)
                cv2.drawContours(display, [largest], -1, (0, 255, 0), 2)

                # Calculate and display the centroid.
                moments = cv2.moments(largest)
                if moments["m00"] != 0:
                    cx = int(moments["m10"] / moments["m00"])
                    cy = int(moments["m01"] / moments["m00"])
                    centroid_found = True

                    cv2.circle(display, (cx, cy), 7, (0, 0, 255), -1)
                    cv2.putText(
                        display,
                        f"Centroid: x={cx}, y={cy}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 255),
                        2,
                    )

                    current_centroid = (cx, cy)
                    if current_centroid != previous_centroid:
                        print(f"Centroid: x={cx}, y={cy}")
                        previous_centroid = current_centroid

        if not centroid_found:
            previous_centroid = None
            cv2.putText(
                display,
                "Green path not detected",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2,
            )

        # Display the active HSV limits in a separate window.
        values = np.zeros((120, 520, 3), dtype=np.uint8)
        cv2.putText(
            values, f"Lower HSV: {lower.tolist()}", (10, 45),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
        )
        cv2.putText(
            values, f"Upper HSV: {upper.tolist()}", (10, 85),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2
        )

        cv2.imshow("Green Lane and Centroid", display)
        cv2.imshow("Green Lane Only", isolated)
        cv2.imshow("Filtered Mask - Main Region Only", majority_mask)
        cv2.imshow("HSV Values", values)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()