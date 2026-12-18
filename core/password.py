"""密码生成与强度评估，使用 secrets 产生密码学安全随机数。"""

from __future__ import annotations

import math
import secrets
import string

LOWER = string.ascii_lowercase
UPPER = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{}:,.?/;"
AMBIGUOUS = set("0Oo1lI|`'\"")


def build_pools(
    use_lower: bool = True,
    use_upper: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> list[str]:
    """按选项返回需要使用的字符池列表。"""
    pools: list[str] = []
    for enabled, chars in (
        (use_lower, LOWER),
        (use_upper, UPPER),
        (use_digits, DIGITS),
        (use_symbols, SYMBOLS),
    ):
        if not enabled:
            continue
        if exclude_ambiguous:
            chars = "".join(c for c in chars if c not in AMBIGUOUS)
        pools.append(chars)
    return pools


def generate_password(
    length: int = 16,
    use_lower: bool = True,
    use_upper: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> str:
    """生成包含每种已选字符的随机密码。"""
    pools = build_pools(use_lower, use_upper, use_digits, use_symbols, exclude_ambiguous)
    if not pools:
        raise ValueError("至少需要选择一种字符类型")
    if length < len(pools):
        raise ValueError(f"密码长度至少为 {len(pools)}，才能包含所有已选字符类型")

    # 先从每个字符池各选一个，保证每种类型至少出现一次。
    password = [secrets.choice(pool) for pool in pools]
    all_chars = "".join(pools)
    password.extend(secrets.choice(all_chars) for _ in range(length - len(password)))

    # 用系统随机源打乱，避免“每种类型各一个”固定排在最前面。
    secrets.SystemRandom().shuffle(password)
    return "".join(password)


def password_entropy(password: str, pool_size: int) -> float:
    """信息熵：长度 × log2(字符集大小)。"""
    if pool_size <= 1:
        return 0.0
    return len(password) * math.log2(pool_size)


def entropy_label(bits: float) -> tuple[str, str, int]:
    """返回强度文字、颜色和进度百分比。"""
    percent = max(4, min(100, round(bits / 128 * 100)))
    if bits < 45:
        return "较弱", "#DC2626", percent
    if bits < 64:
        return "一般", "#F59E0B", percent
    if bits < 90:
        return "强", "#0F766E", percent
    return "极强", "#047857", percent
