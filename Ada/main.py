import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY is missing!")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

print("Ada is online! Type 'exit' to stop.")

while True:
    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("Ada: Goodbye!")
        break

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Your name is Ada. You are the main AI agent. "
                    "You are friendly, helpful, intelligent and concise. "
                    "You coordinate specialist agents when they are added later."
                )
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    )

    print("Ada:", response.choices[0].message.content)
