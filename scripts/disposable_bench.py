"""Create an isolated MariaDB/Redis test bench, or restart only one made by this script."""

import argparse
import getpass
import json
import os
import secrets
import subprocess
import tempfile
import time
from pathlib import Path

BENCH = Path(__file__).resolve().parents[3]
BASE = Path.home() / ".local" / "state" / "eqac-labs"
SITES = {"test-clean.local": ["erpnext", "eqac"], "test-hr.local": ["erpnext", "hrms", "eqac"]}


def run(*args, cwd=None):
	subprocess.run(args, check=True, cwd=cwd)


def start(root):
	socket = root / "mysql.sock"
	if socket.exists() or (root / "redis.sock").exists():
		raise RuntimeError("Existing lab sockets. Check running processes first.")
	run(
		"redis-server",
		"--port",
		"0",
		"--unixsocket",
		root / "redis.sock",
		"--pidfile",
		root / "redis.pid",
		"--save",
		"",
		"--daemonize",
		"yes",
		cwd=root,
	)
	with (root / "db.log").open("a") as log:
		process = subprocess.Popen(
			[
				"mariadbd",
				"--no-defaults",
				f"--datadir={root}/db",
				f"--socket={socket}",
				"--skip-networking",
				f"--pid-file={root}/pid",
				"--character-set-server=utf8mb4",
				"--collation-server=utf8mb4_unicode_ci",
				"--innodb-flush-log-at-trx-commit=2",
			],
			cwd=root,
			start_new_session=True,
			stdin=subprocess.DEVNULL,
			stdout=log,
			stderr=log,
		)
	for _ in range(200):
		if process.poll() is not None:
			raise RuntimeError("MariaDB failed to start. See lab db.log.")
		if socket.exists() and (root / "redis.sock").exists():
			return
		time.sleep(0.1)
	raise TimeoutError("Lab sockets did not start")


def create(root):
	for component in ("apps", "env"):
		(root / component).symlink_to(BENCH / component)
	for directory in ("sites", "logs", "config"):
		(root / directory).mkdir()
	(root / "sites/assets").symlink_to(BENCH / "sites/assets")
	(root / "sites/apps.txt").write_text("frappe\nerpnext\nhrms\neqac\n")
	(root / "sites/common_site_config.json").write_text(
		json.dumps({key: f"unix://{root}/redis.sock" for key in ("redis_cache", "redis_queue")})
	)
	(root / ".eqac-lab").write_text(str(BENCH))
	run("mariadb-install-db", "--no-defaults", f"--datadir={root}/db", cwd=root)
	start(root)
	for site, apps in SITES.items():
		cmd = [
			root / "env/bin/python",
			"-m",
			"frappe.utils.bench_helper",
			"frappe",
			"new-site",
			site,
			"--db-socket",
			root / "mysql.sock",
			"--db-root-username",
			getpass.getuser(),
			"--db-root-password",
			secrets.token_hex(20),
			"--admin-password",
			secrets.token_hex(20),
		]
		for app in apps:
			cmd.extend(["--install-app", app])
		run(*cmd, cwd=root / "sites")
		config = root / "sites" / site / "site_config.json"
		settings = json.loads(config.read_text())
		settings.update(allow_tests=True, eqac_disposable=True)
		config.write_text(json.dumps(settings))
		sync(root, site)


def sync(root, site):
	code = """
import frappe, os, sys
from frappe.model.sync import sync_for
from eqac.public_finance.setup import install_purchase_links, install_payment_links, enable_preparer_lookups
frappe.init(site=sys.argv[1], sites_path=os.getcwd())
if not frappe.conf.eqac_disposable or not frappe.conf.allow_tests:
	raise RuntimeError("Not a disposable site")
frappe.connect()
frappe.flags.in_migrate=True
sync_for("eqac", force=True)
install_purchase_links()
install_payment_links()
enable_preparer_lookups()
frappe.clear_cache()
frappe.db.commit()
frappe.destroy()
"""
	run(root / "env/bin/python", "-c", code, site, cwd=root / "sites")


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("action", choices=["create", "start", "sync", "stop", "test"])
	parser.add_argument("lab", nargs="?", type=Path)
	parser.add_argument("--site", choices=list(SITES))
	args = parser.parse_args()
	os.umask(0o077)
	if args.action == "create":
		BASE.mkdir(parents=True, exist_ok=True)
		root = Path(tempfile.mkdtemp(dir=BASE, prefix="lab-"))
		print(root, flush=True)
		create(root)
		return
	root = args.lab.resolve() if args.lab else None
	if not root or root.parent != BASE.resolve() or (root / ".eqac-lab").read_text() != str(BENCH):
		parser.error("Pass a private lab directory created by this script")
	if args.action == "start":
		start(root)
	elif args.action == "stop":
		run("redis-cli", "-s", root / "redis.sock", "shutdown", "nosave")
		run("mariadb-admin", "--no-defaults", f"--socket={root}/mysql.sock", "shutdown")
	else:
		for site in [args.site] if args.site else SITES:
			if args.action == "sync":
				sync(root, site)
			else:
				run(root / "env/bin/python", "apps/eqac/scripts/test_public_finance.py", site, cwd=root)


if __name__ == "__main__":
	main()
