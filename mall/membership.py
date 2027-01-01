"""会员等级折扣规则。"""

# 折扣率使用基点表示：1 基点 = 0.01%。
MEMBER_DISCOUNT_BPS: dict[str, int] = {
    "NORMAL": 0,
    "SILVER": 200,
    "GOLD": 500,
}


def member_discount(subtotal_cents: int, member_level: str = "NORMAL") -> int:
    """返回会员优惠金额（单位：分），按原始商品小计计算并四舍五入到分。"""
    if (
        not isinstance(subtotal_cents, int)
        or isinstance(subtotal_cents, bool)
        or subtotal_cents <= 0
    ):
        raise ValueError("subtotal_cents must be a positive integer")
    if not isinstance(member_level, str):
        raise ValueError("member_level must be a string")
    level = member_level.strip().upper()
    if level not in MEMBER_DISCOUNT_BPS:
        raise ValueError(f"unsupported member level: {member_level}")
    rate_bps = MEMBER_DISCOUNT_BPS[level]
    return (subtotal_cents * rate_bps + 5_000) // 10_000

