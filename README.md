<div align="center">

# 🖥️ AirDesk

### Modern, High-Performance Local PC Remote Control System

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active_Development-success?style=for-the-badge)]()

**AirDesk** is a low-latency, mobile-responsive local remote control application. It allows you to control your PC mouse, keyboard, power actions, and local files directly from any phone, tablet, or web browser on your local Wi-Fi network.

</div>

---

## ✨ Key Features

* 📱 **Dedicated Touchpad & Gestures**: Smooth relative mouse pointer movement, precise tap-to-click, and double-tap & hold window dragging.
* ⚡ **Real-Time Screen Streaming**: Low-latency JPEG stream over WebSockets.
* ⌨️ **Hardware Keyboard & Controls**: Dedicated keypad panel (Win, Esc, Arrows, Del) and real-time text injection to target applications.
* 📁 **Remote File Manager**: Browse directory trees, upload files from mobile to PC, and download remote files with JWT authorization.
* ⚡ **System Actions**: Trigger Workstation Lock, System Shutdown, and System Restart instantly.
* 🔄 **Persistent Connection**: Auto-reconnecting WebSocket client designed for long-running local background sessions.

---

## 🛠️ Tech Stack

| Component | Technology Used |
| :--- | :--- |
| **Backend Framework** | [FastAPI](https://fastapi.tiangolo.com/) (Python) |
| **Real-Time Transport** | WebSockets (Asynchronous bi-directional stream) |
| **Input Simulation** | Windows C-API (`ctypes`), `pyautogui` |
| **Screen Capture** | `mss`, Pillow (`PIL`) |
| **Authentication** | OAuth2 Bearer Tokens via `python-jose` (JWT) |
| **Frontend UI** | HTML5, CSS3 (Flexbox/Grid), Vanilla JavaScript |

---

## 🚀 Quick Setup Guide

### 1. Prerequisites
* **Python 3.11+** installed on your Windows PC.
* Administrator PowerShell session (recommended for low-level input injection).

### 2. Installation & Configuration

Clone the repository and install dependencies:

```bash
git clone [https://github.com/twinkleroy139/AirDesk.git](https://github.com/twinkleroy139/AirDesk.git)
cd AirDesk
pip install -r backend/requirements.txt