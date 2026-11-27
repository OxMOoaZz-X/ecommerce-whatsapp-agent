import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1beta"},
)

response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Say hello in Egyptian Arabic in one sentence.",
)
print(response.text)