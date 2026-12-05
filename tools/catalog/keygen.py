"""Create an Ed25519 key pair for signing catalog-index.json.

    python tools/catalog/keygen.py --out catalog-signing.key

Prints the public key (hex) for ``src/pixel_coloring/services/catalog_keys.py``.
The private key file must never be committed: store it as the ``CATALOG_SIGNING_KEY``
repository secret (its single hex line) and keep an offline backup.
"""

import argparse
import os
import secrets
from pathlib import Path

import _common  # noqa: F401  (adds src/ to sys.path)

from pixel_coloring.services import ed25519


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="private key file to create (hex)")
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} already exists; refusing to overwrite a signing key")
    secret = secrets.token_bytes(32)
    fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as handle:
        handle.write(secret.hex() + "\n")
    print("public key:", ed25519.public_key(secret).hex())


if __name__ == "__main__":
    main()
