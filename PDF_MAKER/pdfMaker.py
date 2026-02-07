import os
import re
from PIL import Image

from dotenv import load_dotenv

load_dotenv()

INPUT_FOLDER = os.getenv("INPUT_PATH")
OUTPUT_FOLDER = os.getenv("OUTPUT_PDF")
BOOK_NAME = INPUT_FOLDER.split("/")[-3] 
OUTPUT_PDF = f"{OUTPUT_FOLDER}/{BOOK_NAME}.pdf"


def extract_number(filename):
    match = re.search(r"\d+", filename)
    return int(match.group()) if match else float("inf")

files = sorted(
    [f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith((".jpg", ".jpeg", ".png"))],
    key=extract_number
)

images = []
for file in files:
    img = Image.open(os.path.join(INPUT_FOLDER, file)).convert("RGB")
    images.append(img)

images[0].save(
    OUTPUT_PDF,
    save_all=True,
    append_images=images[1:],
    resolution=300
)

print("✅ PDF created successfully")
