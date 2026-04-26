# ── IMPORTS ───────────────────────────────────────────────────────────────────

import os                          # File path operations
import io                          # In-memory byte streams (for image reading)
import numpy as np                 # Array operations
from PIL import Image              # Image loading and resizing (Pillow library)
from utils import validate_image_request, success_response, error_response
from predict import predict_disease, class_names
from solutions import get_solution
import tensorflow as tf            # Load and run the trained model

from flask import Flask, request, jsonify   # Web framework + HTTP request/response tools
from flask_cors import CORS                 # Allow frontend (different port) to call this API


# ── APP SETUP ─────────────────────────────────────────────────────────────────

app = Flask(__name__)   # Create the Flask application instance

CORS(app)
# CORS = Cross-Origin Resource Sharing
# Without this, your browser blocks frontend (localhost:5500)
# from calling backend (localhost:5000) — different ports = different "origins"


# ── LOAD MODEL + CLASS NAMES ──────────────────────────────────────────────────

print("Loading model... please wait.")

MODEL_PATH = "model/model.h5"
CLASS_NAMES_PATH = "model/class_names.npy"   # Path to saved class name mapping


# Load class index → name mapping saved during training
# allow_pickle=True needed because we saved a Python dict
class_names = np.load(CLASS_NAMES_PATH, allow_pickle=True).item()
# class_names now looks like: {0: "Apple_scab", 1: "Apple_healthy", ...}

print(f"Model loaded. {len(class_names)} classes ready.")


# ── IMAGE PREPROCESSING FUNCTION ─────────────────────────────────────────────

def preprocess_image(image_bytes):
    """
    Convert raw image bytes from the HTTP request
    into a normalized numpy array the model can process.

    image_bytes → PIL Image → resize → numpy array → normalize → add batch dim
    """
    img = Image.open(io.BytesIO(image_bytes))
    # io.BytesIO wraps raw bytes so PIL can read them as a file

    img = img.convert("RGB")
    # Force RGB — handles RGBA (PNG with transparency) and grayscale uploads
    # Model was trained on 3-channel RGB images

    img = img.resize((224, 224))
    # Resize to 224×224 — must match the input size used during training

    img_array = np.array(img, dtype=np.float32)
    # Convert PIL image to numpy array of shape (224, 224, 3)
    # dtype=float32 for TensorFlow compatibility

    img_array = img_array / 255.0
    # Normalize pixel values from [0–255] to [0.0–1.0]
    # Must match the rescale=1/255 used in training ImageDataGenerator

    img_array = np.expand_dims(img_array, axis=0)
    # Add batch dimension: shape (224,224,3) → (1,224,224,3)
    # Model always expects a batch, even for single images

    return img_array


# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route("/predict", methods=["POST"])
def predict():
    # Validate using utils.py
    file_bytes, err = validate_image_request(request)
    if err:
        return jsonify(error_response(err, 400))
    try:
        # Run prediction using predict.py
        result = predict_disease(file_bytes)

        # Get solution info
        solution = get_solution(result["top_class"])

        # Create success response
        response, status = success_response({
            "prediction": {
                "class_name":   result["top_class"],
                "disease":      solution["common_name"],
                "confidence":   result["confidence"],
                "severity":     solution["severity"],
                "cause":        solution["cause"],
                "symptoms":     solution["symptoms"],
                "solutions":    solution["solutions"],
                "prevention":   solution["prevention"],
                "alternatives": result["top3"]
            }
        })
        
        return jsonify(response), status

    except Exception as e:
        response, status = error_response(f"Prediction error: {str(e)}", 500)
        return jsonify(response), status
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/classes", methods=["GET"])
def get_classes():
    """
    Returns all 38 disease class names the model can detect.
    Useful for frontend to display supported diseases list.
    """
    classes = [
        {"index": idx, "class_name": name, "display": name.replace("_", " ")}
        for idx, name in class_names.items()
    ]
    return jsonify({"total": len(classes), "classes": classes}), 200


# ── RUN SERVER ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",   # Accept connections from any IP (not just localhost)
        port=5000,         # Port the server listens on
        debug=True         # Auto-restart on code changes + show detailed errors
                           # Set debug=False in production!
    )