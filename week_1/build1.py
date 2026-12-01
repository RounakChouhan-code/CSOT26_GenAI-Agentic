import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() #This looks for a file named .env in your project folder, reads the secret keys written inside it, and loads them into your computer's temporary memory (os.environ).

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

def call_model(prompt: str) -> str:
    """
    Make a single chat completion call.
    Print the full response object first and understand its structure.
    Then return just the assistant's text.
    """
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "system",
                "content": "You are an english teacher who gives all the answers 5 words with an emoji in the end"
            },
            {"role": "user", "content": prompt}
        ],
    )
    print("---Full Response Object---")
    print(response)
    print("-------------------------------------")

    print("\n--- INSPECTING response.choices ---")
    print("-------------------------------------")
    print("Number of choices:", len(response.choices))
    print("-------------------------------------")
    print("First choice object:", response.choices[0])
    print("-------------------------------------")
    print("Finish reason:", response.choices[0].finish_reason)
    print("-------------------------------------")
    print("Message role:", response.choices[0].message.role)
    print("-------------------------------------")

    print("\n--- INSPECTING response.usage ---")
    print("Usage object:", response.usage)
    if response.usage:
        print(f"Prompt tokens: {response.usage.prompt_tokens}")
        print("-------------------------------------")
        print(f"Completion tokens: {response.usage.completion_tokens}")
        print("-------------------------------------")
        print(f"Total tokens: {response.usage.total_tokens}")
        print("-------------------------------------")
    print("----------------------------\n")

    return response.choices[0].message.content


if __name__ == "__main__":
    print(call_model("What is the capital of Australia?"))
    print(call_model("who is the prime minister of india?"))
    
