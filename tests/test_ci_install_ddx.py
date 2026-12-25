"""CI hardening: DDx install workflows must pin install.sh to the release tag."""
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = (
    ROOT / '.github/workflows/test.yml',
    ROOT / '.github/workflows/pages.yml',
)
INSTALLER = ROOT / 'scripts/ci/install-ddx.sh'
FLOATING_INSTALL = 'raw.githubusercontent.com/DocumentDrivenDX/ddx/main/install.sh'


class CiInstallDdxTests(unittest.TestCase):
    def test_workflows_use_shared_tag_pinned_installer(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                text = path.read_text(encoding='utf-8')
                self.assertIn('bash scripts/ci/install-ddx.sh', text)
                self.assertNotIn(FLOATING_INSTALL, text)

    def test_workflows_set_up_uv_before_the_installer(self):
        for path in WORKFLOWS:
            with self.subTest(workflow=path.name):
                text = path.read_text(encoding='utf-8')
                uv_step = text.find('astral-sh/setup-uv@')
                self.assertNotEqual(uv_step, -1, 'workflow must set up uv')
                self.assertLess(uv_step, text.find('bash scripts/ci/install-ddx.sh'),
                                'install-ddx.sh runs uv, so uv must be set up first')

    def test_shared_installer_pins_and_verifies_install_sh(self):
        text = INSTALLER.read_text(encoding='utf-8')
        self.assertTrue(INSTALLER.is_file(), 'scripts/ci/install-ddx.sh must exist')
        self.assertIn('raw.githubusercontent.com/${DDX_REPO}/${tag}/install.sh', text)
        self.assertIn('install.sh.sha256', text)
        self.assertNotIn('/main/install.sh', text)

    def test_installer_exits_cleanly_without_a_checksum_asset(self):
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / 'bin'
            bin_dir.mkdir()
            fake_curl = (
                '#!/bin/sh\n'
                'out=""\n'
                'while [ $# -gt 0 ]; do\n'
                '  case "$1" in -o) out="$2"; shift;; *) url="$1";; esac\n'
                '  shift\n'
                'done\n'
                'case "$url" in\n'
                '  *install.sh.sha256) exit 22;;\n'
                '  *api.github.com*) printf \'{"content": "ZWNobyBvawo="}\';;\n'
                '  *) if [ -n "$out" ]; then echo "echo ok" > "$out"; fi;;\n'
                'esac\n'
            )
            fake_uv = '#!/bin/sh\nshift\nshift\nexec "$FAKE_UV_PYTHON" "$@"\n'
            for name, body in (('curl', fake_curl), ('uv', fake_uv)):
                path = bin_dir / name
                path.write_text(body)
                path.chmod(path.stat().st_mode | stat.S_IEXEC)
            env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}',
                       GH_TOKEN='x', DDX_TAG='v1.2.3', FAKE_UV_PYTHON=sys.executable)
            result = subprocess.run(['bash', str(INSTALLER)], env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('unbound variable', result.stderr)


if __name__ == '__main__':
    unittest.main()