"""Opt-in production-wrapper network acceptance with synthetic state."""
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
import hashlib


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'network'))
from revisions import TLS_ENFORCEMENT  # noqa: E402
sys.path.insert(0, str(ROOT / 'tests'))
from guard_terminal_probe import terminal_skip_reason  # noqa: E402
sys.path.insert(0, str(ROOT / 'setup'))
import engine  # noqa: E402
import qualification_records as records  # noqa: E402
IMAGE = os.environ.get('HULL_JADE_IMAGE', 'localhost/hull-jade:latest')
ENGINE_IMAGE = os.environ.get('HULL_JADE_ENGINE_IMAGE', 'localhost/hull-jade-engine:latest')
# The guard pair each installation takes from the class's guard build.
GUARD_FILES = tuple('network/bin/' + name for name in (records.GUARD, records.GUARD + '.sha256'))


def installation_files():
    """Relative path -> source of this checkout's test installation.

    Every path of the qualified shared code except the guard pair, so a file that
    joins the gate's identity is never missing; Codex's wrapper, agent part,
    profile and policy; the modules setup imports; the engine's build inputs from
    their one list; the whole network/ package.
    """
    names = [path for path in records.SHARED_CODE if path not in GUARD_FILES]
    names += ['hull-jade.sh', 'agent/launcher.sh', 'agent/profile.json', 'agent/policies/default.json',
              'setup/common.py', 'setup/toolchains.py', 'setup/mirrors.py', 'setup/engine.py', 'Containerfile',
              '.containerignore', 'launcher/core.sh', *engine.INPUTS, 'network/resolv.conf']
    names += ['network/' + source.name for source in (ROOT / 'network').glob('*.py')]
    return {name: ROOT / name for name in dict.fromkeys(names)}


def install(root, files):
    """Copy ``files`` below ``root`` with private directories."""
    for relative, source in files.items():
        for parent in reversed(Path(relative).parents[:-1]):
            (root / parent).mkdir(mode=0o700, exist_ok=True)
        shutil.copyfile(source, root / relative)


class NetworkRuntimeInstallation(unittest.TestCase):
    """The test installation holds every qualified file; no real engine needed."""

    def test_checkout_installation_holds_every_qualified_file(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('HULL_TEST_TMPDIR')) as directory:
            install(Path(directory), installation_files())
            missing = [path for path in records.SHARED_CODE
                       if path not in GUARD_FILES and not (Path(directory) / path).is_file()]
            self.assertEqual(missing, [])
        self.assertIn('launcher/macos/guest.py', records.SHARED_CODE)


@unittest.skipUnless(os.environ.get('HULL_RUNTIME_TESTS') == '1', 'requires real rootless engine')
class NetworkRuntime(unittest.TestCase):
    _shared_fixtures = False
    _provider_cache = None

    @classmethod
    def setUpClass(cls):
        cls._shared_fixtures = True
        cls._provider_cache = None
        cls.guard_output = tempfile.TemporaryDirectory(prefix='network-guard-', dir=os.environ.get('HULL_TEST_STATE_ROOT'))
        cls.addClassCleanup(cls.guard_output.cleanup)
        result = subprocess.run(['bash', str(ROOT / 'network/build-guard.sh'), cls.guard_output.name],
            env=os.environ | {'HULL_JADE_MAINTENANCE': '1'}, capture_output=True, text=True, timeout=60)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)

    def engine_profile(self):
        """The engine seccomp profile derived once from the engine host's default, or None without an engine image."""
        cached = Path(self.guard_output.name) / 'engine-seccomp.json'
        if cached.exists():
            return cached
        if subprocess.run(['podman', 'image', 'exists', ENGINE_IMAGE], capture_output=True).returncode:
            return None
        default = subprocess.run(['podman', 'info', '--format', '{{.Host.Security.SECCOMPProfilePath}}'],
                                 capture_output=True, text=True, check=True).stdout.strip()
        content = subprocess.run(['podman', 'run', '--rm', '--network=none', '--volume', default + ':/default.json:ro',
                                  '--entrypoint', 'cat', IMAGE, '/default.json'], capture_output=True, check=True).stdout
        source = Path(self.guard_output.name) / 'default-seccomp.json'
        source.write_bytes(content)
        sys.path.insert(0, str(ROOT / 'setup'))
        import engine as engine_module
        engine_module.write_seccomp(source, cached)
        return cached

    def podman(self, *args):
        result = subprocess.run(['podman', *args], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.strip()

    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix='network-runtime-', dir=os.environ.get('HULL_TEST_STATE_ROOT')))
        self.addCleanup(shutil.rmtree, self.base)
        self.install = Path(self.guard_output.name) / 'installed' if self._shared_fixtures else self.base / 'installed'
        self.install.mkdir(mode=0o700, exist_ok=True)
        # Every qualified file, so the gate's identity never misses one (installation_files).
        install(self.install, installation_files())
        self.wrapper = self.install / 'hull-jade.sh'
        self.wrapper.chmod(0o700)
        binary_dir = self.install / 'network/bin'
        binary_dir.mkdir(mode=0o700, exist_ok=True)
        for name in ('hull-egress-guard', 'hull-egress-guard.sha256'):
            (binary_dir / name).unlink(missing_ok=True)
            shutil.copyfile(Path(self.guard_output.name) / name, binary_dir / name)
        (binary_dir / 'hull-egress-guard').chmod(0o500)
        # With the engine image prepared, the installation gets the engine's seccomp
        # profile as setup would write it (qualification then covers the engine).
        engine_profile = self.engine_profile()
        if engine_profile:
            shutil.copyfile(engine_profile, self.install / 'launcher/engine/seccomp.json')
        # A workspace name of its own: runs on one engine never share a name prefix.
        self.project = self.base / f'project-{secrets.token_hex(3)}'
        self.project.mkdir()
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir(mode=0o700)
        (self.base / 'home').mkdir(mode=0o700)
        # Sessions start without their container engine (always-start-session-engine,
        # design D8).
        self.env = {'PATH': os.environ['PATH'], 'HOME': str(self.base / 'home'),
                    'CONTAINER_HOST': os.environ['CONTAINER_HOST'],
                    # Ordinary launches require explicit mode since N20.
                    'HULL_JADE_NETWORK': 'offline',
                    'HULL_JADE_STATE_DIR': str(self.base / 'state'),
                    'HULL_JADE_IMAGE': IMAGE,
                    'HULL_JADE_ENGINE': '0',
                    'HULL_JADE_NETWORK_RUNTIME_DIR': str(self.runtime)}
        self._qualified = set()

    def ensure_qualification(self, environment):
        values = self.env | environment
        # Prepare real reports on the same protected installation. Never copy or
        # fabricate receipts; both state modes are covered by each actual gate.
        inputs = {key:value for key,value in values.items() if key.startswith('HULL_JADE_')
                  and key not in ('HULL_JADE_STATE_DIR','HULL_JADE_NETWORK_RUNTIME_DIR')}
        for key in ('HULL_JADE_NETWORK_POLICY','HULL_JADE_CA_BUNDLE'):
            path = values.get(key)
            if path and Path(path).is_file():
                inputs[key + '_sha256'] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        token = json.dumps(inputs,sort_keys=True)
        if token in self._qualified:
            return
        clean = {key:value for key,value in values.items() if not key.startswith('NETWORK_')}
        clean['PATH'] = self.env['PATH']
        check = subprocess.run(['python3','-I',str(self.install/'network/qualify.py'),'check'],
            cwd=self.project,env=clean,capture_output=True,text=True,timeout=360)
        if check.returncode:
            result = subprocess.run([str(self.wrapper),'--hull-qualify'],cwd=self.project,
                env=clean,capture_output=True,text=True,timeout=360)
            self.assert_success(result)
        self._qualified.add(token)

    def shell(self, script, qualify=True, **environment):
        if qualify:
            self.ensure_qualification(environment)
        return subprocess.run([str(self.wrapper), '--hull-shell'], cwd=self.project,
                              env=self.env | environment, input='set -Eeuo pipefail\n' + script,
                              text=True, capture_output=True, timeout=45)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def sessions(self):
        """Session directories left in the runtime directory; retained traffic logs stay in netlog/."""
        return (path for path in self.runtime.iterdir() if path.name != 'netlog')

    def owned_proxies(self):
        # Other operators/tests can legitimately have the same role label.
        # Attribute resources to this disposable runtime, never to the role alone.
        owned = []
        for ident in self.podman('ps', '--all', '--no-trunc', '--filter',
                                 'label=io.hull-jade.egress', '--format', '{{.ID}}').splitlines():
            result = subprocess.run(['podman', 'inspect', '--format', '{{json .Mounts}}', ident],
                                    capture_output=True, text=True, timeout=10)
            if result.returncode and ('no such' in result.stderr or 'not known' in result.stderr):
                continue  # A concurrent foreign session may have exited.
            self.assertEqual(result.returncode, 0, result.stderr)
            if any(Path(mount['Source']).is_relative_to(self.runtime)
                   for mount in json.loads(result.stdout) if mount.get('Source')):
                owned.append(ident)
        return owned

    def test_leftover_delegation_opt_in_and_other_values(self):
        # Host Podman delegation was removed: the exact old opt-in stops every
        # restricted launch, and other values or the old socket override change nothing.
        _, provider = self.provider_fixture()
        for mode in ('offline', 'provider'):
            # Provider mode checks its own settings first, so the grid supplies them.
            settings = provider if mode == 'provider' else {}
            for state in ('', self.env['HULL_JADE_STATE_DIR']):
                for shell in (False, True):
                    for yolo in ('0', '1'):
                        result = subprocess.run([str(self.wrapper), *(['--hull-shell'] if shell else ['--version'])],
                            cwd=self.project, env=self.env | settings | {'HULL_JADE_NETWORK':mode,
                                'HULL_JADE_STATE_DIR':state, 'HULL_JADE_YOLO':yolo,
                                'HULL_JADE_PODMAN':'1'}, input='', capture_output=True, text=True, timeout=10)
                        self.assertEqual(result.returncode, 1)
                        self.assertIn('HULL_JADE_PODMAN=1: host Podman delegation was removed', result.stderr)
        for mode in ('offline', 'provider'):
            for state in ('', self.env['HULL_JADE_STATE_DIR']):
                environment = provider | {'HULL_JADE_NETWORK':mode}
                result = self.shell('test ! -S /run/podman/podman.sock; test -z "${CONTAINER_HOST+x}"\n',
                    **environment, HULL_JADE_STATE_DIR=state,
                    HULL_JADE_PODMAN='true', HULL_JADE_PODMAN_SOCKET='/absent/disabled.sock')
                self.assert_success(result)

    def provider_fixture(self):
        if self._shared_fixtures and type(self)._provider_cache:
            context, fixture_id, value = type(self)._provider_cache
            policy_file = self.install/'test-policy.json'
            policy_file.write_text(json.dumps(value)); policy_file.chmod(0o600)
            self.policy_file = policy_file
            shutil.copyfile(context/'cert.pem',self.project/'cert.pem')
            return context, dict(HULL_JADE_NETWORK='provider',
                HULL_JADE_NETWORK_POLICY=str(policy_file),HULL_JADE_NETWORK_PROFILE='controlled-test',
                HULL_JADE_EGRESS_IMAGE=fixture_id)
        context = (Path(self.guard_output.name) if self._shared_fixtures else self.base) / 'fixture'
        context.mkdir(mode=0o700)
        # Build production proxy from the checked-out source and pin the result
        # by immutable image ID for this disposable operator policy invocation.
        proxy_tag = 'localhost/hull-jade-egress-test-' + uuid.uuid4().hex
        cleanup = type(self).addClassCleanup if self._shared_fixtures else self.addCleanup
        cleanup(self.podman, 'rmi', '--force', proxy_tag)
        self.podman('build', '--pull=never', '--tag', proxy_tag, '--file',
                    str(ROOT / 'network/Containerfile'), str(ROOT / 'network'))
        proxy_id = self.podman('image', 'inspect', '--format', '{{.Id}}', proxy_tag)
        self.podman('run', '--rm', '--network=none', '--userns=keep-id',
                    '--user', f'{os.getuid()}:{os.getgid()}', '--volume', f'{context}:/fixture:rw',
                    '--entrypoint', 'openssl', IMAGE, 'req', '-x509', '-newkey', 'rsa:2048',
                    '-nodes', '-days', '1', '-subj', '/CN=localhost.localdomain', '-addext',
                    'subjectAltName=DNS:localhost.localdomain,DNS:alternate.test,DNS:api.openai.com,DNS:auth.openai.com,DNS:chatgpt.com,DNS:ab.chatgpt.com,DNS:platform.openai.com,'
                    'DNS:developers.openai.com,DNS:mcp.example.com',
                    # Codex's rustls verifier rejects a CA certificate used as the server certificate.
                    '-addext', 'basicConstraints=critical,CA:FALSE', '-addext', 'extendedKeyUsage=serverAuth',
                    '-keyout', '/fixture/key.pem',
                    '-out', '/fixture/cert.pem')
        shutil.copyfile(ROOT / 'tests/network_tls_fixture.py', context / 'upstream.py')
        (context / 'Containerfile').write_text(f'FROM {proxy_id}\nCOPY cert.pem key.pem upstream.py /test/\nENTRYPOINT ["python3", "/test/upstream.py"]\n')
        # Synthetic key is world-readable inside only this disposable test image.
        (context / 'key.pem').chmod(0o644)
        fixture_tag = 'localhost/codex-tls-test-' + uuid.uuid4().hex
        cleanup(self.podman, 'rmi', '--force', fixture_tag)
        self.podman('build', '--pull=never', '--tag', fixture_tag, str(context))
        fixture_id = self.podman('image', 'inspect', '--format', '{{.Id}}', fixture_tag)
        value = json.loads((ROOT / 'agent/policies/default.json').read_text())
        value['profiles']['controlled-test'] = {'authentication': 'custom', 'disable_optional_traffic': True,
            'destinations': [{'host': 'localhost.localdomain', 'port': 8443, 'addresses': ['127.0.0.1', '::1']}]}
        for name in ('api', 'account', 'api-docs'):
            profile = json.loads(json.dumps(value['profiles']['openai-' + name]))
            for destination in profile['destinations']:
                destination['addresses'] = ['127.0.0.1']
            value['profiles']['controlled-' + name] = profile
        policy_file = self.install / 'test-policy.json'
        policy_file.write_text(json.dumps(value))
        shutil.copyfile(context / 'cert.pem', self.project / 'cert.pem')
        environment = {'HULL_JADE_NETWORK': 'provider',
                       'HULL_JADE_NETWORK_POLICY': str(policy_file),
                       'HULL_JADE_NETWORK_PROFILE': 'controlled-test',
                       'HULL_JADE_EGRESS_IMAGE': fixture_id}
        import sys
        sys.path.insert(0, str(ROOT / 'network'))
        from policy import revision
        print('controlled TLS evidence: proxy=' + proxy_id + ' fixture=' + fixture_id
              + ' enforcement=' + TLS_ENFORCEMENT + ' policy=' + revision(value), flush=True)
        self.policy_file = policy_file
        if self._shared_fixtures:
            type(self)._provider_cache = (context, fixture_id, value)
        return context, environment

    def test_tls_destination_binding_controlled_profiles(self):
        _, environment = self.provider_fixture()
        shutil.copyfile(ROOT / 'tests/tls_binding_fixture.py', self.project / 'binding.py')
        for profile, hosts in (('controlled-test', 'localhost.localdomain'),
                               ('controlled-api', 'api.openai.com'),
                               ('controlled-account', 'auth.openai.com,chatgpt.com,developers.openai.com')):
            result = self.shell('python3 binding.py ' + hosts + '\n', **(environment | {
                'HULL_JADE_NETWORK_PROFILE': profile}))
            self.assert_success(result)
            self.assertIn('tls-destination-binding-ok', result.stdout)
        # N21: hosts removed from the account inventory are policy denials, even
        # though the fixture resolver and certificate would still serve them.
        result = self.shell("""python3 - <<'PY'
import socket
for host in ('ab.chatgpt.com', 'platform.openai.com'):
    connection = socket.create_connection(('127.0.0.1', 18080), 5)
    connection.sendall(('CONNECT ' + host + ':443 HTTP/1.1\\r\\n\\r\\n').encode())
    response = connection.recv(64)
    assert not response.startswith(b'HTTP/1.1 200'), response
    connection.close()
print('removed-account-hosts-denied')
PY
""", **(environment | {'HULL_JADE_NETWORK_PROFILE': 'controlled-account'}))
        self.assert_success(result)
        self.assertIn('removed-account-hosts-denied', result.stdout)
        self.assertIn('policy-denied', result.stderr)
        self.assertIn('ab.chatgpt.com', result.stderr)

    def test_documentation_mcp_host_only_with_account_and_api_docs(self):
        _, environment = self.provider_fixture()
        shutil.copyfile(ROOT / 'tests/tls_binding_fixture.py', self.project / 'binding.py')
        for profile, hosts in (('controlled-api-docs', 'api.openai.com,developers.openai.com'),
                               ('controlled-account', 'auth.openai.com,chatgpt.com,developers.openai.com')):
            result = self.shell('python3 binding.py ' + hosts + '\n', **(environment | {
                'HULL_JADE_NETWORK_PROFILE': profile}))
            self.assert_success(result)
            self.assertIn('tls-destination-binding-ok', result.stdout)
        denial = """python3 - <<'PY'
import socket, sys
for host in sys.argv[1:] or %s:
    connection = socket.create_connection(('127.0.0.1', 18080), 5)
    connection.sendall(('CONNECT ' + host + ':443 HTTP/1.1\\r\\n\\r\\n').encode())
    response = connection.recv(64)
    assert not response.startswith(b'HTTP/1.1 200'), (host, response)
    connection.close()
print('hosts-denied')
PY
"""
        # The documentation host is denied under the exact API profile, and other
        # MCP-like hosts stay denied under the profiles that admit it.
        for profile, hosts in (('controlled-api', ('developers.openai.com',)),
                               ('controlled-account', ('mcp.example.com', 'ab.chatgpt.com')),
                               ('controlled-api-docs', ('mcp.example.com', 'chatgpt.com'))):
            result = self.shell(denial % (hosts,), **(environment | {'HULL_JADE_NETWORK_PROFILE': profile}))
            self.assert_success(result)
            self.assertIn('hosts-denied', result.stdout)
            self.assertIn('policy-denied', result.stderr)
            self.assertIn(hosts[0], result.stderr)

    @unittest.skipUnless(os.environ.get('HULL_EXTERNAL_TESTS') == '1',
                         'contacts developers.openai.com; set HULL_EXTERNAL_TESTS=1')
    def test_real_documentation_mcp_through_the_production_proxy(self):
        # Credential-free: `codex mcp list` probes the server without a model call.
        proxy_tag = 'localhost/hull-jade-egress-test-' + uuid.uuid4().hex
        self.addCleanup(self.podman, 'rmi', '--force', proxy_tag)
        self.podman('build', '--pull=never', '--tag', proxy_tag, '--file',
                    str(ROOT / 'network/Containerfile'), str(ROOT / 'network'))
        proxy_id = self.podman('image', 'inspect', '--format', '{{.Id}}', proxy_tag)
        policy_file = self.install / 'real-policy.json'
        shutil.copyfile(ROOT / 'agent/policies/default.json', policy_file)
        policy_file.chmod(0o600)
        state = self.base / 'mcp-state'
        (state / '.codex').mkdir(parents=True, mode=0o700)
        state.chmod(0o700)
        (state / '.codex/config.toml').write_text(
            '[mcp_servers.openaiDeveloperDocs]\nurl = "https://developers.openai.com/mcp"\n')
        environment = {'HULL_JADE_NETWORK': 'provider', 'HULL_JADE_NETWORK_POLICY': str(policy_file),
                       'HULL_JADE_EGRESS_IMAGE': proxy_id, 'HULL_JADE_STATE_DIR': str(state)}
        results = {}
        for profile in ('openai-account', 'openai-api'):
            result = self.shell('codex mcp list </dev/null || true\n',
                                **(environment | {'HULL_JADE_NETWORK_PROFILE': profile}))
            self.assert_success(result)
            results[profile] = result
            print(f'documentation MCP under {profile}:', result.stdout.strip().splitlines()[-1:],
                  'denied' if 'developers.openai.com' in result.stderr else 'not denied', flush=True)
        self.assertNotIn('developers.openai.com', results['openai-account'].stderr)
        self.assertIn('policy-denied', results['openai-api'].stderr)
        self.assertIn('developers.openai.com', results['openai-api'].stderr)

    def test_provider_uses_real_proxy_and_cleans_resources(self):
        context, environment = self.provider_fixture()
        # An unrelated container with the same role label must survive cleanup.
        foreign = self.podman('create', '--network=none', '--label',
            'io.hull-jade.egress=unrelated-fixture', '--volume',
            f'{self.base}:/unrelated:ro', '--entrypoint', '/bin/true', IMAGE)
        self.addCleanup(self.podman, 'rm', '--force', '--ignore', foreign)
        result = self.shell("""test "$HTTP_PROXY" = http://127.0.0.1:18080
test "$http_proxy" = "$HTTP_PROXY"
test "$NO_PROXY" = localhost,127.0.0.1,::1
test -z "${ALL_PROXY+x}"
test -z "${SSL_CERT_FILE+x}${REQUESTS_CA_BUNDLE+x}${CURL_CA_BUNDLE+x}${NODE_EXTRA_CA_CERTS+x}"
test ! -e /config/policy.json
test ! -e /logs/denials.jsonl
test "$(curl --fail --silent --show-error --max-time 10 --cacert cert.pem https://localhost.localdomain:8443/)" = controlled-production-proxy-ok
test "$(curl --fail --silent --show-error --max-time 10 --cacert cert.pem https://localhost.localdomain:8443/stream)" = abc
if curl --silent --show-error --max-time 3 https://localhost.localdomain:8443/; then exit 43; fi
if curl --silent --show-error --max-time 3 https://unapproved.test/; then exit 41; fi
if curl --location --fail --silent --show-error --max-time 3 --cacert cert.pem https://localhost.localdomain:8443/redirect; then exit 44; fi
if curl --fail --silent --show-error --max-time 3 https://localhost.localdomain.evil.test:8443/; then exit 45; fi
if curl --fail --silent --show-error --max-time 3 https://localhost.localdomain:8444/; then exit 46; fi
if curl --noproxy '' --fail --silent --show-error --max-time 3 https://127.0.0.1:8443/; then exit 47; fi
if curl --fail --silent --show-error --max-time 3 http://127.0.0.1:18080/admin; then exit 48; fi
if env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy curl --max-time 3 https://1.1.1.1/; then exit 42; fi
python3 - <<'PY'
import socket,ssl
connection=socket.create_connection(('127.0.0.1',18080),3)
connection.sendall(b'CONNECT localhost.localdomain:8443 HTTP/1.1\\r\\n\\r\\n')
response=b''
while not response.endswith(b'\\r\\n\\r\\n'): response+=connection.recv(1)
assert b'200' in response
context=ssl.create_default_context(cafile='cert.pem')
with context.wrap_socket(connection,server_hostname='localhost.localdomain') as secure:
    secure.sendall(b'GET /websocket HTTP/1.1\\r\\nHost: localhost.localdomain\\r\\nUpgrade: websocket\\r\\nConnection: Upgrade\\r\\nSec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\\r\\nSec-WebSocket-Version: 13\\r\\n\\r\\n')
    response=b''
    while not response.endswith(b'\\r\\n\\r\\n'): response+=secure.recv(1)
    assert b'101' in response
    assert secure.recv(4)==b'\\x81\\x02ok'
PY
""", **environment)
        self.assert_success(result)
        self.assertIn('profile=controlled-test', result.stderr)
        self.assertFalse(list(self.sessions()), 'session transport/configuration leaked')
        self.assertIn('policy-denied', result.stderr)
        self.assertNotIn('fixture-secret-token', result.stderr)
        ca_result = self.shell("""test "$SSL_CERT_FILE" = /hull-home/ca/bundle.pem
test "$REQUESTS_CA_BUNDLE" = "$SSL_CERT_FILE"
test "$CURL_CA_BUNDLE" = "$SSL_CERT_FILE"
test "$NODE_EXTRA_CA_CERTS" = "$SSL_CERT_FILE"
test ! -w "$SSL_CERT_FILE"
test "$(curl --fail --silent --show-error --max-time 10 https://localhost.localdomain:8443/)" = controlled-production-proxy-ok
""", **environment, HULL_JADE_TRUST_HOST_CA='1',
            HULL_JADE_CA_BUNDLE=str(context / 'cert.pem'))
        self.assert_success(ca_result)
        self.assertEqual((self.base / 'state/ca').stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.base / 'state/ca').stat().st_uid, os.getuid())
        self.assertFalse(list(self.sessions()))
        self.assertEqual(self.owned_proxies(), [])
        self.podman('container', 'exists', foreign)

    def test_guarded_arguments_stdin_status_and_tty_both_state_modes(self):
        import pty
        context = self.base / 'invocation-fixture'
        context.mkdir()
        source = '''#!/usr/bin/python3
import errno,json,socket,sys
try: socket.socket(socket.AF_UNIX)
except OSError as error: assert error.errno==errno.EPERM
else: raise AssertionError('guard missing')
if sys.argv[1:]==['--version']:
 print('Synthetic invocation fixture'); sys.exit(0)
is_terminal=sys.stdin.isatty()
print(json.dumps({'argv':sys.argv[1:],'stdin':'' if is_terminal else sys.stdin.read(),'tty':is_terminal}),flush=True)
sys.exit(37)
'''
        (context / 'codex-fixture').write_text(source)
        (context / 'Containerfile').write_text(f'FROM {IMAGE}\nRUN rm -f /usr/local/bin/codex\nCOPY codex-fixture /usr/local/bin/codex\nRUN chmod 555 /usr/local/bin/codex\n')
        tag = 'localhost/codex-invocation-test-' + uuid.uuid4().hex
        self.addCleanup(self.podman, 'rmi', '--force', tag)
        self.podman('build', '--pull=never', '--tag', tag, str(context))
        for state in ('', self.env['HULL_JADE_STATE_DIR']):
            environment = self.env | {'HULL_JADE_STATE_DIR': state, 'HULL_JADE_IMAGE': tag}
            self.ensure_qualification(environment)
            arguments = ['-p', 'space value', '', '--help']
            try:
                result = subprocess.run([str(self.wrapper), *arguments], cwd=self.project, env=environment,
                    input='synthetic stdin\n', capture_output=True, text=True, timeout=30)
            except subprocess.TimeoutExpired as error:
                self.fail(f'guarded pipe timed out; isolated={bool(state)} stdout={error.stdout!r} stderr={error.stderr!r}')
            self.assertEqual(result.returncode, 37, result.stdout + result.stderr)
            # Restricted launches prepend the protected sandbox override.
            override = ['--no-daemon', '-c', 'sandbox_mode="danger-full-access"']
            self.assertEqual(json.loads(result.stdout), {'argv':[*override, *arguments], 'stdin':'synthetic stdin\n', 'tty':False})
            with self.subTest(terminal=True, isolated=bool(state)):
                # Where no terminal attaches to a read-only /dev through the runner's client
                # (guard_terminal_probe), the terminal case skips. The piped case above still runs.
                reason = terminal_skip_reason(IMAGE)
                if reason:
                    self.skipTest(reason)
                master, slave = pty.openpty()
                try:
                    proc = subprocess.Popen([str(self.wrapper), '--tty-probe'], cwd=self.project, env=environment,
                        stdin=slave, stdout=slave, stderr=subprocess.PIPE)
                    os.close(slave); slave = -1
                    _, error = proc.communicate(timeout=30)
                    self.assertEqual(proc.returncode, 37, error.decode())
                    output = b''
                    while True:
                        try:
                            data = os.read(master, 65536)
                        except OSError:
                            break
                        if not data: break
                        output += data
                    records = [json.loads(line) for line in output.decode().splitlines() if line.startswith('{"argv"')]
                    self.assertEqual(records, [{'argv':[*override, '--tty-probe'], 'stdin':'', 'tty':True}])
                finally:
                    if slave >= 0: os.close(slave)
                    os.close(master)

    def test_cli_permission_modes_api_key_and_optional_controls_both_state_modes(self):
        _, environment = self.provider_fixture()
        for state in ('', self.env['HULL_JADE_STATE_DIR']):
            values = self.env | environment | {'HULL_JADE_STATE_DIR': state,
                                               'OPENAI_API_KEY': 'synthetic-not-a-real-key'}
            # The key reaches only the exact API profile; shell mode gets no -c overrides.
            for profile, check in (('controlled-test', 'test -z "${OPENAI_API_KEY+x}"'),
                                   ('openai-api', 'test "$OPENAI_API_KEY" = synthetic-not-a-real-key')):
                with self.subTest(state=state, profile=profile):
                    result = self.shell(check + '\n', **(environment | {
                        'HULL_JADE_STATE_DIR': state, 'HULL_JADE_NETWORK_PROFILE': profile,
                        'OPENAI_API_KEY': 'synthetic-not-a-real-key'}))
                    self.assert_success(result)
            for flags, yolo in ((['--version'], '0'), (['--dangerously-bypass-approvals-and-sandbox', '--version'], '0'),
                                (['--version'], '1')):
                with self.subTest(state=state, flags=flags, yolo=yolo):
                    result = subprocess.run([str(self.wrapper), *flags], cwd=self.project,
                                            env=values | {'HULL_JADE_YOLO': yolo}, input='',
                                            text=True, capture_output=True, timeout=30)
                    self.assert_success(result)
                    cli_version = re.search(r'^ARG CODEX_VERSION=(\S+)$',
                                            (ROOT / 'Containerfile').read_text(), re.MULTILINE)[1]
                    self.assertIn(f'codex-cli {cli_version}', result.stdout)
            self.assertFalse(list(self.sessions()))

    def test_actual_codex_shell_tool_with_synthetic_responses_api(self):
        context, environment = self.provider_fixture()
        # The controlled custom profile and fixture CA authorize only this local
        # synthetic API. No account state, real key or external model is involved.
        # The wrapper's protected override disables Codex's own sandbox, which
        # cannot start under the guard; the tool still has no Unix sockets.
        provider = ('model_providers.fixture={name="fixture",base_url="https://localhost.localdomain:8443/v1",'
                    'wire_api="responses"}')
        arguments = ['exec', '--skip-git-repo-check', '-c', 'model_provider=fixture', '-c', provider,
                     '-m', 'fixture-model', 'fixture-tool-operation']
        for state in ('', self.env['HULL_JADE_STATE_DIR']):
            with self.subTest(state=state):
                sentinel = self.project / 'codex-tool-sentinel'
                sentinel.unlink(missing_ok=True)
                values = environment | {'HULL_JADE_STATE_DIR': state, 'HULL_JADE_TRUST_HOST_CA': '1',
                                        'HULL_JADE_CA_BUNDLE': str(context / 'cert.pem')}
                self.ensure_qualification(values)
                result = subprocess.run([str(self.wrapper), *arguments], cwd=self.project, env=self.env | values,
                                        input='', text=True, capture_output=True, timeout=60)
                self.assert_success(result)
                self.assertIn('sandbox: danger-full-access', result.stdout + result.stderr)
                self.assertIn('fixture-tool-complete', result.stdout + result.stderr)
                self.assertEqual(sentinel.read_text(), 'actual-codex-tool-ok')

    def test_codex_native_sandbox_fails_closed_under_the_guard(self):
        # Measured for Codex 0.173.0 (the Landlock refusal rechecked on 0.179.0): the Bubblewrap path needs a Netlink socket
        # that the guard denies, and the Landlock-only path refuses to run. Both
        # fail before the command; the guard is never weakened to admit them.
        script = """set +e
codex sandbox -- sh -c 'touch inner-default' >bwrap.out 2>&1; echo "bwrap=$?"
codex sandbox --enable use_legacy_landlock -- sh -c 'touch inner-landlock' >landlock.out 2>&1; echo "landlock=$?"
grep -q 'NETLINK_ROUTE socket: Operation not permitted' bwrap.out && echo bwrap-netlink-denied
grep -q 'requires bubblewrap' landlock.out && echo landlock-refused
test ! -e inner-default && test ! -e inner-landlock && echo no-command-ran
"""
        for state in ('', self.env['HULL_JADE_STATE_DIR']):
            with self.subTest(state=state):
                result = self.shell(script, HULL_JADE_STATE_DIR=state)
                self.assert_success(result)
                for marker in ('bwrap-netlink-denied', 'landlock-refused', 'no-command-ran'):
                    self.assertIn(marker, result.stdout)
                self.assertNotIn('bwrap=0', result.stdout)
                self.assertNotIn('landlock=0', result.stdout)
