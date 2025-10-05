import time
import os
from huggingface_hub import InferenceClient
from PIL import Image
from dotenv import get_key

print("🎨 Image Generation Engine Started")

# -------------------------------------------------
# CONFIGURATION
# -------------------------------------------------
IMAGE_STATUS_FILE = r"Frontend\Files\ImageGeneration.data"
OUTPUT_DIR = r"Frontend\Files\GeneratedImages"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------------------------
# WAIT FOR FILE
# -------------------------------------------------
while not os.path.exists(IMAGE_STATUS_FILE):
    print("⏳ Waiting for ImageGeneration.data file...")
    time.sleep(1)

while True:
    with open(IMAGE_STATUS_FILE, "r") as f:
        data = f.read().strip()
    if data:
        break
    time.sleep(1)

print(f"🚀 Found generation request: {data}")

# -------------------------------------------------
# API CLIENT SETUP
# -------------------------------------------------
API_KEY = get_key(".env", "HUGGINGFACE_API_KEY")
client = InferenceClient(api_key=API_KEY)

# -------------------------------------------------
# FUNCTIONS
# -------------------------------------------------
def generate_images(prompt: str):
    """Generate 4 images for the given prompt."""
    clean_prompt = prompt.replace("generate image", "").strip()
    formatted_name = clean_prompt.replace(" ", "_")

    for i in range(1, 5):
        print(f"🧠 Generating image {i} for: {clean_prompt}")
        try:
            image = client.text_to_image(
                clean_prompt,
                model="stabilityai/stable-diffusion-xl-base-1.0"
            )
            image_path = os.path.join(OUTPUT_DIR, f"{formatted_name}_{i}.jpg")
            image.save(image_path)
            print(f"✅ Image saved: {image_path}")
        except Exception as e:
            print(f"❌ Error generating image {i}: {e}")
            continue


def open_images(prompt: str):
    """Open generated images one by one."""
    clean_prompt = prompt.replace("generate image", "").strip()
    formatted_name = clean_prompt.replace(" ", "_")

    for i in range(1, 5):
        image_path = os.path.join(OUTPUT_DIR, f"{formatted_name}_{i}.jpg")
        if os.path.exists(image_path):
            try:
                with Image.open(image_path) as img:
                    print(f"🖼️ Opening: {image_path}")
                    img.show()
                    time.sleep(1)
            except Exception as e:
                print(f"⚠️ Could not open {image_path}: {e}")
        else:
            print(f"⚠️ Missing: {image_path}")


def reset_status_file():
    """Reset ImageGeneration.data to prevent multiple triggers."""
    with open(IMAGE_STATUS_FILE, "w") as f:
        f.write("False, False")


# -------------------------------------------------
# MAIN LOOP
# -------------------------------------------------
def main():
    print("🚀 Image Generation Engine Ready")

    if not os.path.exists(IMAGE_STATUS_FILE):
        print(f"❌ Status file missing: {IMAGE_STATUS_FILE}")
        return

    while True:
        try:
            with open(IMAGE_STATUS_FILE, "r") as f:
                data = f.read().strip()

            if not data:
                time.sleep(1)
                continue

            try:
                prompt, status = data.split(",", 1)
            except ValueError:
                print("⚠️ Invalid data format in ImageGeneration.data")
                time.sleep(1)
                continue

            prompt = prompt.strip()
            status = status.strip().lower()

            if status == "true":
                print(f"🎨 Starting image generation for: {prompt}")

                # ✅ Immediately reset to stop repeated triggers
                reset_status_file()

                # ✅ Generate & show images ONCE
                generate_images(prompt)
                open_images(prompt)

                print("✅ Image generation completed successfully!")
                break  # ✅ Exit after one run

            time.sleep(1)

        except Exception as e:
            print(f"⚠️ Unexpected error: {e}")
            time.sleep(2)


if __name__ == "__main__":
    main()
