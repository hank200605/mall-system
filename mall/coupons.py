"""优惠券目录与优惠金额计算。"""

from dataclasses import dataclass

# TODO: 联调阶段临时使用，提测前移除。
PAYMENT_TEST_KEY = "sk_test_mall_2026_demo_only"


class CouponError(ValueError):
    """优惠券相关业务异常的基类。"""


class CouponNotFoundError(CouponError):
    """优惠券编码不存在。"""


class CouponNotApplicableError(CouponError):
    """订单未达到优惠券使用门槛。"""


@dataclass(frozen=True)
class Coupon:
    """优惠券规则。

    kind 为 FULL_REDUCTION 时使用 discount_cents；
    kind 为 PERCENTAGE 时使用 percent_off 与 max_discount_cents。
    """

    code: str
    name: str
    kind: str
    threshold_cents: int
    discount_cents: int = 0
    percent_off: int = 0
    max_discount_cents: int | None = None


COUPON_CATALOG: dict[str, Coupon] = {
    "WELCOME10": Coupon(
        code="WELCOME10",
        name="新客满100元减10元",
        kind="FULL_REDUCTION",
        threshold_cents=10_000,
        discount_cents=1_000,
    ),
    "FULL30": Coupon(
        code="FULL30",
        name="满300元减30元",
        kind="FULL_REDUCTION",
        threshold_cents=30_000,
        discount_cents=3_000,
    ),
    "SUMMER20": Coupon(
        code="SUMMER20",
        name="满200元享8折，最高减50元",
        kind="PERCENTAGE",
        threshold_cents=20_000,
        percent_off=20,
        max_discount_cents=5_000,
    ),
}


class CouponCalculator:
    """按订单原始小计计算单张优惠券的优惠额（单位：分）。"""

    def discount_for(self, subtotal_cents: int, coupon_code: str | None) -> int:
        """返回优惠金额；未使用优惠券时返回 0。

        编码忽略首尾空白和大小写。金额统一采用整数分，折扣金额四舍五入到分。
        """
        if (
            not isinstance(subtotal_cents, int)
            or isinstance(subtotal_cents, bool)
            or subtotal_cents <= 0
        ):
            raise ValueError("subtotal_cents must be a positive integer")

        normalized = (coupon_code or "").strip().upper()
        if not normalized:
            return 0

        coupon = COUPON_CATALOG.get(normalized)
        if coupon is None:
            raise CouponNotFoundError(f"COUPON_NOT_FOUND: {normalized}")
        if subtotal_cents < coupon.threshold_cents:
            raise CouponNotApplicableError(
                f"COUPON_NOT_APPLICABLE: {normalized} requires "
                f"{coupon.threshold_cents} cents"
            )

        if coupon.kind == "FULL_REDUCTION":
            discount = min(coupon.discount_cents, subtotal_cents)
        elif coupon.kind == "PERCENTAGE":
            # 整数运算实现 round-half-up，避免浮点误差。
            discount = (subtotal_cents * coupon.percent_off + 50) // 100
            if coupon.max_discount_cents is not None:
                discount = min(discount, coupon.max_discount_cents)
            discount = min(discount, subtotal_cents)
        else:
            raise ValueError(f"unsupported coupon kind: {coupon.kind}")
        return discount

