"""宁盾 crypto:2 动态口令：SM3(seed || counter8 || 0x00000000 || 0x00000000) 后 8×uint32 累加取模。

算法对齐「宁盾令牌」Chrome 扩展（popup.js generateTOTP）。
"""
from __future__ import annotations

import base64
import json
import struct
import time
from typing import Any

_IV = [
    0x7380166F,
    0x4914B2B9,
    0x172442D7,
    0xDA8A0600,
    0xA96F30BC,
    0x163138AA,
    0xE38DEE4D,
    0xB0FB0E4E,
]


def _rotl(x: int, n: int) -> int:
    n &= 31
    return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF


def sm3(data: bytes) -> bytes:
    def ff(j: int, x: int, y: int, z: int) -> int:
        return (x ^ y ^ z) if j < 16 else ((x & y) | (x & z) | (y & z))

    def gg(j: int, x: int, y: int, z: int) -> int:
        return (x ^ y ^ z) if j < 16 else ((x & y) | ((~x) & z))

    def p0(x: int) -> int:
        return x ^ _rotl(x, 9) ^ _rotl(x, 17)

    def p1(x: int) -> int:
        return x ^ _rotl(x, 15) ^ _rotl(x, 23)

    msg = bytearray(data)
    bitlen = len(msg) * 8
    msg.append(0x80)
    while (len(msg) * 8) % 512 != 448:
        msg.append(0)
    msg += struct.pack(">Q", bitlen)

    v = _IV[:]
    for i in range(0, len(msg), 64):
        w = list(struct.unpack(">16I", msg[i : i + 64])) + [0] * 52
        for j in range(16, 68):
            w[j] = (
                p1(w[j - 16] ^ w[j - 9] ^ _rotl(w[j - 3], 15))
                ^ _rotl(w[j - 13], 7)
                ^ w[j - 6]
            ) & 0xFFFFFFFF
        w1 = [(w[j] ^ w[j + 4]) & 0xFFFFFFFF for j in range(64)]
        a, b, c, d, e, f, g, h = v
        for j in range(64):
            tj = 0x79CC4519 if j < 16 else 0x7A879D8A
            ss1 = _rotl((_rotl(a, 12) + e + _rotl(tj, j % 32)) & 0xFFFFFFFF, 7)
            ss2 = ss1 ^ _rotl(a, 12)
            tt1 = (ff(j, a, b, c) + d + ss2 + w1[j]) & 0xFFFFFFFF
            tt2 = (gg(j, e, f, g) + h + ss1 + w[j]) & 0xFFFFFFFF
            d, c, b, a = c, _rotl(b, 9), a, tt1
            h, g, f, e = g, _rotl(f, 19), e, p0(tt2)
        v = [(v[k] ^ x) & 0xFFFFFFFF for k, x in enumerate([a, b, c, d, e, f, g, h])]
    return b"".join(struct.pack(">I", x) for x in v)


def parse_activation_code(activation_code: str) -> dict[str, Any]:
    raw = (activation_code or "").strip()
    if not raw:
        raise ValueError("激活码不能为空")
    pad = (-len(raw)) % 4
    try:
        text = base64.b64decode(raw + ("=" * pad)).decode("utf-8")
        data = json.loads(text)
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"激活码解析失败: {exc}") from exc

    token = data.get("token") or data
    seed_hex = token.get("seed")
    time_step = token.get("timeStep")
    password_length = token.get("passwordLength")
    if not seed_hex or not time_step or not password_length:
        raise ValueError("激活码缺少 seed / timeStep / passwordLength")

    try:
        seed = bytes.fromhex(str(seed_hex))
    except ValueError as exc:
        raise ValueError(f"seed 不是合法 hex: {exc}") from exc

    return {
        "company_name": data.get("companyName") or "令牌",
        "serial": token.get("serial"),
        "crypto": token.get("crypto"),
        "seed": seed,
        "seed_hex": str(seed_hex),
        "time_step": int(time_step),
        "password_length": int(password_length),
    }


def generate_code(
    seed: bytes,
    time_step: int,
    password_length: int,
    *,
    now: int | None = None,
) -> dict[str, Any]:
    now = int(time.time()) if now is None else int(now)
    counter = now // time_step
    payload = seed + struct.pack(">Q", counter) + struct.pack(">II", 0, 0)
    digest = sm3(payload)
    binary = 0
    for i in range(8):
        word = struct.unpack(">I", digest[i * 4 : (i + 1) * 4])[0]
        binary = (binary + word) & 0xFFFFFFFF
    code = str(binary % (10**password_length)).zfill(password_length)
    remaining = time_step - (now % time_step)
    return {
        "code": code,
        "remaining": remaining,
        "counter": counter,
        "now": now,
        "time_step": time_step,
    }


def generate_from_activation(
    activation_code: str,
    *,
    now: int | None = None,
) -> dict[str, Any]:
    meta = parse_activation_code(activation_code)
    current = generate_code(
        meta["seed"],
        meta["time_step"],
        meta["password_length"],
        now=now,
    )
    prev = generate_code(
        meta["seed"],
        meta["time_step"],
        meta["password_length"],
        now=(current["counter"] - 1) * meta["time_step"],
    )
    nxt = generate_code(
        meta["seed"],
        meta["time_step"],
        meta["password_length"],
        now=(current["counter"] + 1) * meta["time_step"],
    )
    return {
        "ok": True,
        "company_name": meta["company_name"],
        "serial": meta["serial"],
        "crypto": meta["crypto"],
        "time_step": meta["time_step"],
        "password_length": meta["password_length"],
        "code": current["code"],
        "remaining": current["remaining"],
        "counter": current["counter"],
        "now": current["now"],
        "prev_code": prev["code"],
        "next_code": nxt["code"],
    }
