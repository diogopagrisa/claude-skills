"""Self-check sem rede: sobe um falso gateway local e confere ask/ready_models/erros.
Rodar: python test_freellm.py
"""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import freellm

freellm._env = os.environ.get  # isola o teste do registro (setx) da máquina


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def _send(self, code, obj, headers=()):
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def do_GET(self):
        self._send(200, {"data": [{"id": "auto"}, {"id": "gemini-2.5-flash"}]})

    def do_POST(self):
        if self.headers["Authorization"] != "Bearer k":
            return self._send(401, {"error": "bad key"})
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert body["messages"][0] == {"role": "system", "content": "S"}, body
        reply = f"{body['model']}|{body['messages'][-1]['content']}"
        self._send(200, {"choices": [{"message": {"content": reply}}]},
                   [("X-Routed-Via", "groq/llama")])


srv = HTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ["FREELLMAPI_URL"] = f"http://127.0.0.1:{srv.server_port}"
os.environ["FREELLMAPI_API_KEY"] = "k"

assert freellm.ask("oi", "auto:fast", "S", return_route=True) == ("auto:fast|oi", "groq/llama")
assert freellm.ready_models() == ["auto", "gemini-2.5-flash"]

os.environ["FREELLMAPI_API_KEY"] = "errada"
try:
    freellm.ask("oi", system="S")
    raise AssertionError("devia falhar")
except freellm.FreeLLMError as e:
    assert "HTTP 401" in str(e)

srv.shutdown()
srv.server_close()
os.environ["FREELLMAPI_URL"] = f"http://127.0.0.1:{srv.server_port}"
try:
    freellm.ask("oi", timeout=2)
    raise AssertionError("devia falhar")
except freellm.FreeLLMError as e:
    assert "fora do ar" in str(e), e

del os.environ["FREELLMAPI_API_KEY"]
try:
    freellm.ask("oi")
    raise AssertionError("devia falhar")
except freellm.FreeLLMError as e:
    assert "não definida" in str(e)

print("ok")
