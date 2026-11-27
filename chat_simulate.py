import arabic_reshaper
from bidi.algorithm import get_display

from agent import create_chat, send_message


def show(text: str) -> str:
    """Fix Arabic display for the terminal only (join letters + right-to-left order)."""
    return "\n".join(
        get_display(arabic_reshaper.reshape(line)) for line in text.splitlines()
    )


customer_id = "sim-user"
chat = create_chat(customer_id)

print("Chat simulator. Type 'exit' to quit.")
while True:
    text = input("You: ").strip()
    if text.lower() in ("exit", "quit"):
        break
    if not text:
        continue
    print("Agent:", show(send_message(chat, text)))