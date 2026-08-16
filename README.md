<div align="center">

# 🖥️ AirDesk

### Modern Local PC Remote Control System with Mobile Hub

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production_Ready-success?style=for-the-badge)]()

**AirDesk** is a low-latency, mobile-responsive local PC remote control system. It allows you to control mouse movement, drag windows, type text, trigger system actions, manage files, and connect instantly via QR scanning over your local Wi-Fi network.

</div>

---

## ✨ Features

* 🖥️ **Host Connection Hub (`/dashboard`)**: Dedicated host UI displaying the live LAN IP, one-click copyable connection links, and an auto-generated QR code for instant mobile pairing.
* 📱 **Precision Trackpad & Window Dragging**: Fluid cursor control, buffered single tap-to-click, and double-tap & hold window dragging without title bar maximize conflicts.
* ⚡ **Live Screen Streaming**: Optimized low-latency JPEG screen capture delivered over WebSockets.
* ⌨️ **Virtual Keypad**: Direct hardware-level inputs including Windows key, Escape, Tab, Backspace, Arrow keys, and custom text injection.
* 📁 **Remote File Explorer**: Browse PC directories, upload files from your phone, and download PC files directly with JWT authentication.
* 🔒 **System Power Commands**: Instant Lock Workstation, Shutdown, and Restart actions.
* 💬 **Community Reviews & Ratings**: Integrated star-rating and feedback system for users who clone and run the project.

---

## 🛠️ Tech Stack

| Component | Technology |
| :--- | :--- |
| **Backend API** | [FastAPI](https://fastapi.tiangolo.com/) (Python 3.11+) |
| **Real-Time Streaming** | Asynchronous WebSockets |
| **Input Emulation** | Windows User32 C-API (`ctypes`) & `pyautogui` |
| **Screen Capture** | `mss`, Pillow (`PIL`) |
| **QR Code Engine** | `qrcode` |
| **Auth Security** | OAuth2 Bearer Tokens (`python-jose` JWT) |
| **Frontend** | HTML5, Modern CSS (Flexbox/Grid), Vanilla JavaScript |

---

## 🚀 Quick Setup Guide

### 1. Installation
Clone the repository and install the dependencies:

```bash
git clone [https://github.com/twinkleroy139/AirDesk.git](https://github.com/twinkleroy139/AirDesk.git)
cd AirDesk
pip install -r backend/requirements.txt