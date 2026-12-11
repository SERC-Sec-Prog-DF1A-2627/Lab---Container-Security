#!/usr/bin/env bash
set -euo pipefail
name=securenotes-hardened
publication="$(docker port "$name")"
printf '%s\n' "$publication"
[[ "$publication" == "8000/tcp -> 127.0.0.1:8000" ]] || {
  echo 'Expected one app port on loopback.' >&2
  exit 1
}
bounds="$(docker inspect --format '{{.HostConfig.ReadonlyRootfs}} {{.HostConfig.Privileged}} {{.HostConfig.NanoCpus}} {{.HostConfig.Memory}} {{.HostConfig.PidsLimit}}' "$name")"
[[ "$bounds" == "true false 1000000000 402653184 64" ]] || {
  echo 'Configured root, privilege or resource setting differs from the lab.' >&2
  exit 1
}
docker inspect --format \
'readOnly={{.HostConfig.ReadonlyRootfs}} privileged={{.HostConfig.Privileged}} capDrop={{json .HostConfig.CapDrop}} security={{json .HostConfig.SecurityOpt}} CPUs(nano)={{.HostConfig.NanoCpus}} memory(bytes)={{.HostConfig.Memory}} pids={{.HostConfig.PidsLimit}}' "$name"
docker inspect --format '{{range .Mounts}}{{println .Type .Destination .RW}}{{end}}' "$name"
docker exec -i "$name" python - <<'PY'
import errno
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

assert (os.getuid(), os.getgid()) == (10001, 10001)
status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
assert int(status["CapEff"].strip(), 16) == 0
assert status["NoNewPrivs"].strip() == "1"
assert not Path("/var/run/docker.sock").exists()
check = Path("/app/.lab-write-check")
try:
    check.touch(exist_ok=False)
except OSError as error:
    assert error.errno in (errno.EROFS, errno.EACCES), error
else:
    check.unlink()
    raise AssertionError("The application directory was writable")
assert Path("/data/notes/.volume-ready").is_file()
assert Path("/data/notes/notes.sqlite3").is_file()
with TemporaryDirectory(dir="/data/notes") as directory:
    probe = Path(directory) / "probe.sqlite3"
    with sqlite3.connect(probe) as db:
        db.execute("CREATE TABLE checks (n INTEGER)")
        db.execute("INSERT INTO checks VALUES (1)")
        assert probe.with_name("probe.sqlite3-journal").is_file()
        db.commit()
        assert db.execute("SELECT n FROM checks").fetchone() == (1,)
    db.close()
with TemporaryDirectory(dir="/tmp"):
    pass
print("UID/GID 10001, zero effective capabilities, no-new-privileges, source write denied.")
print("SQLite wrote a probe and journal under /data/notes. /tmp is writable.")
PY
curl -fsS http://127.0.0.1:8000/healthz
