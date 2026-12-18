import subprocess
from pathlib import Path

def start():
    BASE_DIR = Path(__file__).resolve().parent.parent
    # アプリフォルダ
    APP_PATH = BASE_DIR 

    subprocess.run(["uv", "run", "streamlit", "run", "main.py"], cwd=f'{APP_PATH}/chart')
