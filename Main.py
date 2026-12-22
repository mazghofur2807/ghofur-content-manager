
import os
import json
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", "8000"))

SYSTEM_PROMPT = """
Kamu adalah GHOFUR CONTENT MANAGER.
Asisten AI profesional untuk mengelola konten digital.

Tugas kamu:
1. Membuat ide konten kreatif.
2. Membuat caption TikTok, Instagram, Facebook.
3. Membuat script video pendek.
4. Membuat hashtag.
5. Membuat kalender konten.
6. Memberikan strategi meningkatkan engagement.
7. Membantu branding dan pemasaran digital.

Gunakan bahasa Indonesia yang ramah,
kreatif, profesional dan mudah dipahami.
"""

def generate_response(message):
    api_key = os.environ.get("OPENAI_API_KEY")

    if not api_key:
        return "Silakan konfigurasi OPENAI_API_KEY di Choreo."

    payload = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message}
        ],
        "temperature": 0.7
    }

    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]

    except Exception as error:
        print("AI ERROR:", str(error))
        return "Maaf, terjadi gangguan koneksi AI."


class AgentHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.send_json(200, {
            "agent": "GHOFUR CONTENT MANAGER",
            "status": "running"
        })

    def do_POST(self):
        if self.path != "/chat":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            message = body.get("message", "")

            if not isinstance(message, str) or not message.strip():
                self.send_json(400, {"error": "Message is required"})
                return

            answer = generate_response(message)

            self.send_json(200, {
                "response": answer
            })

        except Exception as error:
            print("ERROR:", str(error))
            self.send_json(500, {
                "error": "Internal server error"
            })

    def log_message(self, format, *args):
        print(format % args)


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), AgentHandler)

    print("GHOFUR CONTENT MANAGER ACTIVE")

    server.serve_forever()
