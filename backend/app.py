import os
import json
import socket
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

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

class AuthModel(BaseModel):
    username: str
    password: str

# Pull from environment or fallback to defaults
ADMIN_USER = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASSWORD", "airdesk123")

@app.get("/", response_class=HTMLResponse)
def read_root():
    if not INDEX_PATH.exists():
        return f"<h2 style='color:red;'>File Error: index.html not found at path: {INDEX_PATH}</h2>"
    
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        content = f.read()
        if not content.strip():
            return "<h2 style='color:red;'>File Error: index.html is EMPTY!</h2>"
        return content

@app.get("/api/info")
def get_server_info():
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return {"hostname": hostname, "local_ip": local_ip, "port": 5000}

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
        print("Client disconnected from WebSocket")