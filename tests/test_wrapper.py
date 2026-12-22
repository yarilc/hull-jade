"""Codex-specific launcher checks: the real entry script with Codex's agent part.

The launcher behavior is tested once, for every wrapper, by the shared
tests/test_launcher.py against fixture agent parts. These cases cover what only
Codex's own profile and agent part show: the approval bypass hook and its help,
the protected Codex arguments in each mode, and the API key that follows the
selected policy profile.
"""
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-jade.sh'
FAKE = (ROOT / 'tests/fake_podman.py').read_text()
sys.path.insert(0, str(ROOT / 'tests'))
from test_launcher import build_inputs_hash, synthetic_install  # noqa: E402

EXEC = '/usr/local/bin/codex'
RESTRICTED = ['--no-daemon', '-c', 'sandbox_mode="danger-full-access"']
PROVIDER_ONLY = ['-c', 'check_for_update_on_startup=false', '-c', 'analytics.enabled=false',
                 '-c', 'feedback.enabled=false', '-c', 'otel.exporter="none"',
                 '-c', 'otel.trace_exporter="none"', '-c', 'otel.metrics_exporter="none"',
                 '-c', 'features.apps=false', '-c', 'features.plugins=false',
                 '-c', 'features.remote_plugin=false', '-c', 'features.plugin_discovery_prefetch=false']
RELAY = ['/usr/bin/python3', '-I', '/opt/hull-egress/relay.py']
# Codex's build hook adds the relay's revision module to the core's fixed inputs.
LABEL_INPUTS = ('network/revisions.py',)
BYPASS = '--yolo'
TRUE = ('1', 'true', 'TrUe', 'yes', 'YeS')
FALSE = ('', '0', 'false', 'FaLsE', 'no', 'nO')


class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='codex-wrapper-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        podman = self.bin / 'podman'
        podman.write_text(FAKE)
        podman.chmod(0o755)
        self.project = self.base / 'parent with spaces' / 'my project'
        self.project.mkdir(parents=True)
        self.log = self.base / 'calls.jsonl'
        # The shared launcher tests cover the session container engine; these
        # checks start without it (always-start-session-engine, design D8).
        self.env = {'PATH': str(self.bin) + ':' + os.environ['PATH'], 'HOME': str(self.base / 'host-home'),
                    'HULL_JADE_NETWORK': 'unrestricted', 'HULL_JADE_MAINTENANCE': '1', 'HULL_JADE_ENGINE': '0',
                    'FAKE_LABEL_HASH': build_inputs_hash(ROOT, LABEL_INPUTS), 'FAKE_LOG': str(self.log)}
        fstype = subprocess.run(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(self.base)],
                                text=True, capture_output=True).stdout.strip()
        if fstype in ('virtiofs', 'drvfs', '9p', 'vboxsf', 'fuse.osxfs'):
            # The core keeps guest cache and scratch off host shares, as the reference's test_wrapper.py does.
            native_tmp = tempfile.TemporaryDirectory(prefix='hull-jade-native-')
            self.addCleanup(native_tmp.cleanup)
            native_base = Path(native_tmp.name)
            (native_base / 'cache').mkdir(mode=0o700)
            (native_base / 'state').mkdir(mode=0o700)
            self.env['XDG_CACHE_HOME'] = str(native_base / 'cache')
            self.env['XDG_STATE_HOME'] = str(native_base / 'state')

    def run_wrapper(self, *args, wrapper=WRAPPER, **env):
        self.log.unlink(missing_ok=True)
        return subprocess.run([str(wrapper), *args], cwd=self.project, env=self.env | env, input='input payload',
                              text=True, capture_output=True, timeout=30)

    def calls(self):
        return [json.loads(s) for s in self.log.read_text().splitlines()] if self.log.exists() else []

    def agent_create(self):
        return next(c for c in self.calls() if c[0] == 'create' and not any('.egress=' in a for a in c))

    @staticmethod
    def environment(create):
        return [create[i + 1] for i, arg in enumerate(create) if arg == '--env']

    @staticmethod
    def command(create):
        """Everything after the image: the entrypoint's arguments."""
        return create[next(i for i, a in enumerate(create) if a.startswith('localhost/hull-jade')) + 1:]

    def test_help_documents_the_bypass_and_the_provider_hosts(self):
        result = subprocess.run(['/bin/bash', str(WRAPPER), '--hull-help'], cwd=self.project,
                                env={'PATH': '/usr/bin:/bin', 'HOME': self.env['HOME']},
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        for text in ('HULL_JADE_YOLO', BYPASS, 'OPENAI_API_KEY', 'openai-api-docs',
                     'openai-account: auth.openai.com, chatgpt.com, developers.openai.com',
                     'openai-api: api.openai.com'):
            self.assertIn(text, result.stdout)
        self.assertLess(result.stdout.index('HULL_JADE_NETWORK'), result.stdout.index('HULL_JADE_YOLO'))
        self.assertIn('Host Podman delegation was removed: HULL_JADE_PODMAN=1 stops startup.', result.stdout)
        self.assertFalse(self.log.exists())

    def test_yolo_case_insensitive_and_no_socket(self):
        # Host Podman delegation was removed: no combination mounts a Podman socket.
        for shell, value in itertools.product((False, True), TRUE + FALSE):
            with self.subTest(shell=shell, value=value):
                options = ['--hull-shell'] if shell else []
                result = self.run_wrapper(*options, 'exec', 'prompt with spaces', '', HULL_JADE_YOLO=value)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertEqual(BYPASS in create, not shell and value in TRUE)
                self.assertFalse(any('podman.sock' in a for a in create))
                expected = ['exec', 'prompt with spaces', '']
                if not shell and value in TRUE:
                    expected.insert(0, BYPASS)
                self.assertEqual(create[-len(expected):], expected)
        # A user --yolo is an ordinary Codex argument, not the wrapper's bypass.
        result = self.run_wrapper('--yolo', 'exec', 'prompt', HULL_JADE_YOLO='FaLsE')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.command(self.agent_create()), ['--yolo', 'exec', 'prompt'])
        for shell, value in itertools.product((False, True), ('enabled', '2', ' true ', 'YeS ', ' FaLsE')):
            with self.subTest(shell=shell, invalid=value):
                options = ['--hull-shell'] if shell else []
                result = self.run_wrapper(*options, HULL_JADE_YOLO=value)
                self.assertEqual(result.returncode, 1)
                self.assertIn('HULL_JADE_YOLO', result.stderr)
                self.assertFalse(any(c[0] in ('build', 'create') for c in self.calls()))

    def test_permissions_and_hardening_independent_of_yolo(self):
        # The leftover HULL_JADE_PODMAN opt-in is refused by the shared core
        # (tests/test_launcher.py); here only the bypass hook varies.
        for yolo in ('0', '1'):
            with self.subTest(yolo=yolo):
                result = self.run_wrapper('exec', 'a prompt', '', HULL_JADE_YOLO=yolo)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertEqual(BYPASS in create, yolo == '1')
                self.assertFalse(any('podman.sock' in a for a in create))
                self.assertEqual(create[-3:], ['exec', 'a prompt', ''])
                self.assertNotIn('--privileged', create)
                self.assertEqual([a for a in create if a.startswith('--security-opt')],
                                 ['--security-opt=no-new-privileges'])
                self.assertFalse(any('label=disable' in a for a in create))

    def test_unrestricted_codex_keeps_its_own_sandbox(self):
        for yolo in ('', '1'):
            with self.subTest(yolo=yolo):
                result = self.run_wrapper('exec', 'x', HULL_JADE_YOLO=yolo, OPENAI_API_KEY='host-key')
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertEqual(self.command(create), [*([BYPASS] if yolo else []), 'exec', 'x'])
                self.assertFalse(any('sandbox_mode' in a for a in create))
                self.assertNotIn('--no-daemon', create)
                self.assertFalse(any(a.startswith('check_for_update') for a in create))
                self.assertNotIn('OPENAI_API_KEY', self.environment(create))

    def test_unrestricted_api_key_only_by_explicit_name(self):
        result = self.run_wrapper('exec', 'x', OPENAI_API_KEY='host-key', HULL_JADE_ENV_VARS='OPENAI_API_KEY')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertIn('OPENAI_API_KEY', self.environment(create))
        self.assertNotIn('host-key', ' '.join(create))

    def test_shell_mode_receives_no_codex_arguments(self):
        result = self.run_wrapper('--hull-shell', '-c', 'echo ok', HULL_JADE_YOLO='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertEqual(create[create.index('--entrypoint') + 1], '/bin/bash')
        self.assertEqual(self.command(create), ['-c', 'echo ok'])

    def test_revision_input_change_requires_runtime_image_rebuild(self):
        # The runtime image copies network/revisions.py, so a change to it alone
        # makes the image stale.
        wrapper = synthetic_install(self.base, ROOT, WRAPPER.name)
        result = self.run_wrapper('exec', 'x', wrapper=wrapper)
        self.assertEqual(result.returncode, 0, result.stderr)

        with (wrapper.parent / 'network/revisions.py').open('a') as file:
            file.write('\n# Different runtime input\n')
        result = self.run_wrapper('exec', 'x', wrapper=wrapper)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('is stale for the current build inputs', result.stderr)
        self.assertIn('--hull-build', result.stderr)
        self.assertFalse(any(call[0] in ('create', 'build', 'pull') for call in self.calls()))


class RestrictedTests(WrapperTests):
    """Offline, mirror and provider sessions through a synthetic installation (argument instrumentation only)."""
    def setUp(self):
        super().setUp()
        self.wrapper = synthetic_install(self.base, ROOT, WRAPPER.name)
        self.policy = self.wrapper.parent / 'agent/policies/default.json'
        self.policy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'agent/policies/default.json', self.policy)
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir(mode=0o700)
        self.restricted = {'OPENAI_API_KEY': 'host-key', 'FAKE_NETWORK': '1',
                           'FAKE_INFO': 'true linux true', 'CONTAINER_HOST': 'unix:///run/service.sock'}

    def run_offline(self, *args, **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_JADE_NETWORK='offline',
                                **(self.restricted | env))

    def run_provider(self, *args, profile='openai-api', **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_JADE_NETWORK='provider',
                                HULL_JADE_NETWORK_PROFILE=profile,
                                HULL_JADE_NETWORK_POLICY=str(self.policy),
                                HULL_JADE_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_JADE_EGRESS_IMAGE='sha256:' + 'e' * 64, **(self.restricted | env))

    def run_mirror(self, *args, **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_JADE_NETWORK='mirror',
                                HULL_JADE_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_JADE_EGRESS_IMAGE='sha256:' + 'e' * 64, **(self.restricted | env))

    def tail(self, create):
        """The Codex command after the guard's mode separator and, in provider mode, the relay.

        Since hull-ref-37 the relay takes its mirror mode switch before the command."""
        command = create[create.index('--') + 1:]
        if command[:len(RELAY)] != RELAY:
            return command
        command = command[len(RELAY):]
        return command[1:] if command[:1] in (['--mirror-with-provider'], ['--mirror-only']) else command

    def test_offline_protected_arguments_precede_the_bypass_and_user_arguments(self):
        for yolo in ('', '1'):
            with self.subTest(yolo=yolo):
                result = self.run_offline('-c', 'sandbox_mode="read-only"', 'exec', 'hello world', '',
                                          HULL_JADE_YOLO=yolo)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertIn('--network=none', create)
                self.assertEqual(self.tail(create), [EXEC, *RESTRICTED, *([BYPASS] if yolo else []),
                                                     '-c', 'sandbox_mode="read-only"', 'exec', 'hello world', ''])
                self.assertNotIn('OPENAI_API_KEY', self.environment(create))

    def test_provider_protected_arguments_and_api_key_per_profile(self):
        for profile, yolo in (('openai-api', ''), ('openai-account', '1'), ('openai-api-docs', '1')):
            with self.subTest(profile=profile, yolo=yolo):
                result = self.run_provider('-c', 'analytics.enabled=true', 'exec', 'x', profile=profile,
                                           HULL_JADE_YOLO=yolo)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f'network profile={profile}', result.stderr)
                create = self.agent_create()
                self.assertEqual(self.tail(create), [EXEC, *RESTRICTED, *PROVIDER_ONLY, *([BYPASS] if yolo else []),
                                                     '-c', 'analytics.enabled=true', 'exec', 'x'])
                self.assertEqual('OPENAI_API_KEY' in self.environment(create), profile != 'openai-account')
                self.assertNotIn('host-key', ' '.join(create))

    def test_mirror_protected_arguments_without_provider_overrides(self):
        for yolo in ('', '1'):
            with self.subTest(yolo=yolo):
                result = self.run_mirror('exec', 'x', HULL_JADE_YOLO=yolo)
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                command = create[create.index('--') + 1:]
                # Mirror sessions run the CONNECT frontend beside the mirror (hull-ref-21).
                self.assertEqual(command[:len(RELAY) + 1], [*RELAY, '--mirror-with-provider'])
                self.assertEqual(self.tail(create), [EXEC, *RESTRICTED, *([BYPASS] if yolo else []), 'exec', 'x'])
                self.assertFalse(any(a.startswith('check_for_update') or a.startswith('analytics.') for a in create))
                self.assertNotIn('OPENAI_API_KEY', self.environment(create))
                self.assertNotIn('host-key', ' '.join(create))

    def test_operator_profile_follows_its_authentication_method(self):
        value = json.loads(self.policy.read_text())
        base = value['profiles']['openai-api']
        value['profiles']['custom-api'] = json.loads(json.dumps(base))
        self.policy.write_text(json.dumps(value))
        result = self.run_provider('exec', 'x', profile='custom-api')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('network profile=custom-api', result.stderr)
        self.assertNotIn('OPENAI_API_KEY', self.environment(self.agent_create()))

    def test_account_profile_never_receives_the_api_key(self):
        result = self.run_provider('exec', 'x', profile='openai-account', HULL_JADE_ENV_VARS='OPENAI_API_KEY')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('OPENAI_API_KEY', self.environment(self.agent_create()))
        self.assertIn('OPENAI_API_KEY', result.stderr)

    def test_restricted_shell_receives_no_codex_arguments(self):
        for run in (self.run_offline, self.run_mirror, self.run_provider):
            with self.subTest(mode=run.__name__):
                result = run('--hull-shell', '-c', 'echo ok', HULL_JADE_YOLO='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertEqual(self.tail(create), ['/bin/bash', '-c', 'echo ok'])
                self.assertNotIn(BYPASS, create)

    def test_qualification_probe_receives_no_codex_arguments(self):
        # The shared synthetic installation's control answers qualification-input. Since
        # hull-ref-54 the offline probe runs only in the gate's canonical scratch tree
        # beside the installation, as the gate creates it (network/session.py).
        installation = self.wrapper.parent
        for name in ('qualification_probe.py', 'qualification_runtime.py'):
            shutil.copyfile(ROOT / 'network' / name, installation / 'network' / name)
        phase = installation.parent / ('.hull-jade-qualification-' + 'e' * 32 + '-test') / 'isolated'
        self.project, home = phase / 'project', phase / 'home'
        for path in (phase.parent, phase, self.project, home):
            path.mkdir(mode=0o700)
        input_file = phase / 'input.json'
        input_file.write_text('{}')
        input_file.chmod(0o600)
        # The gate keeps the probe's guest cache and scratch below its fixture home, as in the reference.
        result = self.run_offline('--hull-qualify-probe', HULL_JADE_YOLO='1', HOME=str(home),
                                  XDG_CACHE_HOME='', XDG_STATE_HOME='',
                                  HULL_JADE_STATE_DIR=str(phase / 'state'),
                                  HULL_JADE_QUALIFICATION_INPUT=str(input_file))
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        self.assertEqual(self.tail(create), ['/usr/bin/python3', '-I', '/opt/hull-egress/qualification_probe.py',
                                             'probe'])
        for argument in (BYPASS, '--no-daemon', 'sandbox_mode="danger-full-access"', EXEC):
            self.assertNotIn(argument, create)

    # The unrestricted cases of the parent class run once, there.
    test_help_documents_the_bypass_and_the_provider_hosts = None
    test_yolo_case_insensitive_and_no_socket = None
    test_permissions_and_hardening_independent_of_yolo = None
    test_unrestricted_codex_keeps_its_own_sandbox = None
    test_unrestricted_api_key_only_by_explicit_name = None
    test_shell_mode_receives_no_codex_arguments = None
    test_revision_input_change_requires_runtime_image_rebuild = None


if __name__ == '__main__':
    unittest.main()
