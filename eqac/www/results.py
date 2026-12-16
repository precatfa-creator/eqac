"""Result inquiry portal (/results).

Demo only: with EQAC Result Portal Settings > Enable Demo Data on, sample lookup values (national numbers must match the required format)
and any six-digit code are accepted. A real OTP is still emailed to the configured
demo recipient (when an outgoing account exists) so the email step can be shown.
No student records exist yet, so with demo off every lookup is refused.
"""

import re
import secrets
import time

import frappe
from frappe.rate_limiter import rate_limit

no_cache = 1

SETTINGS = "EQAC Result Portal Settings"
SERVICES = {
	"result": "النتيجة الأكاديمية",
	"graduation": "شهادة التخرج",
	"statement": "إفادة دراسية",
	"training": "شهادة إتمام دورة تدريبية",
}
METHODS = {"registration", "name", "national", "qr"}
OTP_TTL = 600

DEMO_ACADEMIC = {
	"kind": "academic",
	"name": "أحمد محمد علي (تجريبي)",
	"program": "إدارة الأعمال",
	"term": "الفصل الدراسي الأول",
	"average": "86.2%",
	"status": "ناجح",
	"courses": [
		["مبادئ الإدارة", "91 / 100", "ممتاز"],
		["مبادئ المحاسبة", "85 / 100", "جيد جداً"],
		["الاقتصاد", "88 / 100", "جيد جداً"],
		["الإحصاء", "82 / 100", "جيد جداً"],
		["اللغة الإنجليزية", "85 / 100", "جيد جداً"],
	],
	"total": ["المجموع", "431 / 500", "جيد جداً"],
}
DEMO_CERTIFICATE = {
	"kind": "certificate",
	"name": "أحمد محمد علي (تجريبي)",
	"number": "DEMO-2026-00123",
	"issued": "2026-06-30",
	"program": "إدارة الأعمال",
	"issuer": "مؤسسة تعليمية تجريبية",
	"status": "صادرة",
}


def get_context(context):
	context.no_cache = 1
	context.demo = frappe.db.get_single_value(SETTINGS, "enable_demo")


def _demo_recipient():
	settings = frappe.get_cached_doc(SETTINGS)
	if not settings.enable_demo or not settings.demo_email:
		frappe.throw("الخدمة غير متاحة حالياً.", title="غير متاح")
	return settings.demo_email


def _key(token):
	return f"eqac_result_otp:{token}"


@frappe.whitelist(allow_guest=True, methods=["POST"])
# ponytail: demo-friendly limit; the recipient is fixed in settings, so this only caps mail volume.
@rate_limit(limit=20, seconds=600)
def request_otp(service, method, value):
	value = str(value or "")
	if method == "national":
		value = value.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
		if not re.fullmatch(r"[12][0-9]{11}", value):
			frappe.throw("يجب أن يتكوّن الرقم الوطني من 12 رقمًا وأن يبدأ بـ 1 أو 2.")
	else:
		value = value.strip()
	if service not in SERVICES or method not in METHODS or not value or len(value) > 2048:
		frappe.throw("بيانات الاستعلام غير صحيحة.")
	recipient = _demo_recipient()
	code = f"{secrets.randbelow(10**6):06d}"
	token = secrets.token_urlsafe(24)
	reg = value[-4:] if method in ("registration", "national") else ""
	frappe.cache.set_value(
		_key(token),
		{"code": code, "service": service, "reg": reg, "exp": time.time() + OTP_TTL},
		expires_in_sec=OTP_TTL,
	)
	user, _, domain = recipient.partition("@")
	if not frappe.db.exists("Email Account", {"default_outgoing": 1, "enable_outgoing": 1}):
		return {"token": token, "email": None}  # ponytail: demo runs without mail; any code passes anyway
	frappe.sendmail(
		recipients=[recipient],
		subject=f"رمز التحقق التجريبي: {code}",
		message=(
			'<div dir="rtl" style="font-family:Tahoma,Arial,sans-serif">'
			f"<p>رمز التحقق الخاص باستعلام {SERVICES[service]}:</p>"
			f'<p style="font-size:28px;letter-spacing:6px"><b>{code}</b></p>'
			"<p>صالح لمدة 10 دقائق. هذه رسالة تجريبية من بوابة الاستعلامات.</p></div>"
		),
		now=True,
	)
	return {"token": token, "email": f"{user[:2]}•••@{domain}"}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=60, seconds=600)
def verify_otp(token, code):
	_demo_recipient()
	key = _key(str(token or ""))
	data = frappe.cache.get_value(key)
	if not data or data["exp"] < time.time():
		frappe.cache.delete_value(key)
		frappe.throw("انتهت صلاحية رمز التحقق. اطلب رمزاً جديداً.")
	# ponytail: demo accepts any six digits; compare against data["code"] once real records exist.
	if not re.fullmatch(r"\d{6}", str(code or "")):
		frappe.throw("أدخل رمز التحقق المكوّن من 6 أرقام.")

	frappe.cache.delete_value(key)
	if data["service"] == "result":
		out = dict(DEMO_ACADEMIC)
	else:
		out = dict(DEMO_CERTIFICATE, type=SERVICES[data["service"]])
	out["reg"] = f"•••• {data['reg']}" if data["reg"] else "—"
	return out
