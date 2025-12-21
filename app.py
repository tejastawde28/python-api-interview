import os
import requests
import uuid
from flask import Flask, request, jsonify
from requests.exceptions import Timeout, RequestException

# Initializing the app
app = Flask(__name__)

# Loading OpenRouter API Key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

MODEL_NAME = "openai/gpt-3.5-turbo"

# In-memory conversation store
conversations = {}

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "JSON body must contain 'message' field"}), 400
    
    user_message = data["message"]
    conversation_id = data.get("conversation_id")

    if not conversation_id:
        conversation_id = str(uuid.uuid4())

    history = conversations.get(conversation_id, [])

    history.append({"role": "user", "content": user_message})
    conversations[conversation_id] = history

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": history
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers = headers,
            json = payload,
            timeout = 15
        )
        response.raise_for_status()
    except Timeout:
        return jsonify({
            "error": "The upstream AI provider timed out, please try again."
        }), 504

    except RequestException as e:
        return jsonify({
            "error": "Failed to reach AI Provider.",
            "details": str(e)
        }), 502
    
    result = response.json()
    ai_reply = result["choices"][0]["message"]["content"]

    history.append({"role": "assistant", "content": ai_reply})
    conversations[conversation_id] = history

    return jsonify({
        "conversation_id": conversation_id,
        "assistant_response": ai_reply,
        "history_length": len(history),
        "model": MODEL_NAME,
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
