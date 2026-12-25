# Automated Guided Vehicle (AGV) – Vision-Based Prototype

This repository contains Python/OpenCV experiments for a camera-guided vehicle. The main prototype detects a green path using HSV colour segmentation, estimates the path position, calculates steering corrections, and can send left/right motor PWM commands to an Arduino over serial. It also detects ArUco markers that represent locations or vehicle actions.

The repository includes individual camera, colour-detection, marker-generation, and marker-detection utilities as well as a combined vision-and-control script.

## Features

- Live webcam capture and image display.
- Adjustable HSV thresholds through OpenCV trackbars.
- Green path segmentation with morphological noise removal.
- Largest-contour selection and centroid calculation.
- Steering error and approximate steering-angle calculation.
- Proportional steering correction translated into left/right PWM values.
- Optional serial transmission of motor commands to an Arduino.
- ArUco marker detection using the OpenCV `DICT_4X4_50` dictionary.
- Marker IDs mapped to actions such as START, STOP, PICKUP, DROP, CHARGING, REDUCE SPEED, and destinations A/B.
- Flask camera-stream endpoint for sharing webcam frames over a local network.

## File Guide

| File | Description |
|---|---|
| `HSV_with_additional_features.py` | Most complete combined prototype: green-lane detection, adjustable HSV controls, centroid-based steering, PWM calculation, optional Arduino serial output, and ArUco marker labelling. |
| `hsv.py` | Standalone green-path detection and centroid visualisation with adjustable HSV trackbars. |
| `aruco_generate.py` | Generates printable ArUco marker images for IDs 0–7 in an `ArUco_Markers` folder. |
| `aruco_detector.py` | Detects the configured ArUco markers through the webcam and displays their mapped labels. |
| `camera_server.py` | Streams webcam frames as an MJPEG feed from a Flask application. |
| `cv.py` | Minimal webcam preview utility. |
| `webcam1.py` | Displays a cropped camera region and an approximate FPS counter. |

## How the Main Prototype Works

1. **Capture:** OpenCV reads frames from the default webcam.
2. **Marker recognition:** ArUco markers are detected and their IDs are displayed with the configured action labels.
3. **Region of interest:** The lower half of the frame is used for path detection.
4. **Colour segmentation:** The ROI is converted from BGR to HSV. Trackbar values define the lower and upper colour bounds.
5. **Noise filtering:** Morphological opening and closing reduce isolated noise and fill small gaps.
6. **Path localisation:** The largest contour above the minimum area threshold is selected and its centroid is calculated.
7. **Steering:** The horizontal difference between the centroid and camera centre is used as the steering error. A proportional correction adjusts left and right PWM values around a base speed.
8. **Output:** If serial communication is enabled, the script sends `left_pwm,right_pwm\n` to the Arduino. If no valid lane is detected, it sends zero PWM.

The current code displays and labels ArUco marker meanings; it does not yet implement a complete route planner or a state machine that executes every marker action.

## Requirements

- Python 3
- A working webcam
- OpenCV with the ArUco module (`opencv-contrib-python`)
- NumPy
- Optional: `pyserial` for Arduino communication
- Optional: Flask for the camera streaming utility

Install the Python packages:

```bash
python -m pip install opencv-contrib-python numpy pyserial flask
```

If you use a headless environment, note that the scripts rely on OpenCV GUI windows and a local camera, so they are intended to run on a desktop with camera access.

## Running the Scripts

Run commands from the repository directory.

**Combined lane-following and marker prototype**

```bash
python HSV_with_additional_features.py
```

**Standalone green-lane detection**

```bash
python hsv.py
```

**Generate printable markers**

```bash
python aruco_generate.py
```

**Detect markers**

```bash
python aruco_detector.py
```

**Start the webcam stream**

```bash
python camera_server.py
```

The camera server exposes the MJPEG stream at:

```
http://<computer-ip>:5000/video
```

For local testing, replace `<computer-ip>` with `127.0.0.1`. Ensure the computer and viewing device are on a network that permits access to port 5000.

## Arduino Serial Integration

In `HSV_with_additional_features.py`, set `SERIAL_PORT` to the correct serial port (for example, `COM5` on Windows) to enable output. Leave it as `None` to run vision processing and display PWM values without sending commands.

The receiving Arduino firmware must read newline-terminated comma-separated values in the format:

```text
left_pwm,right_pwm
```

The repository does not currently include the matching Arduino receiver sketch, motor-driver wiring diagram, or a complete hardware configuration. Confirm the receiver protocol and motor direction mapping before connecting motors.

## Calibration

- Print the generated ArUco markers at a clear, consistent size with a white border.
- Tune HSV trackbars under the actual lighting and floor conditions.
- Adjust the minimum contour area to reject reflections and small green objects.
- Tune `BASE_PWM`, `KP`, and `DEADBAND` gradually for the vehicle's weight and motor response.
- Test with the wheels raised or motors disconnected before floor testing.

## Limitations

- The lane detector relies on a green path and can be affected by lighting, shadows, reflections, and similarly coloured objects.
- The steering controller is a simple proportional correction, not a full navigation or motion-planning system.
- Marker detection currently provides labels; autonomous task execution for pickup, drop-off, charging, and destination routing remains future integration work.
- Hardware operation depends on a separately configured Arduino/motor-driver system.

## Future Improvements

- Add a documented Arduino receiver and motor-driver pinout.
- Implement a state machine for START, STOP, pickup, drop, charging, and destination markers.
- Add camera calibration and more robust path tracking.
- Record test runs and evaluate tracking error and response time.

## License

No license is currently specified.