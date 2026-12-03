import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class ChatAgent():
    def __init__(self,model:str = "openrouter/free",system_prompt:str = "you are a helpful assistant",max_turns:int = 5):
        self.model=model
        self.system_prompt=system_prompt
        self.max_turns=max_turns
        self.last_usage=None
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
            )

        self.messages = [
                {"role": "system", "content": self.system_prompt}
            ]

    def call_model(self) -> str:
        response=self.client.chat.completions.create(
              model=self.model,
              messages=self.messages
        )
        self.last_usage= response.usage
        return response.choices[0].message.content or ""

    def _trim_history(self):
        while len(self.messages)>1+(2*self.max_turns):
            del self.messages[1:3]
    
    def run_chatbot(self):
        
        print("Chat started. Type 'exit' to quit.\n")

        while True:
            #take user input
            user_input=input("[YOU] ").strip()
            
            if not user_input:
                        continue
            elif user_input.lower() in ("exit","quit"):
                print("Goodbye!")
                break
            elif user_input.lower() == "/reset":
                self.messages=[self.messages[0]]
                print("History reset\n")
                continue
            elif user_input.lower() == "/tokens":
                if self.last_usage:
                        
                    print(f"Prompt: {self.last_usage.prompt_tokens}, Completion: {self.last_usage.completion_tokens}, Total: {self.last_usage.total_tokens}\n")
                else:
                    print("No usage data available yet.\n")
                continue    
            # append the user turn to messages
            self.messages.append({"role": "user", "content": user_input})

            # call the API with the full messages list
            #  extract the assistant's reply
            #  append the assistant turn to messages
            reply = self.call_model()
            
            self.messages.append({"role": "assistant", "content": reply})

            self._trim_history()

            #  print the reply
            print(f"[MODEL] {reply}\n")
            
            
            
if __name__ == "__main__":
    models = [
        "openrouter/free",
        "deepseek/deepseek-v4-flash:free",
        "meta-llama/llama-3.3-70b-instruct:free",
    ]
    print("Choose a model:")
    for idx, m in enumerate(models, 1):
        print(f"{idx}. {m}")
    choice = input("Enter number (default 1): ").strip()
    selected_model = models[int(choice) - 1] if choice.isdigit() and 1 <= int(choice) <= len(models) else models[0]
    max_turns_inp=input("Input the max_turns (default 5): ").strip()
    max_turns_input=max_turns_inp if max_turns_inp.isdigit else 5

    agent = ChatAgent(model=selected_model, max_turns=int(max_turns_input))
    agent.run_chatbot()
    

    