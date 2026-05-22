from __future__ import annotations

import subprocess
import sys

commands = [
    [sys.executable, "-m", "uvicorn", "app.public_app:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
    [sys.executable, "-m", "uvicorn", "app.admin_app:app", "--host", "127.0.0.1", "--port", "8001", "--reload"],
]

processes = [subprocess.Popen(cmd) for cmd in commands]
try:
    for process in processes:
        process.wait()
except KeyboardInterrupt:
    for process in processes:
        process.terminate()
