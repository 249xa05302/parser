import re
import webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Input(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)
    text: str = Field(min_length=1, max_length=5000)


class Report(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    type: Literal["bug", "complaint", "feature_request", "unknown"]
    category: Literal["authentication", "payment", "performance", "delivery", "support", "interface", "other"]
    platform: Literal["Android", "iOS", "Windows", "macOS", "Linux", "Web"] | None
    priority: Literal["high", "medium", "low"] | None
    error_code: str | None
    description: str = Field(min_length=1, max_length=5000)


def parse(raw):
    text = " ".join(Input(text=raw).text.split())

    def match(rules, default=None):
        for value, pattern in rules.items():
            if re.search(r"\b(?:" + pattern + r")\b", text, re.I):
                return value
        return default

    kind = match({
        "feature_request": r"please add|could you add|feature request|wish .*had",
        "bug": r"bug|crash\w*|crsh\w*|freez\w*|froze|errors?|fail\w*|broken|glitch\w*|not working|won['’]?t open|can['’]?t (?:log ?in|sign ?in)|stuck|blank screen",
        "complaint": r"complain\w*|late|delay\w*|terrible|bad|poor|slow|refund\w*|charged|rude|missing|never|awful|unhappy|wrong|disappoint\w*"
    }, "unknown")
    category = match({
        "payment": r"pay\w*|billing|charged|refund\w*|upi|debited|transaction",
        "authentication": r"log[ -]?in|sign[ -]?in|otp|password|logging in",
        "delivery": r"deliver\w*|order|parcel|shipping|package",
        "support": r"support|customer service|agent",
        "performance": r"slow|lag\w*|freez\w*|crash\w*|loading",
        "interface": r"button|layout|screen|ui|dark mode"
    }, "other")
    platform = match({"Android":"android", "iOS":"iphone|ios|ipad",
                      "Windows":"windows", "macOS":"macos|macbook",
                      "Linux":"linux|ubuntu", "Web":"web|browser|chrome|firefox"})
    priority = match({"low":"not urgent|low priority|no rush",
                      "high":"urgent|urgently|asap|critical|high priority",
                      "medium":"medium priority|normal priority"})
    code = re.search(r"\b(?:error(?: code)?|http|code)\s*[:#-]?\s*([a-z]{0,6}-?\d{2,8})\b", text, re.I)
    return Report(type=kind, category=category, platform=platform, priority=priority,
                  error_code=code[1] if code else None, description=text)


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200, mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply(Path(__file__).with_name("index.html").read_bytes(), mime="text/html")
        elif self.path == "/schema":
            import json
            self.reply(json.dumps(Report.model_json_schema(), indent=2).encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/parse" or self.headers.get_content_type() != "application/json":
            return self.reply(b'{"error":"Expected JSON at /parse"}', 400)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 64000:
                raise ValueError
            request = Input.model_validate_json(self.rfile.read(size))
            self.reply(parse(request.text).model_dump_json(indent=2).encode())
        except (ValidationError, ValueError):
            self.reply(b'{"error":"Provide a text field with 1 to 5000 characters."}', 422)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print("Open", url, "- Press Ctrl+C to stop.")
        webbrowser.open(url)
        server.serve_forever()
