"""Opt-in real rootless Podman checks using disposable state and no credentials."""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)
from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-jade.sh'
IMAGE = os.environ.get('HULL_JADE_IMAGE', 'localhost/hull-jade:latest')
ENABLED = os.environ.get('HULL_RUNTIME_TESTS') == '1'


@unittest.skipUnless(ENABLED, 'set HULL_RUNTIME_TESTS=1 for real rootless Podman checks')
class RuntimeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Explicit opt-in failures remain failures, not skipped verification.
        info = subprocess.run(['podman', 'info', '--format',
                               '{{.Host.Security.Rootless}} {{.Host.OS}}'],
                              capture_output=True, text=True, timeout=20)
        if info.returncode or info.stdout.strip() != 'true linux':
            raise AssertionError('Real Linux rootless Podman is required:\n' + info.stdout + info.stderr)
        image = subprocess.run(['podman', 'image', 'exists', IMAGE], timeout=20)
        if image.returncode:
            raise AssertionError('Build the runtime image before opting into tests: ' + IMAGE)

    def setUp(self):
        parent = Path(os.environ.get('CODEX_TEST_ROOT', str(ROOT / '.test-state')))
        parent.mkdir(parents=True, exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='codex-runtime-', dir=parent)).resolve()
        self.addCleanup(shutil.rmtree, self.base)
        # A workspace name of its own: runs on one engine never share a name prefix.
        self.project = self.base / f'project with spaces {secrets.token_hex(3)}'
        self.project.mkdir()
        # The launcher's unrestricted session directory (mktemp -d under TMPDIR)
        # holds bind sources such as the staged CA bundle: like the workspace, it
        # must exist at the same path for the engine service.
        self.native = Path(tempfile.mkdtemp(prefix='codex-session-', dir=os.environ.get('HULL_TEST_STATE_ROOT')))
        self.addCleanup(shutil.rmtree, self.native, True)
        self.state = self.base / 'private-state'
        self.state.mkdir(mode=0o700)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700,
                         'Select a native Linux CODEX_TEST_ROOT or use tests/run-runtime.sh')
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith('CODEX_') and k != 'CONTAINER_CONNECTION'}
        self.host_home = self.base / 'synthetic-host-home'
        self.host_home.mkdir(mode=0o700)
        self.env.update(HOME=str(self.host_home), TMPDIR=str(self.native), CODEX_HOME=str(self.state), HULL_JADE_IMAGE=IMAGE,
                        HULL_JADE_YOLO='0', HULL_JADE_NETWORK='unrestricted', HULL_JADE_MAINTENANCE='1')
        # Sessions start without their container engine, which SessionEngineTests
        # covers: a session then needs no engine image and one container fewer
        # (always-start-session-engine, design D8).
        self.env['HULL_JADE_ENGINE'] = '0'

    def engine(self, *args, **kwargs):
        return subprocess.run(['podman', *args], capture_output=True, text=True,
                              timeout=kwargs.pop('timeout', 30), **kwargs)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def piped(self, script, timeout=90, **env):
        return subprocess.run(['bash', str(WRAPPER), '--hull-shell'], input=script,
                              capture_output=True, text=True, env=self.env | env,
                              cwd=self.project, timeout=timeout)

    def test_build_context_excludes_sensitive_and_unknown_inputs(self):
        context = self.base / 'build-context'
        context.mkdir()
        shutil.copyfile(ROOT / '.containerignore', context / '.containerignore')
        for relative in ('.git/config', '.codex/auth.json', '.env', 'nested/credentials',
                         'nested/cache/sentinel', '.test-state/sentinel', 'docs/sentinel',
                         'tests/sentinel', 'unknown-file', 'nested/Containerfile',
                         'network/bin/hull-egress-guard', 'network/policy.py', 'network/sentinel',
                         'agent/profile.json'):
            path = context / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('DUMMY-NOT-A-CREDENTIAL')
        for name in ('relay.py', 'mux.py', 'revisions.py'):
            (context / 'network' / name).write_text('# relay input')
        # Only the image recipe, the ignore file and the three relay inputs pass.
        (context / 'Containerfile').write_text(
            'FROM ' + IMAGE + '\nCOPY . /context\n'
            'RUN cd /context && test "$(find . -mindepth 1 -type f | sort | tr \'\\n\' \' \')" = '
            '"./.containerignore ./Containerfile ./network/mux.py ./network/relay.py ./network/revisions.py "\n')
        iidfile = self.base / 'test-image-id'
        def remove_image():
            if iidfile.exists():
                self.engine('rmi', '--force', iidfile.read_text().strip())
        self.addCleanup(remove_image)
        result = self.engine('build', '--no-cache', '--iidfile', str(iidfile),
                             '--file', str(context / 'Containerfile'), str(context), timeout=180)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_tools_and_codex_sandbox_without_capabilities(self):
        script = """git init -q repo && git -C repo -c user.name=t -c user.email=t@example.invalid commit -q --allow-empty -m x
! command -v openspec >/dev/null && echo OPENSPEC_ABSENT
nano --version >/dev/null && echo NANO_OK
[ "$(command -v "$EDITOR")" = /usr/bin/nano ] && [ "$VISUAL" = nano ] && echo EDITOR_OK
[ "$(awk '/^[[:space:]]*(un)?set[[:space:]]+historylog([[:space:]]|$)/ { directive = $1 " " $2 } END { print directive }' /etc/nanorc)" = "unset historylog" ] && echo NANORC_OK
echo "UID=$(id -u)"
bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true && echo BWRAP_OK
codex sandbox -- sh -c 'echo CODEX_SANDBOX_RAN; touch denied-file 2>/dev/null && echo CODEX_SANDBOX_WRITE_ALLOWED || echo CODEX_SANDBOX_WRITE_DENIED'
"""
        result = self.piped(script, timeout=120)
        self.assert_success(result)
        for marker in ('OPENSPEC_ABSENT', 'NANO_OK', 'EDITOR_OK', 'NANORC_OK', 'BWRAP_OK',
                       'CODEX_SANDBOX_RAN', 'CODEX_SANDBOX_WRITE_DENIED'):
            self.assertIn(marker, result.stdout, result.stderr)
        self.assertIn(f'UID={os.getuid()}', result.stdout, result.stderr)
        self.assertFalse((self.project / 'denied-file').exists())


if __name__ == '__main__':
    unittest.main()
