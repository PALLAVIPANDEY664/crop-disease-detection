# ── predict.py ────────────────────────────────────────────────────────────────
# This file handles all model loading and inference logic
# It is imported by app.py — keeps prediction code separate from routing code

import numpy as np
from PIL import Image          # Image processing
import io                      # In-memory byte stream
import tensorflow as tf        # Load and run model

# ── LOAD MODEL + CLASS NAMES ──────────────────────────────────────────────────

MODEL_PATH = "model/model.h5"
CLASS_NAMES_PATH = "model/class_names.npy"

print("[predict.py] Loading model...")
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print("[predict.py] Model loaded successfully.")
except Exception as e:
    print(f"[predict.py] ERROR loading model: {e}")
    raise

try:
    class_names = np.load(CLASS_NAMES_PATH, allow_pickle=True).item()
    print(f"[predict.py] {len(class_names)} classes loaded.")
except Exception as e:
    print(f"[predict.py] ERROR loading class names: {e}")
    raise

print(f"[predict.py] {len(class_names)} classes loaded.")


# ── PREPROCESS ────────────────────────────────────────────────────────────────

def preprocess_image(image_bytes):
    """
    Convert raw image bytes into a model-ready numpy array.

    Steps:
      bytes → PIL Image → RGB → resize 224x224 → numpy → normalize → add batch dim

    Args:
        image_bytes: raw bytes read from uploaded file

    Returns:
        numpy array of shape (1, 224, 224, 3) with values in [0, 1]
    """

    img = Image.open(io.BytesIO(image_bytes))
    # io.BytesIO lets PIL treat raw bytes as a file object

    img = img.convert("RGB")
    # Force 3-channel RGB
    # Handles: RGBA (PNG transparency), grayscale, CMYK uploads

    img = img.resize((224, 224), Image.LANCZOS)
    # Resize to model's expected input size
    # LANCZOS = high quality downsampling filter

    img_array = np.array(img, dtype=np.float32)
    # Convert PIL Image → numpy array, shape: (224, 224, 3)

    img_array /= 255.0
    # Normalize to [0.0, 1.0]
    # Must match rescale=1/255 used in ImageDataGenerator during training

    img_array = np.expand_dims(img_array, axis=0)
    # Add batch dimension: (224,224,3) → (1,224,224,3)
    # TensorFlow always expects a batch, even for single images

    return img_array


# ── PREDICT ───────────────────────────────────────────────────────────────────

def predict_disease(image_bytes):
    """
    Run full prediction pipeline on raw image bytes.

    Args:
        image_bytes: raw bytes from uploaded image file

    Returns:
        dict with keys:
          - top_class (str): class key e.g. "Tomato_Late_blight"
          - confidence (float): 0–100 percentage
          - top3 (list): top 3 predictions with name + confidence
    """

    # Step 1: preprocess image into model input format
    img_array = preprocess_image(image_bytes)

    # Step 2: run model inference
    predictions = model.predict(img_array, verbose=0)
    # verbose=0 suppresses per-batch progress output
    # predictions shape: (1, 38) — one probability per class

    predictions = predictions[0]
    # Remove batch dim → shape (38,)

    # Step 3: get top 3 class indices sorted by confidence (highest first)
    top3_indices = np.argsort(predictions)[::-1][:3]
    # argsort → sorted indices ascending → reverse → take first 3

    # Step 4: build results
    top_index      = int(top3_indices[0])
    top_class      = class_names[top_index]
    top_confidence = float(predictions[top_index]) * 100

    top3 = [
        {
            "disease":    class_names[int(i)],
            "confidence": round(float(predictions[i]) * 100, 2)
        }
        for i in top3_indices
    ]

    return {
        "top_class":  top_class,
        "confidence": round(top_confidence, 2),
        "top3":       top3
    }