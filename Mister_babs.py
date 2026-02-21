import os
from groq import Groq
import urllib.request
import json

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)

conversations = {}

def envoyer_message(chat_id, texte):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": texte}).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates"
    if offset:
        url += f"?offset={offset}"
    response = urllib.request.urlopen(url)
    return json.loads(response.read())

def repondre(chat_id, message):
    if chat_id not in conversations:
        conversations[chat_id] = [
            {"role": "system", "content": "Tu t'appelles Mister Babs. Tu es un assistant IA intelligent, sympa et serviable. Tu réponds toujours en français."}
        ]
    conversations[chat_id].append({"role": "user", "content": message})
    reponse = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=conversations[chat_id]
    )
    texte = reponse.choices[0].message.content
    conversations[chat_id].append({"role": "assistant", "content": texte})
    envoyer_message(chat_id, texte)

print("Mister Babs est en ligne !")
offset = None

while True:
    updates = get_updates(offset)
    for update in updates.get("result", []):
        offset = update["update_id"] + 1
        message = update.get("message", {})
        chat_id = message.get("chat", {}).get("id")
        texte = message.get("text", "")
        if chat_id and texte:
            repondre(chat_id, texte)