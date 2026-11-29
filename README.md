# E-Commerce WhatsApp AI Agent

An autonomous WhatsApp sales agent for an e-commerce store, built for the CodeMZ
"AI Agents Development with Python" capstone. The agent understands customer messages
in Arabic or English and runs real actions (search, cart, checkout, tracking, cancel)
against a FastAPI + SQLite store backend, using Gemini tool calling.

**Demo video:** <add link here>

## Architecture

1. **Ingress** – `bot.py`: WhatsApp connection through Neonize (QR login). One chat session per sender.
2. **Reasoner** – `agent.py`: Gemini chat session with a system prompt; it decides which tools to call, several per message.
3. **Tools** – `tools.py`: 10 Python functions (type hints + docstrings) that call the backend over HTTP.
4. **Backend** – `backend/`: FastAPI + SQLite store (categories, products, cart, orders, stock).

## Project layout

```
ecommerce-whatsapp-agent/
├── backend/            # FastAPI store server
│   ├── main.py  models.py  database.py  schemas.py  seed_data.py
├── tools.py            # the 10 agent tools
├── agent.py            # Gemini agent, per-customer sessions, retry handling
├── bot.py              # live WhatsApp bot (Neonize)
├── chat_simulate.py    # terminal chat simulator (no phone needed)
├── requirements.txt
├── .env.example
└── README.md
```

`ecommerce.db` and `.env` are not in the repository (see `.gitignore`); you create them below.

## Setup (Windows PowerShell)

1. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Create your `.env` from the template and fill in your own Gemini API key
   (get one from Google AI Studio):
   ```powershell
   copy .env.example .env
   ```
   ```
   GEMINI_API_KEY=your_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```
   Model names change over time; check Google AI Studio for a model your key can use.
   During development `gemini-3.8-flash` was slow and returned timeouts at times, so `gemini-3.5-flash-lite` is used by default.
4. Create the database with sample products:
   ```powershell
   python backend\seed_data.py
   ```

## Run

Use separate terminals (each with the venv activated).

1. **Backend server** (keep it running):
   ```powershell
   uvicorn main:app --reload --app-dir backend
   ```
   API docs: http://127.0.0.1:8000/docs
2. **Terminal simulator** (tests the agent without WhatsApp):
   ```powershell
   python chat_simulate.py
   ```
   Type `exit` to quit.
3. **WhatsApp bot**:
   ```powershell
   python bot.py
   ```
   On first run, scan the QR code from the phone that owns the bot's number:
   WhatsApp → Settings → Linked devices → Link a device.
   The session is saved in `whatsapp_session.db` (git-ignored), so later runs do not ask for a QR code.
   Send messages to the bot's number from a different WhatsApp account.

Example message that triggers multi-tool calling in one turn:

> مساء الخير، شوفلي الكيبورد الميكانيكال والماوس الجيمينج متاحين ولا لأ؟ وضيفلي واحد من كل نوع للسلة، واعملي تشيك أوت لعنواني في القاهرة - المعادي.

## Tools

| Tool | Backend endpoint |
|---|---|
| `list_categories` | `GET /categories` |
| `search_products` | `GET /products` |
| `get_product_details` | `GET /products/{id}` |
| `get_customer_cart` | `GET /cart/{customer}` |
| `add_item_to_cart` | `POST /cart/items` |
| `remove_cart_item` | `DELETE /cart/items/{id}` |
| `clear_customer_cart` | `DELETE /cart/{customer}` |
| `checkout_cart` | `POST /orders/checkout` |
| `track_order` | `GET /orders/{id}` |
| `cancel_order` | `PUT /orders/{id}/cancel` |

## Design notes

- **Zero hallucination:** the system prompt forbids stating prices, stock, or order status unless a tool returned them.
- **Session isolation:** `sessions_customer` in `bot.py` keeps one Gemini chat per WhatsApp sender.
- **Customer identity comes from code, not from the model:** `build_tools(customer_id)` in `agent.py` hides the customer name from the model, so a message cannot make the agent read or change another customer's cart.
- **Ownership checks:** `track_order`, `cancel_order` and `remove_cart_item` verify the order or cart line belongs to the current customer.
- **Prompt injection:** product text from the database is treated as data in the system prompt. This reduces the risk but does not remove it.
- **Failures:** `agent.py` retries temporary Gemini overload (503) and returns a polite message if Gemini stays unavailable or the quota is exhausted.
- **Secrets:** `.env` and `*.db` are git-ignored.

## Known limitations

- The starter backend's checkout accepts only `customer_name` and an optional `customer_phone`; it does not store the shipping address. The agent therefore repeats the address the customer gave and asks them to confirm it with the store.
- Sender ids come from WhatsApp and may be internal ids rather than phone numbers.
- Neonize is an unofficial WhatsApp library; use a separate test number, because the account could be restricted.
- The free Gemini tier has a small daily request limit (20 requests/day for the model used during development; check current limits), and one customer message can use several requests.
- Terminal display of Arabic is fixed only in `chat_simulate.py`; WhatsApp displays it normally.