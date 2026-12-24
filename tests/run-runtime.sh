#!/usr/bin/env bash
# Same-host service runner with disposable state on native Linux volume storage.
set -Eeuo pipefail
project_root=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
image=${HULL_JADE_IMAGE:-localhost/hull-jade:latest}
# Inside a session, CONTAINER_HOST names the session container engine over
# loopback TCP. The engine also serves its API on its user's Unix socket, which
# the test containers bind (launcher/engine/entrypoint.sh).
if [[ "${CONTAINER_HOST:-}" == tcp://127.0.0.1:2375 ]]; then
    host_socket=/run/user/1000/podman/podman.sock
    selinux=$(podman info --format '{{.Host.Security.SELinuxEnabled}}')
else
    # The launch service's socket: a Unix CONTAINER_HOST, else the runtime directory's.
    # Host Podman delegation was removed, so no delegation override applies.
    socket=''
    if [[ "${CONTAINER_HOST:-}" == unix:///?* ]]; then
        socket=${CONTAINER_HOST#unix://}
    fi
    socket=${socket:-${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/podman/podman.sock}
    host_socket=$(podman --remote --url "unix://$socket" info --format '{{.Host.RemoteSocket.Path}}')
    selinux=$(podman --remote --url "unix://$socket" info --format '{{.Host.Security.SELinuxEnabled}}')
    host_socket=${host_socket#unix://}
fi
[[ "$host_socket" == /* ]] || { printf 'Runtime tests require an absolute host socket path\n' >&2; exit 1; }
pattern=test_runtime.py
guard_environment=()
# The guarded Windows-workspace check writes below the checkout's .test-state.
project_mode=ro
case "${1:-}" in
    # Codex's own agent-part tests; the shared launcher tests run in the reference.
    --wrapper) pattern=test_wrapper.py ;;
    --setup) pattern=test_setup.py; project_mode=rw ;;
    --setup-runtime) pattern=test_setup_runtime.py; project_mode=rw ;;
    --qualification) pattern=test_qualification.py ;;
    --network-feasibility) pattern=test_network_feasibility.py ;;
    --network) pattern=test_network_runtime.py; project_mode=rw ;;
    --network-policy) pattern=test_network_policy.py ;;
    --mux) pattern=test_mux.py ;;
    --guard|--guard-idle)
        pattern=test_guard.py
        guard_toolchain=$(podman image inspect --format '{{.Id}}' \
            "${HULL_GUARD_TOOLCHAIN:-localhost/hull-jade-guard-toolchain:development}")
        guard_environment=(--env HULL_GUARD_TESTS=1 --env "HULL_GUARD_TOOLCHAIN=$guard_toolchain")
        if [[ "$1" == --guard-idle ]]; then
            guard_environment+=(--env HULL_IDLE_TESTS=1)
            set -- "$1" -k test_guarded_multiplex_idle_resume "${@:2}"
        fi
        ;;
    *) set -- '' "$@" ;;
esac
shift
# Wrapper fixtures need private, executable temporary storage: the image's
# /tmp is world-writable, and the toolchain library refuses such ancestors.
volume=$(podman volume create)
cleanup() { podman volume rm --force "$volume" >/dev/null; }
trap cleanup EXIT
native_root=$(podman volume inspect --format '{{.Mountpoint}}' "$volume")
selection=(discover -s tests -p "$pattern" -v)
runtime_environment=(--env HULL_RUNTIME_TESTS=1 --env HULL_RUNTIME_TESTS=1)
# Opt-in checks that contact a real external service (no credentials).
[[ "${HULL_EXTERNAL_TESTS:-}" != 1 ]] || runtime_environment+=(--env HULL_EXTERNAL_TESTS=1)
# The runner needs the engine socket. Containers it starts keep their labels.
runner_security=()
[[ "$selinux" != true ]] || runner_security+=(--security-opt label=disable)
sample_environment=()
for name in HULL_TEST_ENGINE_SAMPLE HULL_TEST_SYSTEMD_SAMPLE; do
    [[ -z "${!name:-}" ]] || sample_environment+=(--env "$name=${!name}")
done
podman run --rm --interactive --userns=keep-id --user "$(id -u):$(id -g)" \
    "${runner_security[@]}" \
    --volume "$project_root:$project_root:$project_mode" \
    --volume "$native_root:$native_root:rw" \
    --volume "$host_socket:/run/podman/podman.sock:rw" \
    --tmpfs /tmp:rw,exec,nosuid,nodev,mode=1777 \
    --mount type=tmpfs,destination=/hull-test-tmp,tmpfs-mode=0700,U=true,tmpfs-size=1g \
    --env HULL_TEST_TMPDIR=/hull-test-tmp \
    --workdir "$project_root" \
    --env CONTAINER_HOST=unix:///run/podman/podman.sock \
    "${runtime_environment[@]}" \
    --env "HULL_JADE_IMAGE=$image" \
    --env "CODEX_TEST_ROOT=$native_root" --env "HULL_TEST_STATE_ROOT=$native_root" \
    "${guard_environment[@]}" "${sample_environment[@]}" \
    --entrypoint python3 "$image" \
    -B -m unittest "${selection[@]}" "$@"
