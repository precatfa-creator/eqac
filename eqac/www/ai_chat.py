"""AI chat portal (/ai_chat) for logged-in users.

Deep Chat in the browser posts to `chat`, which forwards to any OpenAI-compatible
/chat/completions endpoint (Gemini by default). Key, model, base URL and system
prompt come from EQAC AI Settings; the key is stored encrypted and never leaves the server.
"""

import frappe
import requests
from frappe.rate_limiter import rate_limit

no_cache = 1

SETTINGS = "EQAC AI Settings"
GEMINI_OPENAI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
MAX_TURNS = 20
MAX_CHARS = 4000


def _settings():
	s = frappe.get_cached_doc(SETTINGS)
	return s, s.get_password("api_key", raise_exception=False)


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/ai_chat"
		raise frappe.Redirect
	context.no_cache = 1
	context.csrf_token = frappe.sessions.get_csrf_token()
	s, key = _settings()
	context.configured = bool(key and s.model)
	context.first_name = frappe.get_cached_value("User", frappe.session.user, "first_name") or frappe.session.user


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=30, seconds=60)
def chat(messages=None):
	s, key = _settings()
	if not (key and s.model):
		return {"error": "خدمة المحادثة غير مهيأة بعد. راجع مدير النظام."}

	if isinstance(messages, str):
		messages = frappe.parse_json(messages)
	# Client roles are untrusted: anything but "ai" is a user turn, so no client-sent system prompt.
	turns = [
		{"role": "assistant" if m.get("role") == "ai" else "user", "content": str(m["text"])[:MAX_CHARS]}
		for m in (messages or [])[-MAX_TURNS:]
		if isinstance(m, dict) and m.get("text")
	]
	if not turns:
		return {"error": "الرسالة فارغة."}
	if s.system_prompt:
		turns.insert(0, {"role": "system", "content": s.system_prompt})

	url = (s.base_url or GEMINI_OPENAI_URL).rstrip("/") + "/chat/completions"
	r = None
	try:
		# Model may list fallbacks ("a, b"): free tiers often answer 429/503 for a busy model.
		for model in [m.strip() for m in s.model.split(",") if m.strip()]:
			r = requests.post(
				url,
				headers={"Authorization": f"Bearer {key}"},
				json={"model": model, "messages": turns},
				timeout=90,
			)
			if r.status_code not in (429, 500, 502, 503, 504):
				break
		r.raise_for_status()
		return {"text": r.json()["choices"][0]["message"]["content"]}
	except Exception:
		# Provider body (quota, bad model) goes to Error Log for admins, not to the user.
		detail = r.text[:2000] if r is not None else ""
		frappe.log_error("EQAC AI chat", f"{url}\n{detail}\n\n{frappe.get_traceback()}")
		if r is not None and r.status_code == 429:
			return {"error": "تم تجاوز حد الاستخدام لدى مزود الخدمة. حاول لاحقاً."}
		return {"error": "تعذر الحصول على رد من خدمة الذكاء الاصطناعي. حاول لاحقاً."}
