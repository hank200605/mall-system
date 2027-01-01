"""订单应付金额计算入口。"""

from mall.membership import member_discount


def calculate_payable(
    subtotal_cents: int,
    coupon_code: str | None = None,
    member_level: str = "NORMAL",
) -> int:
    """计算订单应付金额，金额单位为人民币分。

    subtotal_cents 必须是正整数。优惠规则将在后续迭代中接入本函数。
    """
    if (
        not isinstance(subtotal_cents, int)
        or isinstance(subtotal_cents, bool)
        or subtotal_cents <= 0
    ):
        raise ValueError("subtotal_cents must be a positive integer")
    payable = subtotal_cents - member_discount(subtotal_cents, member_level)
    return payable
