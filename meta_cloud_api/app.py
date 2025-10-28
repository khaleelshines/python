from flask import Flask, request
import requests
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
@app.route('/webhook', methods=['GET'])
def verify():
    # Verification during webhook setup
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if token == VERIFY_TOKEN:
        return challenge
    return "Verification failed", 403

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json()
    print("Incoming:", data)
    # Process incoming messages
    if data.get("entry"):
        for entry in data["entry"]:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])
                for message in messages:
                    text = message["text"]["body"]
                    from_number = message["from"]
                    print(f"From {from_number}: {text}")
                    if text == "Hello":
                        send_whatsapp_message(from_number, "Hello, how are you?")
                    elif text == "Hi":
                        send_whatsapp_message(from_number, "Hi, how are you?")
                    elif text == "How are you?":
                        send_whatsapp_message(from_number, "I'm fine, thank you!")
                    elif text == "What is your name?":
                        send_whatsapp_message(from_number, "My name is SmartBot.")
                    else:
                        send_whatsapp_message(from_number, "I'm sorry, I don't understand your message.")
                           
    return "OK", 200

def send_whatsapp_message(to, text):
    url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    response = requests.post(url, headers=headers, json=data)
    print(response.status_code, response.text)


if __name__ == '__main__':
    app.run(port=5000, debug=True)
