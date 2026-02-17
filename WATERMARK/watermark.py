import os
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv

load_dotenv()

INPUT_FOLDER = os.getenv("OG_IMG_PATH")
FOLDER_NAME = INPUT_FOLDER.split("/")[-2]
OUTPUT_FOLDER = os.getenv("WM_OUTPUT_PATH") + FOLDER_NAME + "/"

WATERMARK_TEXT = os.getenv("WATERMARK_TEXT")
GAP = 20
OPACITY = 180  # 0–255 (180 = subtle white)

# macOS default font (clean & safe)
FONT_PATH = "/System/Library/Fonts/SFNS.ttf"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

for file in os.listdir(INPUT_FOLDER):
    if file.lower().endswith((".jpg", ".jpeg", ".png")):
        input_path = os.path.join(INPUT_FOLDER, file)
        output_path = os.path.join(OUTPUT_FOLDER, file)

        base = Image.open(input_path).convert("RGBA")

        # Create transparent overlay
        txt_layer = Image.new("RGBA", base.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(txt_layer)

        # Auto font size (2.5% of image width)
        font_size = max(16, int(base.width * 0.025))
        font = ImageFont.truetype(FONT_PATH, font_size)

        # Text size
        text_bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        # Bottom-right position with 20px gap
        position = (
            base.width - text_width - GAP,
            base.height - text_height - GAP
        )

        # Draw text (white)
        draw.text(
            position,
            WATERMARK_TEXT,
            font=font,
            fill=(255, 255, 255, OPACITY)
        )

        # Merge layers
        combined = Image.alpha_composite(base, txt_layer)

        # Save final image
        combined.convert("RGB").save(output_path, quality=60, optimize=True)

        print(f"Watermarked: {file}")

print("✅ Text watermarking completed")
