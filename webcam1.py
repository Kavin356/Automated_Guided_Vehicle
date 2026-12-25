import cv2, time
cap = cv2.VideoCapture(0)
to = time.time()
while True:
    ok, frame = cap.read()
    if not ok: break
    roi = frame [240:480, :]
    
    fps = 1 / (time.time()- to); to = time.time() 
    cv2.putText ( roi, f'{fps: .0f} FPS', (10, 30),cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow('ROI', roi)
    if cv2.waitKey(1)== ord('q'): break
cap.release()