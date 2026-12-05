"""Ed25519 public keys (hex) trusted for the signed remote catalog index.

Empty means the remote catalog is switched off and the shipped manifest is used.
Generate a key pair with ``python tools/catalog/keygen.py``; put the public key here and the
private key only in the ``CATALOG_SIGNING_KEY`` repository secret. To rotate, add the new key,
release, then sign with it and later drop the old one.
"""

PUBLIC_KEYS: list[str] = []
