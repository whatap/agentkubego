"""Security baseline checks; run with python3 -m unittest discover -s tests."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCKERFILES = (
    "agentKubeGo-multi-cached.Dockerfile",
    "container-cadvisor-multi-cached.Dockerfile",
    "container-control-plane-helper.Dockerfile",
    "container-debugger-multi-cached.Dockerfile",
    "cadvisor/Dockerfile",
    "controlplane/Dockerfile",
)


class BuildVersionTests(unittest.TestCase):
    def test_module_requires_patched_go_and_net(self):
        module = (ROOT / "go.mod").read_text()
        self.assertRegex(module, r"(?m)^go 1\.26\.12$")
        match = re.search(r"(?m)^\s*golang.org/x/net v(\d+)\.(\d+)\.(\d+)\s", module)
        self.assertIsNotNone(match)
        self.assertGreaterEqual(tuple(map(int, match.groups())), (0, 64, 0))

    def test_all_helper_build_stages_use_patched_go(self):
        for name in DOCKERFILES:
            with self.subTest(dockerfile=name):
                versions = re.findall(
                    r"^FROM\s+.*?golang:([^\s]+)",
                    (ROOT / name).read_text(),
                    re.MULTILINE,
                )
                self.assertEqual(len(versions), 3 if name == DOCKERFILES[0] else 1)
                for version in versions:
                    self.assertEqual(version.split("-")[0], "1.26.12")


if __name__ == "__main__":
    unittest.main()
