import os


# En Android cambia localhost por la IP LAN del computador que ejecuta FastAPI.
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8765").rstrip("/")
REQUEST_TIMEOUT = 15
