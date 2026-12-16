"""Create a private local source snapshot without staging files or packaging bench data."""

import hashlib
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def main():
	root = Path(__file__).resolve().parents[1]
	output = Path.home() / ".local" / "state" / "eqac-handoffs"
	output.mkdir(mode=0o700, parents=True, exist_ok=True)
	filename = output / datetime.now(UTC).strftime("eqac-%Y%m%dT%H%M%SZ.zip")
	files = (
		subprocess.check_output(
			["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root
		)
		.decode()
		.split("\0")
	)
	# Keep a narrow source allowlist even when unrelated untracked files exist.
	accepted = {
		"AGENTS.md",
		"README.md",
		"build.md",
		"pyproject.toml",
		"license.txt",
		".gitignore",
		".editorconfig",
		".eslintrc",
		".pre-commit-config.yaml",
	}
	with filename.open("xb") as stream, ZipFile(stream, "w", compression=ZIP_DEFLATED) as archive:
		filename.chmod(0o600)
		for name in sorted(set(files)):
			path = root / name
			if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root):
				continue
			if name in accepted or (
				name.startswith(("eqac/", "docs/public_finance/", "scripts/"))
				and (
					path.suffix in {".md", ".json", ".py", ".cjs", ".js", ".css", ".csv", ".html", ".txt"}
					or path.name in {".gitkeep", ".frappe"}
				)
			):
				archive.write(path, "eqac/" + name)
	with ZipFile(filename) as archive:
		if archive.testzip() or "eqac/docs/public_finance/HANDOFF.md" not in archive.namelist():
			raise RuntimeError("Snapshot integrity check failed")
		print(filename, len(archive.namelist()), "files")
	digest = hashlib.sha256(filename.read_bytes()).hexdigest()
	filename.with_suffix(".zip.sha256").write_text(f"{digest}  {filename.name}\n")
	print(digest)


if __name__ == "__main__":
	main()
