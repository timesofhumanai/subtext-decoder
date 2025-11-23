from flask import Flask, request, jsonify
from openai import OpenAI
import os

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    # 1. BROWSER TEST
    if request.method == 'GET':
        key_status = "Found" if os.environ.get("OPENAI_API_KEY") else "MISSING"
        return jsonify({
            "status": "Online",
            "service": "AI Subtext & Psychology Decoder",
            "message": "Send text to reveal the hidden meaning.",
            "api_key_check": key_status
        })

    # 2. THE REAL TOOL
    try:
        my_api_key = os.environ.get("OPENAI_API_KEY")
        if not my_api_key:
            return jsonify({"error": "Configuration Error: OPENAI_API_KEY is missing"}), 500

        client = OpenAI(api_key=my_api_key)
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({"error": "Please send JSON with a 'text' field"}), 400
        
        messy_text = data['text']
        
        # === THE VIRAL PROMPT ===
        prompt = f"""
        Analyze the psychology and subtext of the following text.
        Your goal is to reveal what the person ACTUALLY means versus what they said.
        
        Input Text: "{messy_text}"
        
        Return ONLY valid JSON with this exact structure:
        {{
            "sentiment_label": "Passive-Aggressive / Flirty / Professional / Angry",
            "confidence_score": 0-100,
            "literal_meaning": "What they said on the surface",
            "true_meaning": "The brutal, unfiltered truth of what they mean",
            "risk_assessment": "Safe / Risky / Toxic",
            "suggested_response_professional": "A polite, safe reply",
            "suggested_response_witty": "A funny, clever comeback"
        }}
        """
        # ========================

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert in social psychology and subtext analysis. Output only raw JSON."},
                {"role": "user", "content": prompt}
            ]
        )
        
        return jsonify({"cleaned_data": response.choices[0].message.content})

    except Exception as e:
        return jsonify({"error": f"Processing Failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run()