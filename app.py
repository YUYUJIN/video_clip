import json
import os
import subprocess
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from extend_option import get_available_options, run_option

app = Flask(__name__)

RECORDINGS_DIR = os.path.join(os.path.dirname(__file__), "recordings")
os.makedirs(RECORDINGS_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "video" not in request.files:
        return jsonify({"error": "No video file"}), 400

    file = request.files["video"]
    extend = request.form.get("extend_option", "none")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder = os.path.join(RECORDINGS_DIR, timestamp)
    os.makedirs(folder, exist_ok=True)
    filepath = os.path.join(folder, "original.webm")
    file.save(filepath)

    # 비디오/오디오 분리
    video_path = os.path.join(folder, "video.webm")
    audio_path = os.path.join(folder, "audio.wav")
    subprocess.run(["ffmpeg", "-i", filepath, "-an", "-c:v", "copy", video_path], capture_output=True)
    subprocess.run(["ffmpeg", "-i", filepath, "-vn", "-acodec", "pcm_s16le", "-ar", "44100", audio_path], capture_output=True)

    # 프레임 추출 (30fps)
    frames_dir = os.path.join(folder, "frames")
    os.makedirs(frames_dir, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-i", filepath, "-vf", "fps=30",
        os.path.join(frames_dir, "frame_%06d.jpg")
    ], capture_output=True)

    # extend_option 처리
    result = run_option(extend, folder)

    meta = {"extend_option": extend, "timestamp": timestamp, "extend_result": result}
    with open(os.path.join(folder, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)

    return jsonify({"folder": timestamp, "extend_option": extend, "size": os.path.getsize(filepath)})


@app.route("/recordings", methods=["GET"])
def list_recordings():
    files = []
    for f in sorted(os.listdir(RECORDINGS_DIR), reverse=True):
        path = os.path.join(RECORDINGS_DIR, f, "original.webm")
        if os.path.isdir(os.path.join(RECORDINGS_DIR, f)) and os.path.exists(path):
            meta_path = os.path.join(RECORDINGS_DIR, f, "meta.json")
            extend = "none"
            if os.path.exists(meta_path):
                with open(meta_path) as mf:
                    extend = json.load(mf).get("extend_option", "none")
            files.append({"name": f, "size": os.path.getsize(path), "extend_option": extend})
    return jsonify(files)


@app.route("/extend_options", methods=["GET"])
def extend_options():
    return jsonify(get_available_options())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
