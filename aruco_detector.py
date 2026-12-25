
import cv2
import numpy as np

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Could not open webcam")

# ArUco dictionary
aruco_dict = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_50
)

# Detector parameters
parameters = cv2.aruco.DetectorParameters()

# Create detector
detector = cv2.aruco.ArucoDetector(
    aruco_dict, parameters
)

# ID and function mapping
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

print("ArUco Detector Started")
print("Press Q to exit")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # Detect markers
    corners, ids, rejected = detector.detectMarkers(frame)

    if ids is not None:

        for i in range(len(ids)):

            marker_id = int(ids[i][0])

            if marker_id in marker_functions:

                function = marker_functions[marker_id]

                # Draw marker boundary
                cv2.aruco.drawDetectedMarkers(
                    frame, [corners[i]]
                )

                # Find marker centre
                c = corners[i][0]

                cx = int(np.mean(c[:, 0]))
                cy = int(np.mean(c[:, 1]))

                # Display ID and function
                label = f"ID: {marker_id} - {function}"

                cv2.putText(
                    frame,
                    label,
                    (cx - 100, cy - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 0),
                    2
                )

                # Mark centre
                cv2.circle(
                    frame,
                    (cx, cy),
                    5,
                    (0, 0, 255),
                    -1
                )

                print(f"Detected: {label}")

    # Display output
    cv2.imshow("ArUco ID and Function Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
