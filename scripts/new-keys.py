"""Generate independent disposable keys, once, without displaying either key."""

import os
from pathlib import Path
import secrets

from cryptography.fernet import Fernet


def main():
    directory = Path(".lab")
    directory.mkdir(mode=0o700, exist_ok=True)
    path = directory / "keys.env"
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print("Reusing .lab/keys.env. Preserve it to reopen existing lab data.")
        return
    with os.fdopen(descriptor, "w", encoding="ascii") as output:
        output.write(f"SECURENOTES_SESSION_KEY={secrets.token_hex(32)}\n")
        output.write(f"SECURENOTES_FERNET_KEY={Fernet.generate_key().decode('ascii')}\n")
    print("Created private .lab/keys.env.")


if __name__ == "__main__":
    main()
