import os
import json
import socket
import io
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, Response
from pydantic import BaseModel
import qrcode

from system_ops import SystemController
from auth import create_access_token, get_current_user, verify_token

app = FastAPI(title="AirDesk Local Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "frontend" / "index.html"
DASHBOARD_PATH = BASE_DIR / "frontend" / "dashboard.html"
REVIEWS_FILE = BASE_DIR / "backend" / "reviews.json"

class AuthModel(BaseModel):
    username: str
    password: str

class ReviewModel(BaseModel):
    author: str
    rating: int
    comment: str

ADMIN_USER = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASSWORD", "airdesk123")

def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

@app.on_event("startup")
def print_startup_banner():
    ip = get_lan_ip()
    port = 5000
    print("\n" + "=" * 55)
    print("🚀 AirDesk Server Live!")
    print(f"📱 Remote Controller:  http://{ip}:{port}")
    print(f"🖥️ PC Host Hub (QR):   http://localhost:{port}/dashboard")
    print("=" * 55 + "\n")

# Main Remote Control Interface (untouched original index.html)
@app.get("/", response_class=HTMLResponse)
def read_root():
    if not INDEX_PATH.exists():
        return f"<h2 style='color:red;'>File Error: index.html not found</h2>"
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        return f.read()

# Dedicated PC Connection Hub (QR + Share Link + Reviews)
@app.get("/dashboard", response_class=HTMLResponse)
def read_dashboard():
    if not DASHBOARD_PATH.exists():
        return f"<h2 style='color:red;'>File Error: dashboard.html not found</h2>"
    with open(DASHBOARD_PATH, "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/info")
def get_server_info():
    ip = get_lan_ip()
    return {"local_ip": ip, "port": 5000, "url": f"http://{ip}:5000"}

@app.get("/api/qr")
def generate_qr():
    url = f"http://{get_lan_ip()}:5000"
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(content=buf.getvalue(), media_type="image/png")

# --- Community Reviews ---
@app.get("/api/reviews")
def get_reviews():
    if not REVIEWS_FILE.exists():
        return []
    try:
        with open(REVIEWS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

@app.post("/api/reviews")
def add_review(data: ReviewModel):
    reviews = []
    if REVIEWS_FILE.exists():
        try:
            with open(REVIEWS_FILE, "r", encoding="utf-8") as f:
                reviews = json.load(f)
        except Exception:
            reviews = []

    new_entry = {
        "author": data.author.strip() or "Anonymous User",
        "rating": max(1, min(5, data.rating)),
        "comment": data.comment.strip(),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    reviews.insert(0, new_entry)
    
    with open(REVIEWS_FILE, "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=2)
        
    return {"status": "success", "review": new_entry}

@app.post("/api/login")
def login(data: AuthModel):
    if data.username == ADMIN_USER and data.password == ADMIN_PASS:
        token = create_access_token({"sub": data.username})
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=400, detail="Incorrect username or password")

# --- System Commands ---
@app.post("/api/system/shutdown")
def shutdown(user: dict = Depends(get_current_user)):
    SystemController.shutdown()
    return {"status": "Shutdown initiated"}

@app.post("/api/system/restart")
def restart(user: dict = Depends(get_current_user)):
    SystemController.restart()
    return {"status": "Restart initiated"}

@app.post("/api/system/lock")
def lock(user: dict = Depends(get_current_user)):
    SystemController.lock()
    return {"status": "System locked"}

# --- File Explorer & Transfer ---
@app.get("/api/files")
def list_files(path: str = "C:\\", user: dict = Depends(get_current_user)):
    try:
        items = []
        for entry in os.scandir(path):
            items.append({
                "name": entry.name,
                "is_dir": entry.is_dir(),
                "path": entry.path,
                "size": entry.stat().st_size if not entry.is_dir() else 0
            })
        return {"current_path": path, "items": items}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/files/download")
def download_file(path: str, user: dict = Depends(get_current_user)):
    file_path = Path(path)
    if not file_path.exists() or file_path.is_dir():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=str(file_path), filename=file_path.name)

@app.post("/api/files/upload")
async def upload_file(target_dir: str = "C:\\", file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    try:
        target_path = Path(target_dir) / file.filename
        with open(target_path, "wb") as f:
            content = await file.read()
            f.write(content)
        return {"status": "uploaded", "filename": file.filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- WebSocket Stream & Real-time Input Control ---
@app.websocket("/ws/control")
async def websocket_control(websocket: WebSocket, token: str):
    try:
        verify_token(token)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()
    try:
        while True:
            data_str = await websocket.receive_text()
            data = json.loads(data_str)
            
            if data.get("type") == "request_frame":
                frame_bytes = SystemController.capture_screen_bytes(quality=40)
                await websocket.send_bytes(frame_bytes)
            else:
                SystemController.handle_input_event(data)
                
    except WebSocketDisconnect:
        pass