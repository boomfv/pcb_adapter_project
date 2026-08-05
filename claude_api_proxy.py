"""
Claude CLI → Anthropic API Proxy Server
Run this locally, then point VS Code extensions at http://127.0.0.1:8787
"""
import subprocess
import json
import uuid
import time
import os
import sys
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import threading

CLAUDE_CLI = r"C:\Users\fv\AppData\Roaming\npm\claude.cmd"  # full path for reliability
PORT = 8787
TIMEOUT = 300  # seconds
MODEL_MAP = {
    "claude-sonnet-4-20250514": "sonnet",
    "claude-opus-4-20250514": "opus",
    "claude-haiku-3-5-20241022": "haiku",
    "claude-fable-5": "fable",
    # Aliases — what you type in Continue
    "sonnet": "sonnet",
    "opus": "opus",
    "haiku": "haiku",
    "fable": "fable",
    "claude-sonnet": "sonnet",
    "claude-opus": "opus",
}
DEFAULT_MODEL = "sonnet"


def build_prompt(messages, system=None, tools=None):
    """Convert Anthropic messages format to plain text for Claude CLI."""
    parts = []

    if system:
        if isinstance(system, list):
            for s in system:
                if isinstance(s, dict):
                    parts.append(s.get("text", str(s)))
                else:
                    parts.append(str(s))
        else:
            parts.append(str(system))
        parts.append("")  # blank line after system

    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        # Flatten content blocks to text
        if isinstance(content, list):
            text_parts = []
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    text_parts.append(block["text"])
                elif isinstance(block, dict) and block.get("type") == "image":
                    text_parts.append("[Image attached]")
            content = "\n".join(text_parts)

        parts.append(content)

    return "\n\n".join(parts)


def call_claude_cli(prompt, model, max_tokens=4096):
    """Execute Claude CLI and return the response text."""
    if model in MODEL_MAP:
        model = MODEL_MAP[model]
    else:
        model = DEFAULT_MODEL

    env = os.environ.copy()
    env["CLAUDE_CODE_HEADLESS"] = "1"
    env["CLAUDE_CODE_NON_INTERACTIVE"] = "1"
    
    cli_path = os.environ.get("CLAUDE_CLI", CLAUDE_CLI)
    cmd = [cli_path, "-p", "--model", model]

    try:
        result = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            env=env,
            encoding="utf-8",
        )
        return result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return None, "Claude CLI timed out"
    except FileNotFoundError:
        return None, f"Claude CLI not found at '{CLAUDE_CLI}'. Install with: npm install -g @anthropic-ai/claude-code"
    except Exception as e:
        return None, str(e)


def parse_tool_calls(text):
    """Extract tool call XML from Claude CLI output."""
    tools = []
    # Match <tool_call name="...">...</tool_call>
    pattern = re.compile(
        r'<tool_call name="([^"]+)">(.*?)</tool_call>', re.DOTALL
    )
    for match in pattern.finditer(text):
        name = match.group(1)
        try:
            args = json.loads(match.group(2).strip())
        except json.JSONDecodeError:
            args = {"raw": match.group(2).strip()}
        tools.append({"name": name, "input": args})
    
    # Clean text of tool calls
    clean_text = pattern.sub("", text).strip()
    return clean_text, tools


class AnthropicHandler(BaseHTTPRequestHandler):
    """HTTP handler implementing Anthropic Messages API subset."""

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length))

    def do_OPTIONS(self):
        self._send_json({})

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/v1/models":
            models = [
                {"id": k, "object": "model", "created": 1718409600, "owned_by": "anthropic"}
                for k in MODEL_MAP
                if not k.startswith("claude-")
            ]
            self._send_json({"object": "list", "data": models})
        elif path == "/health":
            self._send_json({"status": "ok", "claude_cli": CLAUDE_CLI})
        elif path == "/":
            self._send_json({
                "service": "Claude CLI API Proxy",
                "endpoints": ["/v1/messages", "/v1/models", "/health"],
                "help": "Point your VS Code extension at http://127.0.0.1:8787/v1/messages"
            })
        else:
            self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        path = urlparse(self.path).path

        # Support both /v1/messages (Anthropic) and /messages (Continue), and OpenAI
        if path not in ("/v1/messages", "/messages", "/v1/chat/completions", "/chat/completions"):
            self._send_json({"error": f"Unknown endpoint: {path}. Use /v1/chat/completions"}, 404)
            return

        try:
            data = self._read_body()
        except (json.JSONDecodeError, ValueError):
            self._send_json({"error": "Invalid JSON"}, 400)
            return

        # Support both Anthropic and OpenAI formats
        is_openai = "chat/completions" in path
        
        # Convert OpenAI format to internal format
        if is_openai:
            messages = data.get("messages", [])
            system = None
            # Extract system message if first message is system role
            if messages and messages[0].get("role") == "system":
                system = messages[0].get("content", "")
                messages = messages[1:]
            model = data.get("model", DEFAULT_MODEL)
            max_tokens = data.get("max_tokens", 4096)
            tools = data.get("tools", None)
            streaming = data.get("stream", False)
        else:
            model = data.get("model", DEFAULT_MODEL)
            messages = data.get("messages", [])
            system = data.get("system", None)
            max_tokens = data.get("max_tokens", 4096)
            tools = data.get("tools", None)
            streaming = data.get("stream", False)

        if not messages:
            self._send_json({"error": "No messages provided"}, 400)
            return

        # Build prompt
        prompt = build_prompt(messages, system, tools)

        # Call Claude CLI
        start_time = time.time()
        response_text, error = call_claude_cli(prompt, model, max_tokens)
        elapsed = time.time() - start_time

        if error:
            print(f"[ERROR] {error}", file=sys.stderr)
            self._send_json({
                "type": "error",
                "error": {"type": "api_error", "message": error}
            }, 500)
            return

        if not response_text:
            self._send_json({
                "type": "error",
                "error": {"type": "api_error", "message": "Empty response from Claude CLI"}
            }, 500)
            return

        # Parse tool calls from response
        clean_text, tool_calls = parse_tool_calls(response_text)

        # Build content blocks
        content = []
        if clean_text:
            content.append({"type": "text", "text": clean_text})
        for tc in tool_calls:
            content.append({
                "type": "tool_use",
                "id": f"toolu_{uuid.uuid4().hex[:24]}",
                "name": tc["name"],
                "input": tc["input"],
            })

        # Build response in appropriate format
        msg_id = f"msg_{uuid.uuid4().hex[:24]}"
        if is_openai:
            response = {
                "id": msg_id,
                "object": "chat.completion",
                "created": int(time.time()),
                "model": model,
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": clean_text or response_text},
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": len(prompt) // 4,
                    "completion_tokens": len(response_text) // 4,
                    "total_tokens": (len(prompt) + len(response_text)) // 4
                }
            }
        else:
            response = {
                "id": msg_id,
                "type": "message",
                "role": "assistant",
                "model": model,
                "content": content,
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {
                    "input_tokens": len(prompt) // 4,
                    "output_tokens": len(response_text) // 4,
                },
            }
        self._send_json(response)

        # Log
        print(
            f"[{model}] {len(prompt)} chars in, "
            f"{len(response_text)} chars out, "
            f"{elapsed:.1f}s",
            file=sys.stderr,
        )

    def log_message(self, format, *args):
        """Suppress default HTTP request logging unless verbose."""
        pass  # Change to super().log_message(format, *args) for verbose logging


def main():
    cli_path = os.environ.get("CLAUDE_CLI", CLAUDE_CLI)
    
    # Check if claude CLI is available
    try:
        subprocess.run(
            [cli_path, "--version"],
            capture_output=True,
            timeout=10,
            env={**os.environ, "CLAUDE_CODE_HEADLESS": "1"},
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print(f"[!] Claude CLI not found at '{cli_path}'")
        print("   Install: npm install -g @anthropic-ai/claude-code")
        print("   Or set CLAUDE_CLI environment variable to the full path")
        print()

    server = HTTPServer(("127.0.0.1", PORT), AnthropicHandler)
    print(f"Claude CLI -> API Proxy running on http://127.0.0.1:{PORT}")
    print(f"   Endpoint: http://127.0.0.1:{PORT}/v1/messages")
    print(f"   Models:   sonnet, opus, haiku")
    print(f"   Press Ctrl+C to stop")
    print()
    print("   Configure in VS Code (Continue):")
    print(f"   -> API Base: http://127.0.0.1:{PORT}")
    print(f"   -> API Key:  (leave empty)")
    print(f"   -> Model:    claude-sonnet-4-20250514")
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.shutdown()


if __name__ == "__main__":
    main()
