
import cv2
import os

# Create folder
os.makedirs("ArUco_Markers", exist_ok=True)

# Select ArUco dictionary
aruco_dict = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_50
)

# Generate IDs 0 to 7
for marker_id in range(8):

    marker = cv2.aruco.generateImageMarker(
        aruco_dict,
        marker_id,
        500
    )

    # Add white border
    marker = cv2.copyMakeBorder(
        marker,
        50, 50, 50, 50,
        cv2.BORDER_CONSTANT,
        value=255
    )

    # Save image
    filename = f"ArUco_Markers/ID_{marker_id}.png"

    cv2.imwrite(filename, marker)

    print(f"Generated ArUco ID: {marker_id}")

print("Successfully generated all 8 markers!")
