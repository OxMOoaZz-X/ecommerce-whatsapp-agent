from neonize.client import NewClient
from neonize.events import ConnectedEv, MessageEv

from agent import create_chat, send_message

client = NewClient("whatsapp_session.db")

# One chat session per customer, keyed by the sender's WhatsApp id
sessions_customer: dict = {}


@client.event(ConnectedEv)
def on_connected(client: NewClient, _: ConnectedEv) -> None:
    print("Connected to WhatsApp")


@client.event(MessageEv)
def on_message(client: NewClient, event: MessageEv) -> None:
    source = event.Info.MessageSource
    if source.IsFromMe or source.IsGroup:
        return

    text = event.Message.conversation or event.Message.extendedTextMessage.text
    if not text:
        return

    customer_id = source.Sender.User
    if customer_id not in sessions_customer:
        sessions_customer[customer_id] = create_chat(customer_id)

    reply = send_message(sessions_customer[customer_id], text)
    client.reply_message(reply, event)


client.connect()