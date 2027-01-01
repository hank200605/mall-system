"""订单应付金额及会员折扣叠加的单元测试。"""

import unittest

from mall.coupons import CouponNotApplicableError
from mall.pricing import calculate_payable


class PricingTests(unittest.TestCase):
    def test_no_promotion_returns_original_subtotal(self) -> None:
        self.assertEqual(calculate_payable(12_345), 12_345)

    def test_coupon_only_full_reduction(self) -> None:
        self.assertEqual(calculate_payable(10_000, coupon_code="WELCOME10"), 9_000)

    def test_coupon_only_percentage_cap(self) -> None:
        self.assertEqual(calculate_payable(30_000, coupon_code="SUMMER20"), 25_000)

    def test_member_levels_are_case_insensitive(self) -> None:
        self.assertEqual(calculate_payable(10_000, member_level="normal"), 10_000)
        self.assertEqual(calculate_payable(10_000, member_level=" silver "), 9_800)
        self.assertEqual(calculate_payable(10_000, member_level="GOLD"), 9_500)

    def test_member_discount_rounds_half_up_to_cents(self) -> None:
        # 12345 × 2% = 246.9 分 → 247 分；12345 × 5% = 617.25 分 → 617 分。
        self.assertEqual(calculate_payable(12_345, member_level="SILVER"), 12_098)
        self.assertEqual(calculate_payable(12_345, member_level="GOLD"), 11_728)

    def test_gold_member_stacks_with_capped_percentage_coupon(self) -> None:
        # 30000 - 5000（券封顶） - 1500（金卡 5%） = 23500。
        self.assertEqual(
            calculate_payable(30_000, coupon_code="SUMMER20", member_level="GOLD"),
            23_500,
        )

    def test_silver_member_stacks_with_full_reduction_at_threshold(self) -> None:
        self.assertEqual(
            calculate_payable(30_000, coupon_code="FULL30", member_level="SILVER"),
            26_400,
        )

    def test_percentage_coupon_stacks_with_member_discount(self) -> None:
        self.assertEqual(
            calculate_payable(20_000, coupon_code="SUMMER20", member_level="SILVER"),
            15_600,
        )

    def test_ineligible_coupon_propagates_business_error(self) -> None:
        with self.assertRaises(CouponNotApplicableError):
            calculate_payable(19_999, coupon_code="SUMMER20", member_level="GOLD")

    def test_unknown_member_level_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported member level"):
            calculate_payable(10_000, member_level="DIAMOND")

    def test_empty_member_level_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported member level"):
            calculate_payable(10_000, member_level="  ")

    def test_invalid_subtotal_is_rejected_before_discounts(self) -> None:
        with self.assertRaises(ValueError):
            calculate_payable(0, coupon_code="WELCOME10", member_level="GOLD")


if __name__ == "__main__":
    unittest.main()

