from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
import uuid

try:
    import readline
except ImportError:
    pass

BOLD, DIM, GREEN, YELLOW, RED, RESET = "\033[1m", "\033[2m", "\033[32m", "\033[33m", "\033[31m", "\033[0m"


def show_details(data: dict) -> None:
    route = data.get("route") or {}
    if data.get("search_query"):
        print(f"{DIM}  searched : {data['search_query']}{RESET}")
    if route:
        tools = route.get("allowed_tools")
        tools_text = "all" if tools is None else (", ".join(tools) or "none")
        extra = f" | force: {route['force_tool']}" if route.get("force_tool") else ""
        extra += f" | requested: {', '.join(route['requested'])}" if route.get("requested") else ""
        print(f"{DIM}  route    : {route.get('intent')} ({route.get('score')}) | tools: {tools_text}{extra}{RESET}")
    for p in data.get("retrieved_products") or []:
        print(f"{DIM}  product  : {p.get('asin')} | {str(p.get('title'))[:70]} | score {p.get('score')}{RESET}")
    for t in data.get("executed_tools") or []:
        print(f"{YELLOW}  tool     : {t.get('name')}({json.dumps(t.get('args'), ensure_ascii=False)}){RESET}")
        result = t.get("result") or {}
        text = result.get("summary") or result.get("message") or json.dumps(result, ensure_ascii=False)[:300]
        print(f"{DIM}             -> {text}{RESET}")
    if data.get("ungrounded_amounts"):
        print(f"{RED}  WARNING  : amounts not found in tool results or products: {data['ungrounded_amounts']}{RESET}")
    timings = data.get("timings_ms") or {}
    if timings:
        print(f"{DIM}  timings  : " + ", ".join(f"{k} {v} ms" for k, v in timings.items())
              + f" | LLM calls: {data.get('llm_calls')}{RESET}")


def call(url: str, payload: dict | None = None, timeout: int = 180) -> tuple[int, str]:
    """GET (payload None) or POST JSON; returns (status, body). Standard library only."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def main(api: str, top_k: int, debug: bool) -> None:
    session = f"cli-{uuid.uuid4().hex[:8]}"
    print(f"{BOLD}Shop assistant{RESET} (session {session}).  /new  /debug  /quit")
    try:
        _, health = call(f"{api}/health")
        print(f"{DIM}API ok: {health[:200]}{RESET}\n")
    except (urllib.error.URLError, OSError) as e:
        print(f"{RED}Cannot reach {api}: {e}. Is the API running?{RESET}")
        return
    while True:
        try:
            text = input(f"{GREEN}You:{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/new":
            session = f"cli-{uuid.uuid4().hex[:8]}"
            print(f"{DIM}new conversation: {session}{RESET}\n")
            continue
        if text == "/debug":
            debug = not debug
            print(f"{DIM}details {'on' if debug else 'off'}{RESET}\n")
            continue
        try:
            status, body = call(f"{api}/api/v1/chat", {"query": text, "session_id": session, "top_k": top_k})
        except (urllib.error.URLError, OSError) as e:
            print(f"{RED}request failed: {e}{RESET}\n")
            continue
        if status != 200:
            print(f"{RED}error {status}: {body[:300]}{RESET}\n")
            continue
        data = json.loads(body)
        if debug:
            show_details(data)
        print(f"{BOLD}Agent:{RESET} {data.get('answer', '')}\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--top-k", type=int, default=3)
    ap.add_argument("--debug", action="store_true", help="show route, tool calls and timings for every answer")
    a = ap.parse_args()
    main(a.api.rstrip("/"), a.top_k, a.debug)
