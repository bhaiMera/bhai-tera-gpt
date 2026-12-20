import os
from flask import Flask, request, jsonify
import requests
import google.generativeai as genai

app = Flask(__name__)

genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5flesh")

PAGE_ACCESS_TOKEN = os.environ.get("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        if token == VERIFY_TOKEN:
            return challenge
        return 'Verification failed', 403

    if request.method == 'POST':
        data = request.get_json()
        if data.get('object') == 'instagram':
            for entry in data.get('entry', []):
                for messaging in entry.get('messaging', []):
                    sender_id = messaging['sender']['id']
                    if 'message' in messaging and 'text' in messaging['message']:
                        text = messaging['message']['text']
                        response = model.generate_content(text)
                        
                        url = f"https://graph.facebook.com/v21.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
                        payload = {
                            "recipient": {"id": sender_id},
                            "message": {"text": response.text}
                        }
                        requests.post(url, json=payload)
        return 'ok', 200

@app.route('/')
def index():
    return 'Bhai tera GPT is running'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
