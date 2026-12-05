"""Pure-Python Ed25519 (RFC 8032) — used only to verify the small signed catalog index.

Adapted from the reference implementation in RFC 8032 §6. Verification of a few
hundred kilobytes takes milliseconds; no extra dependency is needed in the
Windows/macOS/Flatpak bundles. Signing is provided for the release tooling and
tests; it is not constant-time and must not be used on a shared machine with an
untrusted process watching timings.
"""

from __future__ import annotations

import hashlib

P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
SQRT_M1 = pow(2, (P - 1) // 4, P)


class BadSignatureError(ValueError):
    """Signature does not verify."""


def _sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _sha512_mod_l(data: bytes) -> int:
    return int.from_bytes(_sha512(data), "little") % L


# Points are (X, Y, Z, T) in extended homogeneous coordinates.
def _add(p, q):
    a = (p[1] - p[0]) * (q[1] - q[0]) % P
    b = (p[1] + p[0]) * (q[1] + q[0]) % P
    c = 2 * p[3] * q[3] * D % P
    d = 2 * p[2] * q[2] % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _mul(s: int, p):
    q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            q = _add(q, p)
        p = _add(p, p)
        s >>= 1
    return q


def _equal(p, q) -> bool:
    if (p[0] * q[2] - q[0] * p[2]) % P != 0:
        return False
    return (p[1] * q[2] - q[1] * p[2]) % P == 0


def _recover_x(y: int, sign: int):
    if y >= P:
        return None
    x2 = (y * y - 1) * pow(D * y * y + 1, P - 2, P)
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (P + 3) // 8, P)
    if (x * x - x2) % P != 0:
        x = x * SQRT_M1 % P
    if (x * x - x2) % P != 0:
        return None
    if (x & 1) != sign:
        x = P - x
    return x


_GY = 4 * pow(5, P - 2, P) % P
_GX = _recover_x(_GY, 0)
G = (_GX, _GY, 1, _GX * _GY % P)


def _compress(p) -> bytes:
    zinv = pow(p[2], P - 2, P)
    x = p[0] * zinv % P
    y = p[1] * zinv % P
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _decompress(data: bytes):
    if len(data) != 32:
        return None
    y = int.from_bytes(data, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % P)


def _expand_secret(secret: bytes):
    if len(secret) != 32:
        raise ValueError("Ed25519 secret key must be 32 bytes")
    h = _sha512(secret)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def public_key(secret: bytes) -> bytes:
    a, _ = _expand_secret(secret)
    return _compress(_mul(a, G))


def sign(secret: bytes, message: bytes) -> bytes:
    a, prefix = _expand_secret(secret)
    pub = _compress(_mul(a, G))
    r = _sha512_mod_l(prefix + message)
    rs = _compress(_mul(r, G))
    h = _sha512_mod_l(rs + pub + message)
    s = (r + h * a) % L
    return rs + int.to_bytes(s, 32, "little")


def verify(public: bytes, message: bytes, signature: bytes) -> None:
    """Raise :class:`BadSignatureError` unless ``signature`` is valid for ``message``."""
    if len(public) != 32 or len(signature) != 64:
        raise BadSignatureError("Bad key or signature length")
    a = _decompress(public)
    if a is None:
        raise BadSignatureError("Invalid public key")
    rs = signature[:32]
    r = _decompress(rs)
    if r is None:
        raise BadSignatureError("Invalid signature point")
    s = int.from_bytes(signature[32:], "little")
    if s >= L:
        raise BadSignatureError("Signature scalar out of range")
    h = _sha512_mod_l(rs + public + message)
    if not _equal(_mul(s, G), _add(r, _mul(h, a))):
        raise BadSignatureError("Signature does not match")
