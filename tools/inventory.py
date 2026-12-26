"""Write the catalog inventory after matching every generated package to a wrapper."""
import json
from pathlib import Path
import sys


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inventory(root, report):
    sources = {}
    expected = set()
    for manifest in sorted(Path("plugins").glob("*/plugin-source.json")):
        source = read(manifest)
        name = source["name"]
        if name != manifest.parent.name or name in {"plugin-agent", "orchestra-platform", "zotero-cite"}:
            raise ValueError(f"Unexpected wrapper ID in {manifest}")
        targets = sorted(source["supported_platforms"])
        sources[name] = {"version": source["version"], "targets": targets}
        expected.update((name, target) for target in targets)

    packages = report["packages"]
    actual = {(p["plugin"], p["target"]) for p in packages}
    if not report["ok"] or not expected or actual != expected or len(packages) != len(expected):
        raise ValueError("Generated package list differs from wrapper manifests")
    output = root / "plugins"
    if {p.name for p in output.iterdir()} != {target for _, target in expected}:
        raise ValueError("Unexpected or missing target directory")
    for profile in output.iterdir():
        names = {n for n, t in expected if t == profile.name}
        if profile.name == "codex-local":
            names.add(".agents")
        if {p.name for p in profile.iterdir()} != names:
            raise ValueError(f"Unexpected or missing entry in {profile.name}")
    for item in output.rglob("*"):
        if item.is_symlink() or item.name in {"mcp-server", ".git", ".venv", ".env", "node_modules"}:
            raise ValueError(f"External runtime or unsafe file in {item}")
    for name, target in expected:
        if read(output / target / name / ".plugin-build.json") != {"plugin": name, "target": target}:
            raise ValueError(f"Wrong identity for {target}/{name}")
    index = read(output / "codex-local/.agents/plugins/marketplace.json")
    entries = [(p["name"], p["source"]["path"]) for p in index["plugins"]]
    if sorted(entries) != sorted((n, "./" + n) for n, t in expected if t == "codex-local"):
        raise ValueError("Unexpected Codex marketplace entries")
    return sources


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = inventory(root, read(Path(sys.argv[2])))
    (root / "inventory.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
