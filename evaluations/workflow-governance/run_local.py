"""Collect fresh outputs from an already-running local OpenAI-compatible endpoint."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

from score import ROOT, evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    cases = json.loads((ROOT / "cases.json").read_text())
    prompt = (ROOT / "prompt.txt").read_text()
    rows = []
    for case in cases:
        body = {
            "model": args.model,
            "messages": [{"role": "user", "content": prompt + case["source"]}],
            "temperature": 0,
            "max_tokens": 180,
            "chat_template_kwargs": {"enable_thinking": False},
            "response_format": {"type": "json_object"},
        }
        request = Request(f"http://127.0.0.1:{args.port}/v1/chat/completions",
                          data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=90) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
        try:
            output = json.loads(content)
        except (TypeError, ValueError):
            output = None
        rows.append({"case": case["id"], "output": output})
    with args.output.open("x") as result:
        json.dump(rows, result, indent=2)
        result.write("\n")
    print(json.dumps(evaluate(cases, rows), indent=2))


if __name__ == "__main__":
    main()
