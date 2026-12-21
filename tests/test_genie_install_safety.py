"""genie-install and install-genie must refuse unsafe tarballs and bundle symlinks."""
import enum
import importlib.machinery
import importlib.util
import io
import sys
import tarfile
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, script: Path):
    loader = importlib.machinery.SourceFileLoader(name, str(script))
    spec = importlib.util.spec_from_file_location(name, script, loader=loader)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _stub_databricks():
    """genie-install self-checks its deps at import; supply fakes before loading."""
    if "databricks.sdk.service.workspace" in sys.modules:
        return
    class ImportFormat(enum.Enum):
        AUTO = "AutoFormat"
    workspace = types.ModuleType("databricks.sdk.service.workspace")
    workspace.ImportFormat = ImportFormat
    service = types.ModuleType("databricks.sdk.service")
    service.workspace = workspace
    sdk = types.ModuleType("databricks.sdk")
    sdk.service = service
    databricks = types.ModuleType("databricks")
    databricks.sdk = sdk
    for mod in (databricks, sdk, service, workspace):
        sys.modules[mod.__name__] = mod


class FakeWorkspace:
    def __init__(self):
        self.uploads = {}

    def mkdirs(self, path):
        pass

    def upload(self, path, content, format=None, overwrite=True):
        self.uploads[path] = content.read()


class FakeUser:
    user_name = "tester"


class FakeClient:
    def __init__(self):
        self.workspace = FakeWorkspace()
        self.current_user = types.SimpleNamespace(me=lambda: FakeUser())


class GenieInstallSafetyTests(unittest.TestCase):
    def setUp(self):
        _stub_databricks()
        self.genie = _load("genie_install", ROOT / "scripts/genie-install")
        self.install_genie = _load("install_genie", ROOT / "scripts/install-genie.py")
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)

    def _tarball(self, name, extra_members):
        path = self.tmp / name
        with tarfile.open(path, "w:gz") as tf:
            data = b"name: helix\n"
            info = tarfile.TarInfo("helix/SKILL.md")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
            for info, body in extra_members:
                tf.addfile(info, body)
        return path

    @staticmethod
    def _member(name, target=None, symlink=False):
        info = tarfile.TarInfo(name)
        if symlink:
            info.type = tarfile.SYMTYPE
            info.linkname = target or "/tmp"
        else:
            data = b"escaped\n"
            info.size = len(data)
            return info, io.BytesIO(data)
        return info, None

    def test_unsafe_tarball_and_bundle_symlinks_are_refused(self):
        # 1. Tarball extraction refuses '..'-walking members and symlink members,
        #    writing nothing outside the destination.
        escape_info, escape_body = self._member("../escaped.txt")
        link_info, _ = self._member("helix/out", target="/tmp", symlink=True)
        tgz = self._tarball("malicious.tar.gz", [(escape_info, escape_body), (link_info, None)])
        dest = self.tmp / "extract"
        dest.mkdir()
        with tarfile.open(tgz) as tf:
            with self.assertRaises(SystemExit) as ctx:
                self.genie._safe_extract(tf, dest)
        self.assertEqual(ctx.exception.code, 3)
        self.assertFalse((self.tmp / "escaped.txt").exists())
        self.assertEqual(list(dest.iterdir()), [])

        # 2. A legitimate bundle tarball still extracts cleanly.
        good_tgz = self._tarball("good.tar.gz", [])
        good_dest = self.tmp / "good"
        good_dest.mkdir()
        with tarfile.open(good_tgz) as tf:
            self.genie._safe_extract(tf, good_dest)
        self.assertTrue((good_dest / "helix" / "SKILL.md").is_file())

        # 3. Upload refuses a bundle containing a symlink; nothing is uploaded.
        bundle = self.tmp / "bundle"
        (bundle / "references").mkdir(parents=True)
        (bundle / "SKILL.md").write_text("---\nname: helix\n---\n")
        secret = self.tmp / "secret.txt"
        secret.write_text("confidential")
        (bundle / "notes.md").symlink_to(secret)
        client = FakeClient()
        with self.assertRaises(SystemExit) as ctx:
            self.genie.upload(bundle, "/Users/tester/.assistant/skills/helix", client)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(client.workspace.uploads, {})

        # 4. install-genie.py applies the same filter before uploading.
        with self.assertRaises(SystemExit) as ctx:
            self.install_genie._upload_files(bundle)
        self.assertEqual(ctx.exception.code, 3)

    def test_in_tree_symlinks_extract_and_outside_links_are_refused(self):
        # A tarball shaped like the repository (in-tree skill symlinks) extracts.
        path = self.tmp / "intree.tar.gz"
        data = b"name: helix\n"
        with tarfile.open(path, "w:gz") as tf:
            info = tarfile.TarInfo("repo/skills/helix/SKILL.md")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
            link = tarfile.TarInfo("repo/.agents/skills/helix")
            link.type = tarfile.SYMTYPE
            link.linkname = "../../skills/helix"
            tf.addfile(link)
        dest = self.tmp / "intree"
        dest.mkdir()
        with tarfile.open(path) as tf:
            self.genie._safe_extract(tf, dest)
        made = dest / "repo" / ".agents" / "skills" / "helix"
        self.assertTrue(made.is_symlink())
        self.assertEqual((made / "SKILL.md").read_text(), "name: helix\n")

        # A lone symlink member pointing outside the destination is refused.
        path2 = self.tmp / "lone-link.tar.gz"
        with tarfile.open(path2, "w:gz") as tf:
            info = tarfile.TarInfo("helix/SKILL.md")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
            link = tarfile.TarInfo("helix/out")
            link.type = tarfile.SYMTYPE
            link.linkname = "/tmp"
            tf.addfile(link)
        dest2 = self.tmp / "lone"
        dest2.mkdir()
        with tarfile.open(path2) as tf:
            with self.assertRaises(SystemExit) as ctx:
                self.genie._safe_extract(tf, dest2)
        self.assertEqual(ctx.exception.code, 3)
        self.assertEqual(list(dest2.iterdir()), [])

    def test_combined_symlinks_stay_inside_destination(self):
        links = [self._member("a", target=".", symlink=True),
                 self._member("b", target="a/..", symlink=True)]
        cases = {
            "links": links,
            "file": links + [self._member("b/marker.txt")],
            "nested": links + [self._member("b/marker", target="a", symlink=True)],
        }
        for name, members in cases.items():
            with self.subTest(name):
                tgz = self._tarball(f"{name}.tar.gz", members)
                outer = self.tmp / name
                dest = outer / "dest"
                dest.mkdir(parents=True)
                with tarfile.open(tgz) as tf:
                    with self.assertRaises(SystemExit) as ctx:
                        self.genie._safe_extract(tf, dest)
                self.assertEqual(ctx.exception.code, 3)
                self.assertEqual(list(outer.iterdir()), [dest])

    def test_legitimate_bundles_keep_working(self):
        bundle = self.tmp / "helix"
        (bundle / "references").mkdir(parents=True)
        (bundle / "SKILL.md").write_text("---\nname: helix\n---\n")
        (bundle / "references" / "graph.yml").write_text("nodes: []\n")
        # genie-install collector keeps both regular files, in repo order.
        files = self.genie._bundle_files(bundle)
        self.assertEqual([p.relative_to(bundle).as_posix() for p in files],
                         ["SKILL.md", "references/graph.yml"])
        # install-genie collector agrees.
        files2 = self.install_genie._upload_files(bundle)
        self.assertEqual(sorted(p.name for p in files2), ["SKILL.md", "graph.yml"])
        # And upload succeeds through the fake client.
        client = FakeClient()
        rc = self.genie.upload(bundle, "/Users/tester/.assistant/skills/helix", client)
        self.assertEqual(rc, 0)
        self.assertEqual(client.workspace.uploads["/Users/tester/.assistant/skills/helix/SKILL.md"],
                         b"---\nname: helix\n---\n")


if __name__ == "__main__":
    unittest.main()