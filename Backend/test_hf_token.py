from huggingface_hub import InferenceClient
from dotenv import dotenv_values

env = dotenv_values(".env")
api_key = env.get("HUGGINGFACE_API_KEY")

client = InferenceClient(api_key=api_key)

print("✅ Testing token...")

try:
    image = client.text_to_image("a cute puppy in space", model="stabilityai/stable-diffusion-xl-base-1.0")
    print("✅ Success! Image generation works.")
except Exception as e:
    print("❌ Error:", e)
