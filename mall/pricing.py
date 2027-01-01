"""订单应付金额计算入口。"""

from mall.coupons import CouponCalculator
from mall.membership import member_discount


def calculate_payable(
    subtotal_cents: int,
    coupon_code: str | None = None,
    member_level: str = "NORMAL",
) -> int:
    """计算订单应付金额，金额单位为人民币分。

    subtotal_cents 必须是正整数。会员折扣与优惠券优惠可以叠加，
    两者都以订单原始商品小计为基数计算，最后从应付金额中扣除。
    """
    if (
        not isinstance(subtotal_cents, int)
        or isinstance(subtotal_cents, bool)
        or subtotal_cents <= 0
    ):
        raise ValueError("subtotal_cents must be a positive integer")
    coupon_discount = CouponCalculator().discount_for(subtotal_cents, coupon_code)
    member_discount_cents = member_discount(subtotal_cents, member_level)
    payable = max(0, subtotal_cents - coupon_discount - member_discount_cents)
    return payable
