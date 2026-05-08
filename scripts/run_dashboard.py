import os
import sys
import subprocess

if __name__ == "__main__":
    subprocess.run(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "src/dashboard/app.py"
        ]
    )