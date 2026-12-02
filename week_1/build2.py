import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)

def run_chatbot():
    """
    A terminal chatbot that holds a coherent multi-turn conversation.

    Your implementation should:
    - Start with a system message that sets the assistant's behaviour.
    - Maintain a `messages` list with alternating user/assistant turns.
    - Append the assistant's reply to `messages` after each call.
    - Resend the full history on every API call.
    - Allow the user to type 'exit' or 'quit' to end the session.

    Stretch:
    - Add a '/reset' command that clears history so you can feel context loss live.
    - Add a '/tokens' command that prints response.usage after the last call.
    """
    messages = [
        {"role": "system", "content": "You are a helpful assistant who answers in short."}
    ]

    print("Chat started. Type 'exit' to quit.\n")
    last_usage=None
    while True:
        # TODO: take user input
        user_input=input("[YOU] ").strip()
        
        if not user_input:
                    continue
        elif user_input.lower() in ("exit","quit"):
            print("Goodbye!")
            break
        elif user_input.lower() == "/reset":
              messages=[messages[0]]
              print("histry reset")
              continue
        elif user_input.lower() == "/tokens":
            if last_usage:
                    
                print(f"Prompt: {last_usage.prompt_tokens}, Completion: {last_usage.completion_tokens}, Total: {last_usage.total_tokens}\n")
            else:
                print("No usage data available yet.\n")
                continue

        # append the user turn to messages
        messages.append({"role": "user", "content": user_input})

        # call the API with the full messages list
        response = client.chat.completions.create(
                model="openrouter/free",
                messages=messages
            )

        #  extract the assistant's reply
        reply=response.choices[0].message.content
        last_usage=response.usage
        #  append the assistant turn to messages
        messages.append({"role": "assistant", "content": reply})
        #  print the reply
        print(f"[MODEL] {reply}\n")
        

if __name__ == "__main__":
    run_chatbot()
