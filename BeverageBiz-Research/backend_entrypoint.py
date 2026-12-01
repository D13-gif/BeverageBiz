from pathlib import Path
import sys

backend_directory = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(backend_directory))

from app.main import app
