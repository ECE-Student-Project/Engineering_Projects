#!/usr/bin/env python3
# ==============================================================================
# Appendix C.3 — Calibration Auto-Verification Script (Improved)
#
# Purpose:
#     Applies the computed calibration to live AprilTag detections to evaluate
#     real-time error in robot-frame coordinates. Includes:
#         - File safety checks
#         - Missing calib file detection
#         - Per-tag error overlay
#         - Mean error displayed in top-right
# ==============================================================================

import os
import sys
import yaml
import numpy as np
import cv2
import depthai as dai
from pupil_apriltags import Detector


# ------------------------------------------------------------------------------
# Helper: Load YAML safely from common paths
# ------------------------------------------------------------------------------
def safe_load_yaml(filename, description):
    search_paths = [
        filename,
        "./" + filename,
        "../" + filename,
        "/home/pi/" + filename,
    ]

    for path in search_paths:
        if os.path.exists(path):
            print(f"Loaded {description} from: {path}")
            with open(path, "r") as f:
                return yaml.safe_load(f)

    print(f"\n❌ ERROR: {description} '{filename}' NOT FOUND.\n")
    print("Looked in:")
    for path in search_paths:
        print(" -", path)

    print("\nFix:")
    print("  • Run apriltag_calibration.py first.")
    print("  • Make sure the YAML file is in the SAME folder as this script.\n")
    sys.exit(1)


# ------------------------------------------------------------------------------
# Load calibration & tag position files
# ------------------------------------------------------------------------------
calib = safe_load_yaml("camera_robot_calibration.yaml", "Calibration file")
config = safe_load_yaml("apriltag_known_positions.yaml", "Tag positions file")

Rmat = np.array(calib["rotation"])
tvec = np.array(calib["translation"])
TAG_SIZE = config["tag_size"]

# Convert YAML string keys to ints
known = {int(k): np.array(v) for k, v in config["tags"].items()}


# ------------------------------------------------------------------------------
# Camera intrinsic parameters (replace with real OAK-D intrinsics if known)
# ------------------------------------------------------------------------------
fx = fy = 450
cx = cy = 208


# ------------------------------------------------------------------------------
# AprilTag detector
# ------------------------------------------------------------------------------
detector = Detector(
    families="tag36h11",
    nthreads=2,
    quad_decimate=1.0,
    refine_edges=True
)


# ------------------------------------------------------------------------------
# DepthAI camera pipeline (RGB only)
# ------------------------------------------------------------------------------
pipeline = dai.Pipeline()

cam = pipeline.createColorCamera()
cam.setPreviewSize(416, 416)
cam.setResolution(dai.ColorCameraProperties.SensorResolution.THE_1080_P)
cam.setInterleaved(False)

xout = pipeline.createXLinkOut()
xout.setStreamName("rgb")
cam.preview.link(xout.input)

device = dai.Device(pipeline)
q_rgb = device.getOutputQueue("rgb", maxSize=4, blocking=False)


# ------------------------------------------------------------------------------
# Transform function: camera frame → robot frame
# ------------------------------------------------------------------------------
def cam_to_robot(Pc):
    return Rmat @ Pc + tvec


# ------------------------------------------------------------------------------
# Start Loop
# ------------------------------------------------------------------------------
print("\n===================================================")
print("      Calibration Auto-Check Running")
print("      Press 'q' to exit")
print("===================================================\n")

while True:
    # Get an RGB frame
    frame = q_rgb.get().getCvFrame()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect AprilTags
    detections = detector.detect(
        gray,
        estimate_tag_pose=True,
        camera_params=[fx, fy, cx, cy],
        tag_size=TAG_SIZE
    )

    frame_errors = []  # used for mean error this frame

    # ----------------------------------------------------------
    # Process each detected tag
    # ----------------------------------------------------------
    for det in detections:
        tag_id = det.tag_id

        if tag_id not in known:
            continue  # skip unknown tags

        Pc = det.pose_t.flatten()
        Pr_est = cam_to_robot(Pc)
        Pr_gt  = known[tag_id]

        # Euclidean error (mm)
        err_mm = np.linalg.norm(Pr_est - Pr_gt) * 1000.0
        frame_errors.append(err_mm)

        # Color by error severity
        if err_mm < 10:
            color = (0, 255, 0)      # green
        elif err_mm < 20:
            color = (0, 255, 255)    # yellow
        else:
            color = (0, 0, 255)      # red

        # Draw error text
        cv2.putText(frame,
                    f"ID {tag_id}: {err_mm:.1f} mm",
                    tuple(det.corners[0].astype(int)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, color, 2)

        # Draw outline around tag
        for i in range(4):
            c1 = tuple(det.corners[i].astype(int))
            c2 = tuple(det.corners[(i + 1) % 4].astype(int))
            cv2.line(frame, c1, c2, color, 2)

    # ----------------------------------------------------------
    # Display mean error top-right corner
    # ----------------------------------------------------------
    if len(frame_errors) > 0:
        mean_err = np.mean(frame_errors)
        txt = f"Mean Err: {mean_err:.1f} mm"
    else:
        txt = "Mean Err: ---"

    cv2.putText(frame, txt,
                (frame.shape[1] - 260, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9, (0, 255, 255), 2)

    # ----------------------------------------------------------
    # Show the window
    # ----------------------------------------------------------
    cv2.imshow("Calibration Auto-Check", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cv2.destroyAllWindows()

