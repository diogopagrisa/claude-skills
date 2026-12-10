"""Chama o gateway FreeLLMAPI local (OpenAI-compatível). Só stdlib.

CLI:
    python freellm.py "prompt"                      # resposta no stdout
    python freellm.py "prompt" --model auto:fast --system "Responda em pt-BR"
    Get-Content texto.txt | python freellm.py - --system "Resuma"
    python freellm.py --models                      # modelos prontos agora

Python:
    from freellm import ask
    ask("Classifique: ...", model="auto:fast")

Config: FREELLMAPI_API_KEY e FREELLMAPI_URL. Sem URL, usa a porta do app desktop
(%APPDATA%\\FreeLLMAPI\\config.json) ou, sem app, http://localhost:3001 (Docker).
No Windows também lê as variáveis gravadas por `setx` (HKCU\\Environment), que só
chegariam ao processo depois de reiniciar o app que abriu este shell.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request


class FreeLLMError(RuntimeError):
    pass


def _env(name):
    if os.environ.get(name) or os.name != "nt":
        return os.environ.get(name)
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _base_url():
    url = _env("FREELLMAPI_URL")
    if url:
        return url.rstrip("/")
    try:
        cfg = os.path.join(os.environ.get("APPDATA", ""), "FreeLLMAPI", "config.json")
        with open(cfg, encoding="utf-8") as f:
            return f"http://127.0.0.1:{json.load(f)['port']}"
    except (OSError, ValueError, KeyError):
        return "http://localhost:3001"


def _request(path, body=None, timeout=120):
    base = _base_url()
    key = _env("FREELLMAPI_API_KEY")
    if not key:
        raise FreeLLMError("FREELLMAPI_API_KEY não definida. No ícone do FreeLLMAPI na bandeja, "
                           "clique em Copy Key e rode no PowerShell: "
                           "setx FREELLMAPI_API_KEY (Get-Clipboard)")
    req = urllib.request.Request(
        base + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp), resp.headers.get("X-Routed-Via")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise FreeLLMError(f"HTTP {e.code} em {path}: {detail}") from None
    except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
        raise FreeLLMError(f"Gateway fora do ar em {base} ({e}). Abra o app FreeLLMAPI.") from None


def ask(prompt, model="auto", system=None, timeout=120, return_route=False):
    messages = ([{"role": "system", "content": system}] if system else []) + [
        {"role": "user", "content": prompt}]
    data, route = _request("/v1/chat/completions", {"model": model, "messages": messages}, timeout)
    text = data["choices"][0]["message"]["content"] or ""
    return (text, route) if return_route else text


def ready_models():
    data, _ = _request("/v1/models?execution_status=ready", timeout=30)
    return [m["id"] for m in data.get("data", [])]


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Chama o FreeLLMAPI local.")
    p.add_argument("prompt", nargs="?", help='texto do prompt, ou "-" para ler do stdin')
    p.add_argument("--model", default="auto", help="auto, auto:fast, auto:smart, ou id do modelo")
    p.add_argument("--system")
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--models", action="store_true", help="lista modelos prontos e sai")
    a = p.parse_args()
    try:
        if a.models:
            print("\n".join(ready_models()))
            return 0
        if not a.prompt:
            p.error("informe o prompt ou --models")
        prompt = sys.stdin.read() if a.prompt == "-" else a.prompt
        text, route = ask(prompt, a.model, a.system, a.timeout, return_route=True)
        print(text)
        print(f"[via {route or '?'}]", file=sys.stderr)
        return 0
    except FreeLLMError as e:
        print(f"freellm: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
