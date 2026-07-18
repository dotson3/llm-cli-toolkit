#!/usr/bin/env python3
"""
llm-cli-toolkit — tiny, zero-dependency LLM CLI for any OpenAI-compatible API.

Talks to OpenAI, Groq, Together, or a LOCAL Ollama (http://localhost:11434/v1).
No pip. Pure stdlib (urllib). Works on stock Python 3.8+.

Commands:
  chat      interactive/one-shot chat
  summarize text from a file or stdin
  extract   pull structured fields from text (asks the model for JSON)
  models    list available models (if endpoint supports it)

Env / flags:
  --base   API base URL        (default http://localhost:11434/v1  → local Ollama)
  --key    API key             (default empty — Ollama needs none)
  --model  model name          (default llama3)
  --temp   temperature 0..2     (default 0.7)

Examples:
  python3 llm.py chat --model llama3 "explain wireguard in 3 lines"
  cat notes.txt | python3 llm.py summarize
  python3 llm.py extract --model llama3 "Name, Company, Role" < email.txt

Stdlib only.
"""
import argparse, json, os, sys, urllib.request, urllib.error

DEFAULT_BASE = os.environ.get("LLM_BASE", "http://localhost:11434/v1")
DEFAULT_KEY = os.environ.get("LLM_KEY", "")
DEFAULT_MODEL = os.environ.get("LLM_MODEL", "llama3")

def _post(base, key, path, payload):
    url = base.rstrip("/") + path
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.stderr.write(f"HTTP {e.code}: {e.read().decode()[:300]}\n"); sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"request failed: {e}\n"); sys.exit(1)

def chat(prompt, base, key, model, temp, sysmsg="You are a concise, helpful assistant."):
    out = _post(base, key, "/chat/completions", {
        "model": model, "temperature": temp,
        "messages": [{"role": "system", "content": sysmsg},
                     {"role": "user", "content": prompt}]})
    return out["choices"][0]["message"]["content"].strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["chat", "summarize", "extract", "models"])
    ap.add_argument("text", nargs="?", help="prompt (chat) or field list (extract)")
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--key", default=DEFAULT_KEY)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--temp", type=float, default=0.7)
    ap.add_argument("--sys", default="You are a concise, helpful assistant.")
    args = ap.parse_args()

    if args.cmd == "models":
        try:
            d = _post(args.base, args.key, "/models", {})
            for m in d.get("data", []):
                print(m.get("id"))
        except SystemExit:
            raise
        return

    if args.cmd == "chat":
        print(chat(args.text or "", args.base, args.key, args.model, args.temp, args.sys))
        return

    data = sys.stdin.read().strip() if not sys.stdin.isatty() else (args.text or "")
    if not data:
        sys.stderr.write("no input (pipe a file or pass text)\n"); sys.exit(1)

    if args.cmd == "summarize":
        prompt = f"Summarize the following in 5 bullet points, plain text:\n\n{data[:8000]}"
        print(chat(prompt, args.base, args.key, args.model, 0.3,
                   "You summarize technical text clearly."))
    elif args.cmd == "extract":
        fields = args.text or "Name, Company, Role"
        prompt = (f"Extract these fields as JSON only (no prose): {fields}\n\n"
                  f"Text:\n{data[:8000]}\n\nReturn only valid JSON.")
        print(chat(prompt, args.base, args.key, args.model, 0.2,
                   "You extract structured data and return strict JSON."))

if __name__ == "__main__":
    main()
