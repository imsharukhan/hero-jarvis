import random
import asyncio
from dotenv import dotenv_values
from elevenlabs.client import ElevenLabs
from elevenlabs import stream


# ---------------------------
# Load environment variables
# ---------------------------
env = dotenv_values(".env")
ELEVEN_API_KEY = env.get("ELEVEN_API_KEY")
VOICE_ID = env.get("ELEVEN_VOICE_ID")

if not ELEVEN_API_KEY:
    raise RuntimeError("❌ Missing ELEVEN_API_KEY in .env file")
if not VOICE_ID:
    raise RuntimeError("❌ Missing ELEVEN_VOICE_ID in .env file")

# ✅ Initialize ElevenLabs client
client = ElevenLabs(api_key=ELEVEN_API_KEY)


# ---------------------------
# Async TTS Function
# ---------------------------
async def async_TTS(text: str, func=lambda r=None: True) -> bool:
    """
    Asynchronous text-to-speech using ElevenLabs v1.7+ SDK.
    """
    try:
        # ⚡ Generate a streaming response (returns a generator)
        audio_stream = client.text_to_speech.convert(
            voice_id=VOICE_ID,
            model_id="eleven_multilingual_v2",
            text=text
        )

        # ✅ Stream() directly plays the generator audio
        stream(audio_stream)

        return True

    except Exception as e:
        print(f"Error in TTS: {e}")
        return False


# ---------------------------
# Async Text-to-Speech Wrapper
# ---------------------------
async def async_TextToSpeech(Text: str, func=lambda r=None: True):
    """
    Speak the text intelligently — short messages fully, long ones partially.
    """
    Data = Text.split(".")
    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir."
    ]

    if len(Data) > 4 and len(Text) >= 250:
        part = ". ".join(Data[0:2]) + ". " + random.choice(responses)
        await async_TTS(part, func)
    else:
        await async_TTS(Text, func)


# ---------------------------
# Sync Wrapper for main.py
# ---------------------------
def TextToSpeech(Text: str, func=lambda r=None: True):
    asyncio.run(async_TextToSpeech(Text, func))


# ---------------------------
# Standalone Test
# ---------------------------
if __name__ == "__main__":
    print("🎤 ElevenLabs Async Text-To-Speech Test\n")
    while True:
        inp = input("Enter text (or 'quit' to exit): ")
        if inp.lower().strip() == "quit":
            break
        TextToSpeech(inp)
