# ── IMPORTS ──────────────────────────────────────────────────────────────────

import os
import zipfile
import numpy as np
import matplotlib.pyplot as plt

import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau

from sklearn.utils.class_weight import compute_class_weight


# ── CONFIG ───────────────────────────────────────────────────────────────────

# Find dataset directory
if os.path.exists("dataset/PlantVillage"):
    DATASET_DIR = "dataset/PlantVillage"
elif os.path.exists("plantdisease"):
    DATASET_DIR = "plantdisease"
elif os.path.exists("PlantVillage"):
    DATASET_DIR = "PlantVillage"
else:
    if os.path.exists("plantdisease.zip"):
        print("Extracting plantdisease.zip...")
        with zipfile.ZipFile("plantdisease.zip", 'r') as zip_ref:
            zip_ref.extractall(".")
        DATASET_DIR = "plantdisease"
    else:
        raise Exception("No dataset found! Please check your dataset folder.")

print(f"Using dataset from: {DATASET_DIR}")

IMG_SIZE      = (224, 224)
BATCH_SIZE    = 32
EPOCHS        = 25
LEARNING_RATE = 0.001
VAL_SPLIT     = 0.2

# FIXED: Auto-detect number of classes later
MODEL_SAVE_PATH = "backend/model/model.h5"


# ── CREATE MODEL DIRECTORY ───────────────────────────────────────────────────

os.makedirs("backend/model", exist_ok=True)
os.makedirs("model", exist_ok=True)


# ── DATA AUGMENTATION + LOADING ──────────────────────────────────────────────

train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=30,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest',
    validation_split=VAL_SPLIT
)

val_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    validation_split=VAL_SPLIT
)

train_generator = train_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training',
    shuffle=True
)

val_generator = val_datagen.flow_from_directory(
    DATASET_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation',
    shuffle=False
)

# FIXED: Auto-detect number of classes from the data
NUM_CLASSES = train_generator.num_classes
print(f"\n✅ Detected {NUM_CLASSES} disease classes\n")

# Save class names for backend
class_indices = train_generator.class_indices
class_names = {v: k for k, v in class_indices.items()}
np.save("backend/model/class_names.npy", class_names)
print(f"✅ Saved class_names.npy with {NUM_CLASSES} classes")


# ── HANDLE CLASS IMBALANCE ───────────────────────────────────────────────────

labels = train_generator.classes
class_weights = compute_class_weight(
    class_weight='balanced',
    classes=np.unique(labels),
    y=labels
)
class_weight_dict = dict(enumerate(class_weights))


# ── BUILD MODEL (with correct number of classes) ─────────────────────────────

base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights='imagenet'
)

base_model.trainable = False

x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dropout(0.5)(x)
output = Dense(NUM_CLASSES, activation='softmax')(x)  # ← Now uses correct class count

model = Model(inputs=base_model.input, outputs=output)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()


# ── CALLBACKS ────────────────────────────────────────────────────────────────

callbacks = [
    EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True,
        verbose=1
    ),
    ModelCheckpoint(
        filepath=MODEL_SAVE_PATH,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.1,
        patience=3,
        min_lr=1e-7,
        verbose=1
    )
]


# ── PHASE 1: TRAIN TOP LAYERS ONLY ───────────────────────────────────────────

print("\n--- Phase 1: Training top layers (base frozen) ---\n")

history1 = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=val_generator,
    class_weight=class_weight_dict,
    callbacks=callbacks
)


# ── PHASE 2: FINE-TUNE ──────────────────────────────────────────────────────

print("\n--- Phase 2: Fine-tuning top 30 layers of base model ---\n")

base_model.trainable = True
for layer in base_model.layers[:-30]:
    layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

history2 = model.fit(
    train_generator,
    epochs=15,
    validation_data=val_generator,
    class_weight=class_weight_dict,
    callbacks=callbacks
)


# ── SAVE FINAL MODEL ─────────────────────────────────────────────────────────

model.save("backend/model/model.h5")
print(f"\n✅ Model saved to backend/model/model.h5")
print(f"✅ Class names saved to backend/model/class_names.npy")


# ── PLOT TRAINING CURVES ─────────────────────────────────────────────────────

acc = history1.history['accuracy'] + history2.history['accuracy']
val_acc = history1.history['val_accuracy'] + history2.history['val_accuracy']
loss = history1.history['loss'] + history2.history['loss']
val_loss = history1.history['val_loss'] + history2.history['val_loss']

epochs_range = range(len(acc))

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.plot(epochs_range, acc, label='Train Accuracy')
plt.plot(epochs_range, val_acc, label='Val Accuracy')
plt.title('Accuracy over Epochs')
plt.legend()

plt.subplot(1, 2, 2)
plt.plot(epochs_range, loss, label='Train Loss')
plt.plot(epochs_range, val_loss, label='Val Loss')
plt.title('Loss over Epochs')
plt.legend()

plt.tight_layout()
plt.savefig("backend/model/training_curves.png")
print("✅ Training curves saved to backend/model/training_curves.png")
plt.show()