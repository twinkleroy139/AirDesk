import io
import os
import ctypes
import time
from PIL import Image
import mss
import pyautogui

pyautogui.FAILSAFE = False

# Windows Low-Level Input Constants
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
KEYEVENTF_KEYUP = 0x0002

VK_MAP = {
    'win': 0x5B,
    'esc': 0x1B,
    'tab': 0x09,
    'backspace': 0x08,
    'enter': 0x0D,
    'space': 0x20,
    'up': 0x26,
    'down': 0x28,
    'left': 0x25,
    'right': 0x27
}

def send_native_key(vk_code):
    ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.02)
    ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)

class SystemController:

    @staticmethod
    def shutdown():
        os.system("shutdown /s /t 1")

    @staticmethod
    def restart():
        os.system("shutdown /r /t 1")

    @staticmethod
    def lock():
        ctypes.windll.user32.LockWorkStation()

    @staticmethod
    def capture_screen_bytes(quality=40):
        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                img.thumbnail((1280, 720))
                
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality=quality)
                return buffer.getvalue()
        except Exception:
            img = Image.new("RGB", (640, 360), color=(15, 15, 20))
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=20)
            return buffer.getvalue()

    @staticmethod
    def handle_input_event(data):
        event_type = data.get("type")
        
        if event_type == "mousemove":
            dx = int(data.get("dx", 0))
            dy = int(data.get("dy", 0))
            if dx != 0 or dy != 0:
                ctypes.windll.user32.mouse_event(MOUSEEVENTF_MOVE, dx, dy, 0, 0)

        elif event_type == "drag_move":
            dx = int(data.get("dx", 0))
            dy = int(data.get("dy", 0))
            if dx != 0 or dy != 0:
                pyautogui.dragRel(dx, dy, button='left', _pause=False)

        elif event_type == "drag_start":
            ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)

        elif event_type == "drag_end":
            ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)

        elif event_type == "direct_click":
            x_pct = data.get("x_pct", 0)
            y_pct = data.get("y_pct", 0)
            button = data.get("button", "left")
            
            screen_w, screen_h = pyautogui.size()
            target_x = int(x_pct * screen_w)
            target_y = int(y_pct * screen_h)
            
            pyautogui.moveTo(target_x, target_y, _pause=False)
            pyautogui.click(button=button, _pause=False)

        elif event_type == "click":
            button = data.get("button", "left")
            if button == "left":
                ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                time.sleep(0.02)
                ctypes.windll.user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            elif button == "right":
                ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTDOWN, 0, 0, 0, 0)
                time.sleep(0.02)
                ctypes.windll.user32.mouse_event(MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)

        elif event_type == "key_press":
            key = data.get("key")
            if key in VK_MAP:
                send_native_key(VK_MAP[key])
            elif key:
                pyautogui.press(key, _pause=False)

        elif event_type == "scroll":
            clicks = data.get("clicks", 0)
            pyautogui.scroll(clicks, _pause=False)
            
        elif event_type == "type_text":
            text = data.get("text", "")
            for char in text:
                vk = ctypes.windll.user32.VkKeyScanW(ord(char))
                if vk != -1:
                    send_native_key(vk & 0xFF)
                else:
                    pyautogui.write(char, interval=0.01)