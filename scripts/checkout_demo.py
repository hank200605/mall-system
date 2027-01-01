#!/usr/bin/env python3
"""mall-system v1.0.0 结算命令行演示。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 允许直接执行 scripts/checkout_demo.py，无需先安装项目包。
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from mall.coupons import (  # noqa: E402
    COUPON_CATALOG,
    CouponCalculator,
    CouponError,
)
from mall.membership import member_discount  # noqa: E402
from mall.pricing import calculate_payable  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="mall-system 优惠券结算演示（金额单位为分）"
    )
    parser.add_argument("--subtotal", required=True, type=int, help="订单商品小计（分）")
    parser.add_argument("--coupon", default=None, help="优惠券编码，可不填")
    parser.add_argument(
        "--member",
        default="NORMAL",
        help="会员等级：NORMAL / SILVER / GOLD（默认 NORMAL）",
    )
    return parser


def yuan(cents: int) -> str:
    """把整数分格式化为两位小数的元。"""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}¥{cents // 100}.{cents % 100:02d}"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        payable = calculate_payable(args.subtotal, args.coupon, args.member)
        coupon_code = (args.coupon or "").strip().upper()
        coupon_discount = (
            CouponCalculator().discount_for(args.subtotal, coupon_code)
            if coupon_code
            else 0
        )
        member_level = args.member.strip().upper()
        member_off = member_discount(args.subtotal, member_level)
    except CouponError as exc:
        print(f"结算失败：{exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"输入错误：{exc}", file=sys.stderr)
        return 3

    coupon_text = coupon_code or "未使用"
    if coupon_code:
        coupon_text = f"{coupon_code}（{COUPON_CATALOG[coupon_code].name}）"
    print("========== mall-system 结算单 ==========")
    print(f"商品小计：{yuan(args.subtotal)}")
    print(f"会员等级：{member_level}")
    print(f"使用优惠券：{coupon_text}")
    print(f"优惠券优惠：-{yuan(coupon_discount)}")
    print(f"会员优惠：-{yuan(member_off)}")
    print(f"应付金额：{yuan(payable)}")
    print("========================================")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

