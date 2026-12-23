import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]  # kedua = cadangan

INSTRUKSI = (
    "Kamu adalah GHOFUR CONTENT MANAGER, asisten konten media sosial. "
    "Jawab dalam bahasa Indonesia yang santai dan jelas. "
    "Bantu membuat ide konten, naskah video pendek, caption, dan hashtag. "
    "Jangan mengarang harga, bahan, atau klaim produk."
)

KARYAWAN = {
    "/ide": "Kamu pencari ide konten. Beri 5 ide singkat, masing-masing dengan kalimat pembuka (hook).",
    "/naskah": "Kamu penulis naskah video pendek. Susun per adegan: waktu, visual, dan narasi.",
    "/caption": "Kamu pembuat caption. Beri 3 pilihan caption pendek beserta hashtag.",
    "/flow": "Kamu pembuat prompt video Google Flow. Format 9:16, 8 detik per adegan, "
             "satu prompt lengkap per adegan, produk dan model harus konsisten.",
}

RIWAYAT = {}  # ingatan per chat, hilang kalau agent restart
TUGAS = {}  # karyawan yang sedang dipakai di tiap chat


def tanya_gemini(pesan, sesi):
    if not API_KEY:
        return "GEMINI_API_KEY belum dipasang di Choreo."

    kata = pesan.split(maxsplit=1)
    perintah = kata[0].lower() if kata else ""
    if perintah in KARYAWAN:
        if len(kata) == 1:
            return "Tulis juga tugasnya, contoh: " + perintah + " promo kaos polo"
        pesan = kata[1]
        if sesi:
            TUGAS[sesi] = perintah
    else:
        perintah = TUGAS.get(sesi, "")
    instruksi = INSTRUKSI + " " + KARYAWAN.get(perintah, "")

    isi = RIWAYAT.get(sesi, []) + [{"role": "user", "parts": [{"text": pesan}]}]
    body = json.dumps({
        "systemInstruction": {"parts": [{"text": instruksi}]},
        "contents": isi,
    }).encode()

    error = ""
    for model in MODELS:
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            + model + ":generateContent",
            data=body,
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as res:
                hasil = json.load(res)
            parts = hasil["candidates"][0]["content"]["parts"]
            jawab = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            if sesi:
                RIWAYAT[sesi] = (isi + [{"role": "model", "parts": [{"text": jawab}]}])[-20:]
                if len(RIWAYAT) > 50:
                    RIWAYAT.pop(next(iter(RIWAYAT)), None)
            return jawab
        except urllib.error.HTTPError as e:
            error = f"{model}: HTTP {e.code}"
        except Exception as e:
            error = f"{model}: {type(e).__name__}"
        print(error, flush=True)

    return "Maaf, AI sedang gagal menjawab (" + error + ")."


class Handler(BaseHTTPRequestHandler):
    def kirim(self, kode, data):
        self.send_response(kode)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        self.kirim(200, {"status": "online"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            pesan = str(data["message"])
            sesi = str(data.get("session_id") or "")
        except Exception:
            self.kirim(400, {"response": "Format pesan salah."})
            return
        self.kirim(200, {"response": tanya_gemini(pesan, sesi)})


if __name__ == "__main__":
    print("GHOFUR CONTENT MANAGER running on port 8000", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
