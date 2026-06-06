from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required
from app.utils.gemini_helper import generate_chat_response

chat_routes = Blueprint(
    "chat",
    __name__,
    template_folder="../templates"
)

@chat_routes.route("/ai-assistant")
@login_required
def chatbot_page():
    return render_template("chatbot.html")

@chat_routes.route("/api/chat", methods=["POST"])
@login_required
def chat():
    try:
        data = request.get_json()
        message = data.get("message")
        if not message:
            return jsonify({
                "success": False,
                "response": "Message cannot be empty"
            })

        result = generate_chat_response(message)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "response": str(e)
        })