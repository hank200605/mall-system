"""优惠券计算的单元测试。"""

import unittest

from mall.coupons import (
    CouponCalculator,
    CouponNotApplicableError,
    CouponNotFoundError,
)


class CouponCalculatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.calculator = CouponCalculator()

    def test_none_code_means_no_coupon(self) -> None:
        self.assertEqual(self.calculator.discount_for(12_345, None), 0)

    def test_empty_and_whitespace_codes_mean_no_coupon(self) -> None:
        for code in ("", "   ", "\t"):
            with self.subTest(code=code):
                self.assertEqual(self.calculator.discount_for(12_345, code), 0)

    def test_code_is_normalized_to_upper_case_and_trimmed(self) -> None:
        self.assertEqual(self.calculator.discount_for(10_000, "  welcome10 "), 1_000)

    def test_unknown_code_is_rejected(self) -> None:
        with self.assertRaisesRegex(CouponNotFoundError, "COUPON_NOT_FOUND: NO_SUCH"):
            self.calculator.discount_for(10_000, "no_such")

    def test_full_reduction_below_threshold_is_rejected(self) -> None:
        with self.assertRaises(CouponNotApplicableError):
            self.calculator.discount_for(9_999, "WELCOME10")

    def test_full_reduction_at_threshold(self) -> None:
        self.assertEqual(self.calculator.discount_for(10_000, "WELCOME10"), 1_000)

    def test_full_reduction_above_threshold_stays_fixed(self) -> None:
        self.assertEqual(self.calculator.discount_for(99_999, "WELCOME10"), 1_000)

    def test_larger_full_reduction_at_exact_threshold(self) -> None:
        self.assertEqual(self.calculator.discount_for(30_000, "FULL30"), 3_000)

    def test_larger_full_reduction_below_threshold(self) -> None:
        with self.assertRaises(CouponNotApplicableError):
            self.calculator.discount_for(29_999, "FULL30")

    def test_percentage_coupon_below_threshold_is_rejected(self) -> None:
        with self.assertRaises(CouponNotApplicableError):
            self.calculator.discount_for(19_999, "SUMMER20")

    def test_percentage_coupon_at_threshold(self) -> None:
        self.assertEqual(self.calculator.discount_for(20_000, "SUMMER20"), 4_000)

    def test_percentage_coupon_rounds_half_up_to_cents(self) -> None:
        # 20003 × 20% = 4000.6 分，四舍五入为 4001 分。
        self.assertEqual(self.calculator.discount_for(20_003, "SUMMER20"), 4_001)

    def test_percentage_coupon_rounds_down_below_half_cent(self) -> None:
        # 20002 × 20% = 4000.4 分，四舍五入为 4000 分。
        self.assertEqual(self.calculator.discount_for(20_002, "SUMMER20"), 4_000)

    def test_percentage_coupon_just_below_cap(self) -> None:
        # 24999 × 20% = 4999.8 分，四舍五入后为 5000 分。
        self.assertEqual(self.calculator.discount_for(24_999, "SUMMER20"), 5_000)

    def test_percentage_coupon_is_capped(self) -> None:
        # 30000 × 20% = 6000 分，但券面规定最高减 5000 分。
        self.assertEqual(self.calculator.discount_for(30_000, "SUMMER20"), 5_000)

    def test_subtotal_must_be_positive_integer(self) -> None:
        for subtotal in (0, -1, 12.5, "100", True, None):
            with self.subTest(subtotal=subtotal):
                with self.assertRaises(ValueError):
                    self.calculator.discount_for(subtotal, "WELCOME10")


if __name__ == "__main__":
    unittest.main()

