"""The local and private HTTPS profiles use the same externally supplied keys."""

import base64
import binascii
import os
import re

from cryptography.fernet import Fernet


def load_keys():
    signing_key = os.environ.get("SECURENOTES_SESSION_KEY", "")
    data_key = os.environ.get("SECURENOTES_FERNET_KEY", "")
    if re.fullmatch(r"[0-9a-f]{64}", signing_key) is None:
        raise RuntimeError("Set SECURENOTES_SESSION_KEY to 32 random bytes in hex.")
    if re.fullmatch(r"[A-Za-z0-9_-]{43}=", data_key) is None:
        raise RuntimeError("Set SECURENOTES_FERNET_KEY to a generated Fernet key.")
    try:
        decoded = base64.b64decode(data_key, altchars=b"-_", validate=True)
        Fernet(data_key)
    except (ValueError, binascii.Error):
        raise RuntimeError("Set SECURENOTES_FERNET_KEY to a generated Fernet key.") from None
    if base64.urlsafe_b64encode(decoded).decode("ascii") != data_key:
        raise RuntimeError("Use the canonical generated Fernet key.")
    if decoded == bytes.fromhex(signing_key):
        raise RuntimeError("Generate independent session and data keys.")
    return signing_key, data_key


def runtime_config(default_database):
    signing_key, data_key = load_keys()
    origin = os.environ.get("SECURENOTES_ORIGIN", "")
    hosts = ["localhost", "127.0.0.1"]
    if origin:
        if not re.fullmatch(r"https://[a-z0-9][a-z0-9.-]*[a-z0-9]", origin):
            raise RuntimeError("Set SECURENOTES_ORIGIN to the exact HTTPS origin.")
        hosts.append(origin.removeprefix("https://"))
    return {
        "SECRET_KEY": signing_key,
        "FERNET_KEY": data_key,
        "DATABASE": os.environ.get("SECURENOTES_DB", str(default_database)),
        "PUBLIC_ORIGIN": origin,
        "TRUSTED_HOSTS": hosts,
    }
