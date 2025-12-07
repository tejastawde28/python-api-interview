import os
import requests
from flask import Flask, request, jsonify

# Initializing the app
app = Flask(__name__)

# Loading OpenRouter API Key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL_NAME = "openai/gpt-3.5-turbo"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "JSON body must contain 'message' field"}), 400
    
    user_message = data["message"]

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": user_message}
        ]
    }

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers = headers,
        json = payload
    )

    if response.status_code != 200:
        return jsonify({
            "error": "OpenRouter API request failed",
            "details": response.text
        }), 500
    
    result = response.json()
    ai_reply = result["choices"][0]["message"]["content"]

    return jsonify({
        "model": MODEL_NAME,
        "user_message": user_message,
        "assistant_response": ai_reply
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
