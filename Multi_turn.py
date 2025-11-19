from google import genai
import os

# --- REQUIRED ---
# Make sure you set your API key:
# PowerShell:   $Env:GEMINI_API_KEY="your_key"
# CMD:          set GEMINI_API_KEY=your_key

API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("API key not set. Use: $Env:GEMINI_API_KEY='your_key'")

# --- Initialize Client ---
client = genai.Client(api_key=API_KEY)

# --- Create a Chat Session ---
chat = client.chats.create(model="gemini-2.5-flash")

# --- Simple helper function ---
def ask(text):
    print(f"\nUSER: {text}")
    resp = chat.send_message(text)
    print("\nASSISTANT:", resp.text)
    return resp.text

# --- Example multi-turn conversation ---
if __name__ == "__main__":
    ask("Hello! Who are you?")
    ask("Tell me something interesting about the Chola dynasty.")
    ask("Why is Rajaraja Chola considered a great ruler?")
    ask("Explain in simple words.")
    
    # interactive mode
    print("\nYou can continue chatting. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        ask(user_input)
