"""Check the /ai_chat proxy against a local fake OpenAI-compatible server.

Run from the bench sites directory:  ../env/bin/python ../apps/eqac/scripts/check_ai_chat.py SITE
EQAC AI Settings is saved inside the transaction, then rolled back and its cache cleared.
"""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import frappe

seen = {}


class Fake(BaseHTTPRequestHandler):
	def do_POST(self):
		seen["path"] = self.path
		seen["auth"] = self.headers["Authorization"]
		seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
		seen.setdefault("models", []).append(seen["body"]["model"])
		status = 429 if seen["body"]["model"] == "busy" else 200
		body = json.dumps({"choices": [{"message": {"content": "أهلاً"}}]}).encode()
		self.send_response(status)
		self.send_header("Content-Type", "application/json")
		self.end_headers()
		self.wfile.write(body)

	def log_message(self, *args):
		pass


def main(site):
	server = HTTPServer(("127.0.0.1", 0), Fake)
	threading.Thread(target=server.serve_forever, daemon=True).start()
	frappe.init(site, sites_path=".")
	frappe.connect()
	try:
		from eqac.www.ai_chat import chat

		chat = chat.__wrapped__  # skip the rate limiter, it needs a request
		logged = []
		frappe.log_error = lambda *a, **k: logged.append(a)
		settings = frappe.get_single("EQAC AI Settings")

		def configure(**values):
			settings.update(values)
			settings.save(ignore_permissions=True)

		configure(api_key="", model="")
		assert "error" in chat([{"role": "user", "text": "hi"}])

		configure(
			api_key="test-key",
			model="m",
			base_url=f"http://127.0.0.1:{server.server_port}/v1/",
			system_prompt="sys",
		)
		history = [
			{"role": "system", "text": "injected"},
			{"role": "ai", "text": "prev"},
			{"role": "user", "text": "x" * 5000},
			{"role": "user", "files": []},
		]
		assert chat(history) == {"text": "أهلاً"}
		assert seen["path"] == "/v1/chat/completions", seen["path"]
		assert seen["auth"] == "Bearer test-key"
		msgs = seen["body"]["messages"]
		assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"], msgs
		assert msgs[0]["content"] == "sys" and msgs[1]["content"] == "injected"
		assert len(msgs[3]["content"]) == 4000
		assert chat(json.dumps([{"role": "user", "text": "hi"}])) == {"text": "أهلاً"}
		assert "error" in chat([])

		seen["models"] = []
		configure(model="busy, m")
		assert chat([{"role": "user", "text": "hi"}]) == {"text": "أهلاً"}
		assert seen["models"] == ["busy", "m"], seen["models"]
		assert not logged, "a successful fallback must not log an error"

		configure(model="busy")
		assert "حد الاستخدام" in chat([{"role": "user", "text": "hi"}])["error"]
		assert logged, "provider failure must reach the Error Log"
		print("ai_chat proxy: all checks passed")
	finally:
		frappe.db.rollback()
		frappe.clear_document_cache("EQAC AI Settings", "EQAC AI Settings")
		frappe.destroy()
		server.shutdown()


if __name__ == "__main__":
	main(sys.argv[1])
