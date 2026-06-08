from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from rembg import remove, new_session
from PIL import Image
import io, base64, os

app = Flask(__name__)
CORS(app)

# Load model once at startup
session = new_session("u2net")

MAX_SIZE = 10 * 1024 * 1024  # 10MB

@app.route("/remove-bg", methods=["POST"])
def remove_bg():
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400

    f = request.files["image"]
    data = f.read()

    if len(data) > MAX_SIZE:
        return jsonify({"error": "Image too large (max 10MB)"}), 400

    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
    except Exception:
        return jsonify({"error": "Invalid image format"}), 400

    result = remove(img, session=session)

    buf = io.BytesIO()
    result.save(buf, format="PNG")
    buf.seek(0)

    encoded = base64.b64encode(buf.read()).decode()
    return jsonify({"image": f"data:image/png;base64,{encoded}"})

if __name__ == "__main__":
    app.run(port=5050, debug=False)
