#!/usr/bin/env python3
# ==============================================================================
# Appendix C.1 — AprilTag Detector Script..
# Purpose:
#     Detects AprilTags using the OAK-D RGB camera and estimates tag poses
#     in the camera coordinate frame.
# ==============================================================================

import depthai as dai
import cv2
import numpy as np
from pupil_apriltags import Detector

fx = 450
fy = 450
cx = 208
cy = 208

detector = Detector(families="tag36h11")

pipeline = dai.Pipeline()
cam = pipeline.createColorCamera()
cam.setPreviewSize(416, 416)
cam.setResolution(dai.ColorCameraProperties.SensorResolution.THE_1080_P)
cam.setInterleaved(False)

xout = pipeline.createXLinkOut()
xout.setStreamName("rgb")
cam.preview.link(xout.input)

device = dai.Device(pipeline)
q_rgb = device.getOutputQueue("rgb")

print("AprilTag detector running...")

while True:
    frame = q_rgb.get().getCvFrame()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    results = detector.detect(
        gray,
        estimate_tag_pose=True,
        camera_params=[fx, fy, cx, cy],
        tag_size=0.048  # Adjust to real printed size
    )

    for det in results:
        tag_id = det.tag_id
        t = det.pose_t.flatten()

        cv2.putText(frame, f"ID:{tag_id} Pos:{t}", (10,30+30*tag_id),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

        for idx in range(4):
            p1 = det.corners[idx].astype(int)
            p2 = det.corners[(idx+1)%4].astype(int)
            cv2.line(frame, tuple(p1), tuple(p2), (0,255,0), 2)

    cv2.imshow("AprilTag Detector", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cv2.destroyAllWindows()
