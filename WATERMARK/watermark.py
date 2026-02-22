import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv

load_dotenv()

WATERMARK_TEXT = os.getenv("WATERMARK_TEXT", "Sample Watermark")
GAP = 20
OPACITY = 180
FONT_PATH = "/System/Library/Fonts/SFNS.ttf"  # Change if Windows


# ==============================
# IMAGE PROCESSING
# ==============================

def apply_watermark(image, canvas_width=None, canvas_height=None):
    image = image.convert("RGBA")

    if canvas_width and canvas_height:
        canvas = Image.new("RGBA", (canvas_width, canvas_height), (255, 255, 255, 255))

        img_copy = image.copy()
        img_copy.thumbnail((canvas_width, canvas_height), Image.LANCZOS)

        x = (canvas_width - img_copy.width) // 2
        y = (canvas_height - img_copy.height) // 2

        canvas.paste(img_copy, (x, y), img_copy)
    else:
        canvas = image

    txt_layer = Image.new("RGBA", canvas.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt_layer)

    font_size = max(16, int(canvas.width * 0.03))
    font = ImageFont.truetype(FONT_PATH, font_size)

    text_bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]

    position = (
        canvas.width - text_width - (GAP + 75),
        canvas.height - text_height - GAP
    )

    draw.text(position, WATERMARK_TEXT, font=font, fill=(255, 255, 255, OPACITY))

    return Image.alpha_composite(canvas, txt_layer)


def save_image(final_img, output_folder, file_name, original_ext, compression, force_jpeg):
    output_path = os.path.join(output_folder, file_name)

    if force_jpeg:
        output_path = os.path.splitext(output_path)[0] + ".jpg"
        final_img.convert("RGB").save(
            output_path,
            format="JPEG",
            quality=compression,
            optimize=True
        )
        return output_path

    if original_ext in [".jpg", ".jpeg"]:
        final_img.convert("RGB").save(
            output_path,
            format="JPEG",
            quality=compression,
            optimize=True
        )

    elif original_ext == ".png":
        png_compression = int((100 - compression) / 11)
        final_img.save(
            output_path,
            format="PNG",
            optimize=True,
            compress_level=png_compression
        )

    else:
        final_img.convert("RGB").save(output_path)

    return output_path


def process_images(image_list, output_folder, use_custom,
                   width, height, compression,
                   force_jpeg, log_widget):

    os.makedirs(output_folder, exist_ok=True)

    for input_path in image_list:
        try:
            file = os.path.basename(input_path)
            ext = os.path.splitext(file)[1].lower()

            original = Image.open(input_path)

            if use_custom:
                final_img = apply_watermark(original, width, height)
            else:
                final_img = apply_watermark(original)

            saved_path = save_image(
                final_img,
                output_folder,
                file,
                ext,
                compression,
                force_jpeg
            )

            log_widget.insert(tk.END, f"✔ Processed: {saved_path}\n")
            log_widget.update()

        except Exception as e:
            log_widget.insert(tk.END, f"❌ Error: {file} - {e}\n")
            log_widget.update()

    messagebox.showinfo("Done", "Processing completed!")


# ==============================
# GUI
# ==============================

def select_images():
    files = filedialog.askopenfilenames(
        title="Select Images",
        filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
    )
    selected_files.set(files)
    selection_label.config(text=f"{len(files)} images selected")


def select_output():
    folder = filedialog.askdirectory()
    output_path.set(folder)


def start():
    if not selected_files.get() or not output_path.get():
        messagebox.showerror("Error", "Please select images and output folder.")
        return

    try:
        width = int(width_entry.get())
        height = int(height_entry.get())
        compression = int(compression_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Width, Height and Compression must be numbers.")
        return

    if compression < 1 or compression > 100:
        messagebox.showerror("Error", "Compression must be between 1 and 100.")
        return

    process_images(
        selected_files.get(),
        output_path.get(),
        use_custom_var.get(),
        width,
        height,
        compression,
        force_jpeg_var.get(),
        log_area
    )


root = tk.Tk()
root.title("Watermark and Resize Tool")
root.geometry("750x720")

selected_files = tk.Variable()
output_path = tk.StringVar()
use_custom_var = tk.BooleanVar()
force_jpeg_var = tk.BooleanVar()

# Select Images
tk.Label(root, text="Select Images").pack(pady=5)
tk.Button(root, text="Browse Images", command=select_images).pack(pady=5)

selection_label = tk.Label(root, text="No images selected")
selection_label.pack()

# Output Folder
tk.Label(root, text="Output Folder").pack(pady=5)
tk.Entry(root, textvariable=output_path, width=80).pack()
tk.Button(root, text="Browse", command=select_output).pack(pady=5)

# Custom Dimensions
tk.Checkbutton(root,
               text="Use Custom Dimensions",
               variable=use_custom_var).pack(pady=10)

tk.Label(root, text="Width (px)").pack()
width_entry = tk.Entry(root)
width_entry.insert(0, "1080")
width_entry.pack()

tk.Label(root, text="Height (px)").pack()
height_entry = tk.Entry(root)
height_entry.insert(0, "1350")
height_entry.pack()

# Compression
tk.Label(root, text="Compression Quality (1–100)").pack(pady=5)
compression_entry = tk.Entry(root)
compression_entry.insert(0, "85")
compression_entry.pack()

# Force JPEG
tk.Checkbutton(root,
               text="Force Convert Output to JPEG)",
               variable=force_jpeg_var).pack(pady=10)

# Start Button
tk.Button(root,
          text="Start Processing",
          bg="green",
          fg="black",
          command=start).pack(pady=20)

# Logs
log_area = scrolledtext.ScrolledText(root, width=90, height=15)
log_area.pack(pady=10)

root.mainloop()