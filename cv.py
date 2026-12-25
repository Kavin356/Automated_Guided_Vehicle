
import cv2

# Open laptop webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Webcam not detected!")
    exit()

print("Webcam started successfully!")
print("Press 'q' to close the webcam.")

while True:

    # Capture frame
    ret, frame = cap.read()

    if not ret:
        print("Failed to capture video")
        break

    # Display webcam video
    cv2.imshow("Laptop Webcam", frame)

    # Press q to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release webcam
cap.release()
cv2.destroyAllWindows()
