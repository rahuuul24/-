"""
Render wrapper for VEX PANEL STORE.
The original VEX_PANEL_STORE-1.py remains unchanged.
"""
import os
import sys
import time
import signal
import atexit
import threading
import subprocess
from flask import Flask, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_FILE = os.path.join(BASE_DIR, "VEX_PANEL_STORE-1.py")

app = Flask(__name__)
bot_process = None
stop_event = threading.Event()
process_lock = threading.Lock()


def start_bot():
    global bot_process
    with process_lock:
        if bot_process is not None and bot_process.poll() is None:
            return
        if not os.path.isfile(BOT_FILE):
            print(f"ERROR: Bot file not found: {BOT_FILE}", flush=True)
            return
        print(f"Starting Telegram bot: {BOT_FILE}", flush=True)
        bot_process = subprocess.Popen([sys.executable, BOT_FILE], cwd=BASE_DIR)


def monitor_bot():
    while not stop_event.is_set():
        start_bot()
        stop_event.wait(5)


@app.get("/")
def home():
    return "VEX PANEL STORE bot service is running.", 200


@app.get("/health")
def health():
    running = bot_process is not None and bot_process.poll() is None
    return jsonify(status="ok", telegram_bot_process="running" if running else "stopped"), 200 if running else 503


def shutdown(*_args):
    stop_event.set()
    with process_lock:
        if bot_process is not None and bot_process.poll() is None:
            print("Stopping Telegram bot process...", flush=True)
            bot_process.terminate()
            try:
                bot_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                bot_process.kill()


atexit.register(shutdown)
signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

if __name__ == "__main__":
    if not os.path.isfile(BOT_FILE):
        raise SystemExit(f"Missing {BOT_FILE}. Upload it beside render_start.py.")
    threading.Thread(target=monitor_bot, daemon=True).start()
    port = int(os.environ.get("PORT", "10000"))
    app.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)
