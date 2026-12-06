"""CLI and stdio integration from a clean temporary workspace."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ws = Path(self.temp.name) / "workspace"

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args, expect=0):
        result = subprocess.run([sys.executable, "-m", "ail", *args, "--workspace", str(self.ws)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expect, result.stderr)
        return result.stdout

    def test_full_demo(self):
        self.run_cli("init", "--demo")
        self.assertEqual(json.loads(self.run_cli("ingest"))["facts"], 12)
        self.assertEqual(json.loads(self.run_cli("status"))["state"], "ready")
        self.assertEqual(json.loads(self.run_cli("benchmark"))["failed"], 0)
        result = json.loads(self.run_cli("query", "completed libraries", "--scope", "North"))
        self.assertEqual(result["state"], "conflict")
        artifact = self.ws / "deliverables" / "brief.json"
        self.run_cli("brief", "spent budget", "--scope", "North", "--baseline", "approved_budget", "--actual", "spent_budget", "--output", str(artifact))
        self.assertEqual(json.loads(self.run_cli("verify", str(artifact)))["status"], "structurally_verified")
        md = self.run_cli("render", str(artifact))
        self.assertIn("-30000 credits", md)
        self.assertIn("DRAFT", md)
        self.run_cli("brief", "spent budget", "--scope", "North", "--output", str(artifact), expect=2)
        body = json.loads(artifact.read_text())
        body["comparison"]["delta"] = 100
        artifact.write_text(json.dumps(body))
        self.run_cli("verify", str(artifact), expect=1)
        self.run_cli("render", str(artifact), expect=2)

    def test_stdio_mcp(self):
        self.run_cli("init", "--demo")
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "intelligence_query", "arguments": {"question": "gasto ejecutado", "scope": "North"}}},
        ]
        result = subprocess.run([sys.executable, "-m", "ail.mcp_server", "--workspace", str(self.ws)],
                                input="\n".join(json.dumps(m) for m in messages)+"\n", capture_output=True, text=True, check=True)
        responses = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r["id"] for r in responses], [1,2,3])
        self.assertEqual(responses[0]["result"]["protocolVersion"], "2025-03-26")
        self.assertEqual(json.loads(responses[2]["result"]["content"][0]["text"])["groups"][0]["active"][0]["value"], 70000)

    def test_record_requires_explicit_review(self):
        self.run_cli("init", "--demo")
        self.run_cli("record", "not-a-file.json", expect=2)
