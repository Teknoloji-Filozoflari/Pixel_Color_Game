"""Pinned Ed25519 verification keys for Pixel_Color_Game_Store.

Keep the signing seed only in the store's CATALOG_SIGNING_KEY secret.
Ship the next public key before rotating the signer. Never trust a key
provided by an unverified catalog.
"""

PUBLIC_KEYS: list[str] = [
    "48d0a303434888cbbef3fc2b88f3cba4dcb9884d8b90192f23f3c315d13450a9",
]
