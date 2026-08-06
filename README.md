# llm-cli-toolkit

Tiny, zero-dependency LLM CLI for any OpenAI-compatible API (OpenAI, Groq, Together,
or a **local Ollama**). No pip. Pure stdlib.

## Install

None. `python3 llm.py --help`.

## Examples

```bash
python3 llm.py chat --model llama3 "explain wireguard in 3 lines"
cat notes.txt | python3 llm.py summarize
python3 llm.py extract --model llama3 "Name, Company, Role" < email.txt
python3 llm.py models          # list models at the endpoint
```

<!-- Screenshot placeholder: `llm.py chat` against local Ollama. -->

## Config

- `--base`  API base (default `http://localhost:11434/v1` → local Ollama)
- `--key`   API key (default empty — Ollama needs none)
- `--model` model name (default `llama3`)
- Or env: `LLM_BASE`, `LLM_KEY`, `LLM_MODEL`

---

Tip jar (optional, no paywall): https://www.paypal.com/paypalme/ddotson321
