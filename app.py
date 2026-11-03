from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, yt_dlp, random
from moviepy.editor import VideoFileClip

app = Flask(__name__)
CORS(app)

UPLOAD = "uploads"
OUTPUT = "outputs"
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/api/clip", methods=["POST"])
def clip():
    url = request.form.get("url")
    file = request.files.get("video")
    video_path = ""

    if file:
        video_path = os.path.join(UPLOAD, file.filename)
        file.save(video_path)
    elif url:
        video_path = os.path.join(UPLOAD, "long.mp4")
        ydl_opts = {'outtmpl': video_path, 'format': 'best[height<=720]'}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    else:
        return jsonify({"error":"no video"}), 400

    clip_obj = VideoFileClip(video_path)
    duration = clip_obj.duration
    
    outs = []
    for i in range(3):
        s = random.randint(0, max(0, int(duration-30)))
        e = s + 25
        short = clip_obj.subclip(s, e)
        # 9:16 crop
        short = short.resize(height=1920)
        w,h = short.size
        short = short.crop(x1=w/2-540, width=1080, y1=0, height=1920)
        out_path = os.path.join(OUTPUT, f"short_{i+1}.mp4")
        short.write_videofile(out_path, codec="libx264", audio_codec="aac", preset="ultrafast")
        outs.append(f"/outputs/{os.path.basename(out_path)}")

    return jsonify({"clips": outs})

@app.route("/outputs/<path:name>")
def serve_output(name):
    return send_from_directory(OUTPUT, name)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
