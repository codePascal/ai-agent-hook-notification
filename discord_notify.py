import json
import sys
import socket
import urllib.parse
import urllib.request
from pathlib import Path

agent = sys.argv[1]
event = sys.argv[2]

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}

webhook = (Path(__file__).parent / "webhook.txt").read_text().strip()

project = Path(data.get("cwd") or Path.cwd()).name

events = {
    "permission": (
        "🔐 Permission required",
        "Waiting for your approval.",
        0xF59E0B
    ),
    "completed": (
        "✅ Task completed",
        "Finished responding.",
        0x22C55E
    ),
    "input": (
        "❓ Input required",
        "Waiting for your input.",
        0x3B82F6
    ),
    "error": (
        "❌ Error",
        "An error occurred.",
        0xEF4444
    ),
    "started": (
        "🚀 Task started",
        "Started working on your request.",
        0x8B5CF6
    )
}

title, message, color = events[event]

payload = {
    "username": agent,
    "allowed_mentions": {"parse": []},
    "embeds": [{
        "title": title,
        "description": f"{agent}: {message}",
        "color": color,
        "fields": [
            {
                "name": "Project",
                "value": project,
                "inline": True
            },
            {
                "name": "Machine",
                "value": socket.gethostname(),
                "inline": True
            }
        ]
    }]
}

try:
    webhook_parts = urllib.parse.urlsplit(webhook)
    query = urllib.parse.parse_qsl(webhook_parts.query, keep_blank_values=True)
    query = [(key, value) for key, value in query if key != "wait"]
    query.append(("wait", "true"))
    delivery_url = urllib.parse.urlunsplit(webhook_parts._replace(
        query=urllib.parse.urlencode(query)
    ))
    request = urllib.request.Request(
        delivery_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "AI-Agent-Notifier/1.0"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=5) as response:
        result = json.load(response)
    if not isinstance(result, dict) or not result.get("id"):
        raise RuntimeError("Discord did not confirm a saved message.")

except Exception as e:
    print(f"Discord notification failed: {e}",
          file=sys.stderr)
    sys.exit(1)

print("{}")
