from flask import Flask, request, jsonify
import subprocess
import os
import json
import requests

app = Flask(__name__)

N8N_WEBHOOK = "http://localhost:5678/webhook-test/process-call"

@app.route("/process", methods=["POST"])
def process_file():
    data = request.get_json()

    filename = data.get("filename")

    if not filename:
        return jsonify({
            "status": "error",
            "message": "No filename provided"
        }), 400

    try:
        result = subprocess.run(
            ["python", "scripts/summarize.py", filename],
            capture_output=True,
            text=True,
            env=os.environ.copy()
        )

        output_text = result.stdout.strip()

        if not output_text:
            return jsonify({
                "status": "error",
                "message": "Summarizer returned empty output",
                "stderr": result.stderr
            }), 500

        summary_json = json.loads(output_text)

        n8n_response = requests.post(
            N8N_WEBHOOK,
            json=summary_json
        )

        return jsonify({
            "status": "success",
            "summary": summary_json,
            "n8n_status": n8n_response.status_code
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
    
@app.route("/onboarding", methods=["POST"])
def onboarding_update():

    data = request.get_json()

    filename = data.get("filename")

    if not filename:
        return jsonify({
            "status": "error",
            "message": "No filename provided"
        }), 400

    try:
        result = subprocess.run(
            ["python", "scripts/summarize.py", filename],
            capture_output=True,
            text=True,
            env=os.environ.copy()
        )

        output_text = result.stdout.strip()

        if not output_text:
            return jsonify({
                "status": "error",
                "message": "Summarizer returned empty output",
                "stderr": result.stderr
            }), 500

        summary_json = json.loads(output_text)

        n8n_response = requests.post(
            "http://localhost:5678/webhook-test/onboarding-update",
            json=summary_json
        )

        return jsonify({
            "status": "success",
            "summary": summary_json,
            "n8n_status": n8n_response.status_code
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)