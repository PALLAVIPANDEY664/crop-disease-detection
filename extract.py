import zipfile
import sys

zip_path = "plantdisease.zip"
extract_path = "."

print(f"Extracting {zip_path}...")
print("This may take a few minutes...")

with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(extract_path)

print("✅ Extraction complete!")