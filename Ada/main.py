import os
from dotenv import load_dotenv
from openai import OpenAI

# Load variables from .env
load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY was not found!")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

print("================================")
print("        ADA IS ONLINE")
print("================================")
print("Type 'exit' to stop Ada.\n")

while True:
    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("Ada: Goodbye!")
        break

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": """
You are Ada, the main AI agent.

You are friendly, intelligent and helpful.
You are the central agent of a future multi-agent system.
Other specialist agents such as Jarvis, Aadhya,
Veronica and Akshita will be connected later.

For now, you are the only active agent.
"""
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]
        )

        answer = response.choices[0].message.content
        print(f"Ada: {answer}\n")

    except Exception as error:
        print(f"Ada encountered an error: {error}\n")
