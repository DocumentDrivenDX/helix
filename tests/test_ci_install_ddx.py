"""CI hardening: DDx install workflows must pin install.sh to the release tag."""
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

    def test_shared_installer_pins_and_verifies_install_sh(self):
        text = INSTALLER.read_text(encoding='utf-8')
        self.assertTrue(INSTALLER.is_file(), 'scripts/ci/install-ddx.sh must exist')
        self.assertIn('raw.githubusercontent.com/${DDX_REPO}/${tag}/install.sh', text)
        self.assertIn('install.sh.sha256', text)
        self.assertNotIn('/main/install.sh', text)


if __name__ == '__main__':
    unittest.main()