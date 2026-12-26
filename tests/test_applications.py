"""Exercise the catalog through the installed Plugin Agent CLI."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


def pa(*args):
    result = subprocess.run(
        ["pa", "--json", *args], cwd=REPO, text=True, capture_output=True, timeout=60,
    )
    if result.returncode:
        raise AssertionError(result.stderr + result.stdout)
    return json.loads(result.stdout)


def build_plugin(name, target, output):
    return Path(pa("build", name, "--target", target, "--output-root", output)["path"])


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_catalog_contracts_and_packages(self):
        expected = {
            "artcraft-" + app: {"antigravity"}
            for app in ("deckcraft", "gridcraft", "pdfcraft", "wordcraft")
        }
        local = {"antigravity", "codex-local", "opencode", "claude-code"}
        expected["artcraft-figcraft"] = {"antigravity", "codex-local", "chatgpt-web"}
        expected["colab"] = local | {"chatgpt-web"}
        expected["github"] = local - {"claude-code"}
        expected["openplc-factoryio"] = local
        self.assertTrue(pa("validate-contract", "--all")["ok"])
        wrappers = [p for p in pa("catalog")["plugins"] if not p.get("nativePath")]
        self.assertEqual({p["name"]: set(p["targets"]) for p in wrappers}, expected)
        packages = pa("build-all", "--output-root", self.root / "all")["packages"]
        self.assertCountEqual([(p["plugin"], p["target"]) for p in packages],
                              [(name, t) for name, targets in expected.items() for t in targets])
        for p in packages:
            with self.subTest(plugin=p["plugin"], target=p["target"]):
                self.assertTrue(Path(p["path"]).is_dir())
                self.assertTrue(pa("check", p["plugin"], "--target", p["target"], "--strict")["ok"])

    def test_artcraft_packages_keep_names_and_mcp_isolated(self):
        expected_skills = {
            "wordcraft": (
                ["artcraft-wordcraft", "wordcraft-document-craft", "wordcraft-review-and-redline"],
                ["wordcraft-document-craft/references/styles-tables-and-references.md"],
            ),
            "deckcraft": (
                ["artcraft-deckcraft", "deckcraft-slide-design"],
                ["deckcraft-slide-design/references/layout-master-and-motion.md"],
            ),
            "pdfcraft": (
                ["artcraft-pdfcraft", "pdfcraft-forms-ocr-and-batch", "pdfcraft-redaction-and-compliance"],
                ["pdfcraft-redaction-and-compliance/references/redaction-pdfa-pdfua.md"],
            ),
            "gridcraft": (
                ["artcraft-gridcraft", "gridcraft-analysis-and-charts", "gridcraft-modeling-and-formulas"],
                ["gridcraft-modeling-and-formulas/references/formula-and-audit-discipline.md"],
            ),
            "figcraft": (
                ["artcraft-figcraft"],
                [],
            ),
        }
        for app, title in (
            ("wordcraft", "WordCraft"), ("deckcraft", "DeckCraft"),
            ("pdfcraft", "PDFCraft"), ("gridcraft", "GridCraft"),
            ("figcraft", "FigCraft"),
        ):
            plugin_id = f"artcraft-{app}"
            skills, references = expected_skills[app]
            with self.subTest(app=app):
                package = build_plugin(plugin_id, "antigravity", self.root / "artcraft")
                manifest = json.loads((package / "plugin.json").read_text())
                self.assertEqual(manifest["name"], plugin_id)
                self.assertEqual(manifest["displayName"], f"PA - ArtCraft - {title}")
                self.assertEqual(len(manifest.get("suggestedPrompts", [])), 3)
                self.assertEqual(sorted(p.name for p in (package / "skills").iterdir()), skills)
                for skill_name in skills:
                    self.assertTrue((package / "skills" / skill_name / "SKILL.md").is_file())
                for ref in references:
                    self.assertTrue((package / "skills" / ref).is_file())
                servers = json.loads((package / "mcp_config.json").read_text())["mcpServers"]
                self.assertEqual(list(servers), ["mcp"])
                self.assertEqual(
                    {variable["name"] for variable in servers["mcp"]["variables"]},
                    {"ARTCRAFT_READ_ROOT", "ARTCRAFT_WRITE_ROOT"},
                )

    def test_artcraft_figcraft_supports_codex_local_and_chatgpt_web(self):
        output = self.root / "figcraft-targets"
        codex_pkg = build_plugin("artcraft-figcraft", "codex-local", output)
        codex_manifest = json.loads((codex_pkg / "plugin.json").read_text())
        codex_ext = codex_manifest["extensions"]["com.openai"]
        self.assertEqual(codex_ext["interface"]["displayName"], "PA - ArtCraft - FigCraft")
        self.assertLessEqual(len(codex_ext["interface"]["shortDescription"]), 30)
        self.assertTrue(codex_ext["requires_local_executor"])
        codex_mcp = json.loads((codex_pkg / "mcp.json").read_text())["mcpServers"]
        self.assertEqual(list(codex_mcp), ["figcraft"])
        self.assertEqual(codex_mcp["figcraft"]["type"], "stdio")
        self.assertEqual(codex_mcp["figcraft"]["args"], ["${PLUGIN_ROOT}/scripts/run-figcraft-codex.sh"])
        launcher = codex_pkg / "scripts/run-figcraft-codex.sh"
        self.assertTrue(launcher.is_file())
        self.assertTrue(os.stat(launcher).st_mode & 0o111)
        skill_dir = codex_pkg / "skills/artcraft-figcraft"
        self.assertTrue((skill_dir / "SKILL.md").is_file())
        for ref in (
            "single-file-architecture.md",
            "design-system-and-authoring.md",
            "design-to-code-and-handoff.md",
        ):
            self.assertTrue((skill_dir / "references" / ref).is_file())

        stub_bin = self.root / "stub-bin"
        stub_bin.mkdir()
        stub_cli = stub_bin / "figcraft-cli"
        stub_cli.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\n", encoding="utf-8")
        stub_cli.chmod(0o755)
        read_dir = self.root / "read"
        write_dir = self.root / "write"
        read_dir.mkdir()
        write_dir.mkdir()
        base_env = {"PATH": f"{stub_bin}:{os.defpath}", "HOME": str(self.root)}
        ok_proc = subprocess.run(
            ["/bin/sh", str(launcher)],
            env=base_env | {"ARTCRAFT_READ_ROOT": str(read_dir), "ARTCRAFT_WRITE_ROOT": str(write_dir)},
            capture_output=True, text=True, check=True, timeout=10,
        )
        self.assertEqual(
            ok_proc.stdout.splitlines(),
            ["mcp", "--when-closed", "headless",
             "--automation-read-root", str(read_dir),
             "--automation-write-root", str(write_dir)],
        )
        bad_proc = subprocess.run(
            ["/bin/sh", str(launcher)],
            env=base_env | {"ARTCRAFT_READ_ROOT": "relative/path", "ARTCRAFT_WRITE_ROOT": str(write_dir)},
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(bad_proc.returncode, 2)

        web_pkg = build_plugin("artcraft-figcraft", "chatgpt-web", output)
        web_manifest = json.loads((web_pkg / "plugin.json").read_text())
        web_ext = web_manifest["extensions"]["com.openai"]
        self.assertEqual(web_ext["interface"]["displayName"], "PA - ArtCraft - FigCraft")
        self.assertNotIn("requires_local_executor", web_ext)
        self.assertFalse((web_pkg / "mcp.json").exists())
        self.assertTrue((web_pkg / "README.md").is_file())
        self.assertIn("ChatGPT Web", (web_pkg / "skills/artcraft-figcraft/SKILL.md").read_text(encoding="utf-8"))

    def test_github_plugin_builds_for_all_supported_targets(self):
        for target in ("antigravity", "codex-local", "opencode"):
            with self.subTest(target=target):
                package = build_plugin("github", target, self.root / "github")
                skill_root = ".opencode/skills" if target == "opencode" else "skills"
                skill = (package / skill_root / "github/SKILL.md").read_text(encoding="utf-8")
                self.assertIn("tier-matrix-and-workarounds.md", skill)
                self.assertIn("api-gotchas-and-patterns.md", skill)
                self.assertIn("ui-only-web-fallback.md", skill)
                for ref in (
                    "tier-matrix-and-workarounds.md",
                    "api-gotchas-and-patterns.md",
                    "ui-only-web-fallback.md",
                ):
                    self.assertTrue((package / skill_root / "github/references" / ref).is_file())

    def test_openplc_factoryio_native_mcp_roundtrip(self) -> None:
        canonical = REPO / "plugins/openplc-factoryio"
        source = Path(os.environ.get("OPENPLC_FACTORYIO_SOURCE", str(canonical)))
        packaged = source / "mcp-server/dist/index.js"
        from_source = source / "files/mcp-server/dist/index.js"
        if not any(p.is_file() for p in (packaged, from_source, source / "dist/index.js")):
            self.skipTest("Set OPENPLC_FACTORYIO_SOURCE to a trusted, locally built runtime")
        launcher = canonical / "files/scripts/run-mcp.sh"

        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "resources/list"},
        ]
        stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
        proc = subprocess.run(
            ["/bin/sh", str(launcher)],
            env=os.environ | {"OPENPLC_FACTORYIO_SOURCE": str(source)},
            input=stdin_payload,
            capture_output=True,
            text=True,
            check=True, timeout=30,
        )
        responses = [json.loads(line) for line in proc.stdout.strip().splitlines()]
        self.assertEqual([r["id"] for r in responses], [1, 2, 3])
        tool_names = {t["name"] for t in responses[1]["result"]["tools"]}
        self.assertEqual(len(tool_names), 11)
        self.assertIn("openplc_ladder", tool_names)
        self.assertIn("factoryio_scene", tool_names)
        resource_uris = {r["uri"] for r in responses[2]["result"]["resources"]}
        self.assertEqual(
            resource_uris,
            {"openplc://exit-codes", "openplc://addressing-rules", "factoryio://prefab-summary"},
        )

    def test_simulator_gateway_allowlist_and_error_ids(self):
        sim_src = REPO / "plugins/openplc-factoryio/files/scripts/simulator-mcp.py"
        spec = importlib.util.spec_from_file_location("simulator_mcp", sim_src)
        sim_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sim_mod)
        self.assertTrue(sim_mod.tool_call_allowed({
            "params": {"name": "factoryio_control", "arguments": {"action": "status"}},
        }))
        self.assertFalse(sim_mod.tool_call_allowed({
            "params": {"name": "factoryio_control", "arguments": {"action": "status", "extra": 1}},
        }))
        self.assertTrue(sim_mod.tool_call_allowed({
            "params": {"name": "factoryio_tags", "arguments": {"action": "read", "items": ["x"]}},
        }))
        self.assertFalse(sim_mod.tool_call_allowed({
            "params": {"name": "factoryio_tags", "arguments": {"action": "read", "bogus": True}},
        }))

        sim_dir = self.root / "sim-proxy"
        sim_dir.mkdir()
        sim_copy = sim_dir / "simulator-mcp.py"
        shutil.copy2(sim_src, sim_copy)
        stub = sim_dir / "run-mcp.sh"
        stub.write_text(
            "#!/bin/sh\n"
            "read -r _line\n"
            "printf '{not-json\\n'\n"
            "read -r _line\n"
            "printf '{\"jsonrpc\":\"2.0\",\"id\":9,\"result\":{}}\\n'\n",
            encoding="utf-8",
        )
        stub.chmod(0o755)
        proxy_in = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 42, "method": "tools/call", "params": "bad"}),
            json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 9, "method": "ping"}),
        ]) + "\n"
        proxy_proc = subprocess.run(
            [sys.executable, "-B", str(sim_copy)],
            input=proxy_in,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        proxy_resps = [json.loads(line) for line in proxy_proc.stdout.strip().splitlines()]
        self.assertEqual(proxy_resps[0]["id"], 42)
        self.assertEqual(proxy_resps[0]["error"]["code"], -32602)
        self.assertEqual(proxy_resps[1]["id"], 7)
        self.assertEqual(proxy_resps[1]["error"]["code"], -32603)
        self.assertEqual(proxy_resps[2]["id"], 9)
        self.assertEqual(proxy_resps[2]["result"], {})
