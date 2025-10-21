from flask import Flask , request, redirect, url_for, send_file, render_template, abort, jsonify
import os
import uuid
import shutil
import time
import threading
from yt_download import baixar_audio



app = Flask(__name__)

# Diretório temporário para downloads
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

progress_data = {}  # dicionário com status dos downloads


@app.route("/start_download", methods=["POST"])
def start_download():
    url = (request.form.get("url") or "").strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        return jsonify({"error": "URL inválida"}), 400

    task_id = uuid.uuid4().hex
    progress_data[task_id] = "0%"
    thread = threading.Thread(target=baixar_audio, args=(url, task_id))
    thread.start()
    return jsonify({"task_id": task_id})

@app.route("/progress/<task_id>")
def progress(task_id):
    prog = progress_data.get(task_id, None)
    if prog is None:
        return jsonify({"status": "unknown"})
    if isinstance(prog, str):
        return jsonify({"status": "downloading", "progress": prog})
    if isinstance(prog, dict) and prog.get("status") == "done":
        return jsonify({"status": "done"})
    if isinstance(prog, dict) and prog.get("status") == "error":
        return jsonify({"status": "error", "message": prog["message"]})
    return jsonify({"status": "downloading", "progress": "0%"})

@app.route("/", methods=["GET"])
def hello_world():
    return render_template('index.html')

@app.route("/download/<task_id>")
def download_file(task_id):
    prog = progress_data.get(task_id)
    if not isinstance(prog, dict) or prog.get("status") != "done":
        return "Arquivo não disponível.", 404

    file_path = prog["file"]
    try:
        return send_file(file_path, as_attachment=True)
    finally:
        try:
            del progress_data[task_id]
        except Exception:
            pass

    '''url = (request.form.get("url") or "").strip()
    file = baixar_audio(url)
    return_data = send_file(file, as_attachment=True)
    return return_data'''