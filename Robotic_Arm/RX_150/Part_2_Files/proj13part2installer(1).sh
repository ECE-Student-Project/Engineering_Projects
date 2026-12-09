#!/bin/bash
# ==============================================================================
# Appendix B — AprilTag Calibration Dependency Installer
# Project: Fixed-Camera to Robot-Base Calibration Using AprilTags
# File: proj13part2installer.sh
# Author: EE Student
# Date: 25 NOV 2025
# Version: 1.0
#
# Purpose:
#     This script installs all software dependencies required for the AprilTag-
#     based fixed-camera calibration system, including:
#       • AprilTag detection (pupil-apriltags)
#       • DepthAI drivers for the OAK-D camera
#       • Python scientific computing packages
#       • OpenCV for image processing
#       • YAML I/O, numerical solvers, SVD libraries
#
# Supported OS:
#     • Raspberry Pi OS (64-bit recommended)
#     • Ubuntu 20.04+
#     • Debian Linux
#
# Usage:
#     1) Make executable:
#            chmod +x create_apriltag_calibration_installer.sh
#     2) Run:
#            ./create_apriltag_calibration_installer.sh
#
# Output:
#     Installs all required packages and prints versions of:
#       - OpenCV
#       - NumPy
#       - DepthAI
#       - pupil-apriltags
#
# Notes:
#     - Requires Internet connection for pip and apt package retrieval.
#     - Automatically installs Myriad-X USB udev rules for DepthAI.
# ==============================================================================

set -e

echo "=========================================================="
echo "  🔧 AprilTag Camera–Robot Calibration Installer"
echo "  (Appendix B — Dependency Installation Script)"
echo "=========================================================="

echo "Updating system packages..."
sudo apt update
sudo apt upgrade -y

echo "----------------------------------------------------------"
echo "📦 Installing system-level dependencies"
echo "----------------------------------------------------------"

sudo apt install -y \
    python3 \
    python3-pip \
    python3-dev \
    python3-numpy \
    python3-opencv \
    python3-yaml \
    python3-venv \
    build-essential \
    cmake \
    libeigen3-dev \
    libatlas-base-dev \
    libopenblas-dev \
    liblapack-dev \
    libjpeg-dev \
    libtiff5 \
    libpng-dev \
    libglib2.0-dev \
    libgl1-mesa-glx \
    git \
    curl \
    unzip

echo "----------------------------------------------------------"
echo "⬆️ Upgrading pip & setuptools"
echo "----------------------------------------------------------"

pip3 install --upgrade pip setuptools wheel

echo "----------------------------------------------------------"
echo "📦 Installing Python dependencies"
echo "----------------------------------------------------------"

pip3 install \
    numpy \
    scipy \
    PyYAML \
    matplotlib \
    tqdm

echo "----------------------------------------------------------"
echo "📷 Installing DepthAI + udev rules"
echo "----------------------------------------------------------"

pip3 install depthai

# Create udev rules for Myriad-X devices
sudo bash -c 'cat <<EOF >/etc/udev/rules.d/99-depthai-usb.rules
# DepthAI / Myriad-X USB access rules
SUBSYSTEM=="usb", ATTR{idVendor}=="03e7", MODE="0666"
SUBSYSTEM=="usb", ATTR{idVendor}=="03e7", GROUP="plugdev"
EOF'

sudo udevadm control --reload-rules
sudo udevadm trigger

echo "----------------------------------------------------------"
echo "🏷️ Installing pupil-apriltags"
echo "----------------------------------------------------------"

pip3 install pupil-apriltags

echo "----------------------------------------------------------"
echo "🧪 Verifying installations"
echo "----------------------------------------------------------"

python3 - << 'EOF'
import cv2, numpy, yaml, depthai, pupil_apriltags
print("--------------------------------------------------")
print("Verification Summary")
print("--------------------------------------------------")
print("OpenCV version:        ", cv2.__version__)
print("NumPy version:         ", numpy.__version__)
print("DepthAI version:       ", depthai.__version__)
print("pupil_apriltags:       OK (import successful)")
print("--------------------------------------------------")
EOF

echo "----------------------------------------------------------"
echo "🎉 Installation complete!"
echo "You can now run:"
echo "    python3 apriltag_detector.py"
echo "    python3 apriltag_calibration.py"
echo "    python3 calibration_auto_check.py"
echo "----------------------------------------------------------"
