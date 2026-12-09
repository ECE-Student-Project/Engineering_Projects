#!/usr/bin/env python3
import yaml
import numpy as np
import cv2
from pupil_apriltags import Detector
import depthai as dai
from scipy.spatial.transform import Rotation as R
import time

with open("apriltag_known_positions.yaml") as f:
    cfg = yaml.safe_load(f)

TAG_SIZE = cfg["tag_size"]
known_positions = cfg["tags"]

fx = fy = 450
cx = cy = 208

detector = Detector(families="tag36h11")

pipeline = dai.Pipeline()
cam = pipeline.createColorCamera()
cam.setPreviewSize(416,416)
cam.setResolution(dai.ColorCameraProperties.SensorResolution.THE_1080_P)

xout = pipeline.createXLinkOut()
xout.setStreamName("rgb")
cam.preview.link(xout.input)

device = dai.Device(pipeline)
q_rgb = device.getOutputQueue("rgb")

samples_needed = 30
samples_cam = {tid: [] for tid in known_positions}

print("Collecting calibration samples... keep camera & tags still for ~10 seconds.")

start = time.time()

while True:
    frame = q_rgb.get().getCvFrame()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    dets = detector.detect(
        gray,
        estimate_tag_pose=True,
        camera_params=[fx,fy,cx,cy],
        tag_size=TAG_SIZE
    )

    for det in dets:
        if det.tag_id in samples_cam:
            samples_cam[det.tag_id].append(det.pose_t.flatten())

    total = sum(len(v) for v in samples_cam.values())
    cv2.putText(frame, f"Samples: {total}", (10,30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0),2)

    cv2.imshow("Collecting Samples", frame)
    if cv2.waitKey(1)==ord('q'):
        break

    if all(len(v)>=samples_needed for v in samples_cam.values()):
        break

cv2.destroyAllWindows()
print("Computing calibration...")

Pc = []
Pr = []

for tid, vals in samples_cam.items():
    for p in vals:
        Pc.append(p)
        Pr.append(known_positions[tid])

Pc = np.array(Pc)
Pr = np.array(Pr)

Cc = Pc.mean(axis=0)
Cr = Pr.mean(axis=0)

Pc_c = Pc - Cc
Pr_c = Pr - Cr

H = Pc_c.T @ Pr_c
U,S,Vt = np.linalg.svd(H)
Rmat = Vt.T @ U.T
if np.linalg.det(Rmat) < 0:
    Vt[-1,:] *= -1
    Rmat = Vt.T @ U.T

tvec = Cr - Rmat @ Cc

rot_obj = R.from_matrix(Rmat)
euler = rot_obj.as_euler("xyz", degrees=True).tolist()

# ========== Error metrics ==========
errors = []
for p_cam, p_gt in zip(Pc, Pr):
    p_est = Rmat @ p_cam + tvec
    errors.append(np.linalg.norm(p_est - p_gt))

out = {
    "rotation": Rmat.tolist(),
    "translation": tvec.tolist(),
    "euler_xyz_deg": euler,
    "samples": {k:len(v) for k,v in samples_cam.items()},
    "error_mean_m": float(np.mean(errors)),
    "error_max_m": float(np.max(errors)),
    "timestamp": time.ctime(),
    "tag_size": TAG_SIZE
}

with open("camera_robot_calibration.yaml","w") as f:
    yaml.dump(out,f)

print("\nCalibration complete → camera_robot_calibration.yaml\n")



