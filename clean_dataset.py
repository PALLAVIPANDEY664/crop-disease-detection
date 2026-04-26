import os
from PIL import Image
import shutil

DATASET_DIR = "dataset/PlantVillage"
CORRUPTED_DIR = "dataset/corrupted_images"

# Create folder for corrupted images
os.makedirs(CORRUPTED_DIR, exist_ok=True)

corrupted_count = 0
total_count = 0

print("Scanning dataset for corrupted images...")
print("-" * 50)

# Walk through all folders
for root, dirs, files in os.walk(DATASET_DIR):
    for file in files:
        if file.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.JPG', '.PNG')):
            total_count += 1
            file_path = os.path.join(root, file)
            
            try:
                # Try to open the image
                img = Image.open(file_path)
                img.verify()  # Verify it's a valid image
                
                # Try to load it (additional check)
                img = Image.open(file_path)
                img.load()
                
            except Exception as e:
                print(f"❌ Corrupted: {file_path}")
                print(f"   Error: {str(e)[:50]}")
                
                # Move corrupted file
                rel_path = os.path.relpath(file_path, DATASET_DIR)
                dest_path = os.path.join(CORRUPTED_DIR, rel_path.replace(os.sep, '_'))
                shutil.move(file_path, dest_path)
                corrupted_count += 1

print("-" * 50)
print(f"\n✅ Scan complete!")
print(f"   Total images scanned: {total_count}")
print(f"   Corrupted images found: {corrupted_count}")
print(f"   Corrupted images moved to: {CORRUPTED_DIR}")