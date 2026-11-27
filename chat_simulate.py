from agent import create_chat, send_message

customer_id = "sim-user"
chat = create_chat(customer_id)

print("Chat simulator. Type 'exit' to quit.")
while True:
    text = input("You: ").strip()
    if text.lower() in ("exit", "quit"):
        break
    if not text:
        continue
    print("Agent:", send_message(chat, text))