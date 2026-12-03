# Week 1: Multi-Turn CLI Chatbot (`ChatAgent`)

## 1. Overview & Architecture
I built a stateful, model-agnostic multi-turn CLI chatbot in Python (`week_1/chatbot.py`) using the OpenAI-compatible OpenRouter API without relying on high-level agent frameworks. Because LLM APIs are stateless across HTTP requests, the application maintains conversation memory locally and replays the structured message transcript on every turn.

### Key Components
* **`ChatAgent` Class:** Encapsulates client initialization, state management, and inference inside a reusable class configurable via `model`, `system_prompt`, and `max_turns`. The `call_model()` method sends `self.messages` to OpenRouter, captures token metrics in `self.last_usage`, and returns the assistant's text response.
* **Startup Configuration & CLI Controls:** Before starting the chat loop, the user selects a model from a menu (`openrouter/free`, `deepseek/deepseek-v4-flash:free`, or `meta-llama/llama-3.3-70b-instruct:free`) and sets a `max_turns` buffer limit. During the session, users can inspect `response.usage` with `/tokens`, clear history back to the system prompt with `/reset`, or end the loop with `exit`/`quit`.
* **API Key Hygiene:** `OPENROUTER_API_KEY` is loaded at runtime from a local `.env` file using `python-dotenv`, and `.env` is excluded via `.gitignore` so credentials are never committed to version control.

---

## 2. Design Decisions: State & Rolling Context Buffer
* **Role Alternation & System Prompt Protection:** Index `0` of `self.messages` is permanently reserved for the `{"role": "system", "content": self.system_prompt}` message. Every subsequent turn strictly alternates between `user` and `assistant` dictionaries to preserve chat template integrity.
* **Eviction Policy (`_trim_history`):** To prevent unbounded token growth and context window overflow, `_trim_history()` runs after each assistant reply is appended. Whenever `len(self.messages)` exceeds `1 + (2 * self.max_turns)` (1 system message plus `max_turns` user–assistant pairs), it deletes `self.messages[1:3]`. Evicting the oldest `user` and `assistant` messages as a pair keeps the system prompt intact and avoids breaking role alternation.

---

## 3. Experimental Observations (Testing Context & Tokens)
* **Token Growth (`/tokens`):** Across consecutive turns, `prompt_tokens` grew steadily from **29** on Turn 1 to **340** on Turn 2, and then to **402** on Turn 3 because the full `messages` history was resent on every API call. Setting `max_turns=3` kept all 3 turns (7 messages total, including the system prompt) within the rolling buffer, so no turns were evicted before Turn 4.
* **Coherence & Context Loss (`max_turns` & `/reset`):** Because the conversation stayed within the 3-turn buffer window, the model accurately recalled my name (**Rounak Chouhan**), location (**Jodhpur**), and project context on Turn 4. Running `/reset` cleared `self.messages` back to just the system prompt at index `0`, confirming how explicit state management controls conversation memory.

---

## 4. Sample Terminal Transcript
```text
Choose a model:
1. openrouter/free
2. deepseek/deepseek-v4-flash:free
3. meta-llama/llama-3.3-70b-instruct:free
Enter number (default 1): 1
Input the max_turns (default 5): 3
Chat started. Type 'exit' to quit.

[YOU] hello! I am Rounak Chouhan from Jodhpur,building a Python chatbot right now
[MODEL] Hello Rounak! It's great to meet you, and it's awesome that you're building a Python chatbot. Jodhpur is a fascinating city – hope your project goes well!

To help you better, could you share a bit more about what you're working on? For example:
- What is the chatbot's purpose (customer service, FAQ, personal assistant, etc.)?
- Are you using any specific libraries or frameworks (e.g., Rasa, ChatterBot, Dialogflow, or just plain Python with NLTK/spaCy)?
- What's the current stage – are you starting from scratch, or do you have some code already?

In the meantime, here are a few quick tips for building a Python chatbot:
1. **Define clear use cases**: Start with a small set of intents and entities to keep it manageable.
2. **Choose a framework**: If you're new, consider using `transformers` for NLP understanding or simple rule-based responses.
3. **Handle user input**: Use regular expressions, keyword matching, or an ML model to parse user messages.
4. **Iterate**: Test with real conversations and improve responses.

Feel free to ask any specific questions – I'm here to help with code, design, or debugging!

[YOU] /tokens
Prompt: 29, Completion: 499, Total: 528

[YOU] What's the main difference between a list and a tuple in Python? Keep it to 2 lines.
[MODEL] Lists are mutable (defined with `[]`), while tuples are immutable (defined with `()`).  
You can change a list's contents after creation, but not a tuple's.

[YOU] /tokens
Prompt: 340, Completion: 194, Total: 534

[YOU] Give me one quick tip for writing clean Git commit messages.
[MODEL] **Quick tip:** Start each commit message with a concise, present-tense sentence stating the change (e.g., `Add login button`), followed by an optional body explaining details.

[YOU] /tokens
Prompt: 402, Completion: 383, Total: 785

[YOU] Do you remember my name and where I'm from?
[MODEL] Yes, I remember! You're **Rounak Chouhan from Jodhpur**, and you're building a Python chatbot.

[YOU] /reset
History reset

[YOU] exit
Goodbye!