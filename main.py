import os
import openai
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = openai.OpenAI(api_key=OPENAI_API_KEY)

system_prompt = "You are a helpful assistant"
user_prompt = "Explain game theory in simple terms."
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

model = "gpt-4o"
response = client.chat.completions.create(
    model=model,
    messages=messages,
    max_tokens=150
)
print(response.choices[0].message.content)