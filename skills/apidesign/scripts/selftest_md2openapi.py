#!/usr/bin/env python3
"""selftest_md2openapi.py — md2openapi.py 的转换自检（纯标准库，无第三方依赖）。

用 fixtures/schemas-sample.md + fixtures/u1-u5-u7-sample.md（U1/U5/U7 三个 endpoint +
VenueItem/OrderListItem 两个复用 schema）跑一次真实转换，断言：

1. 输出是合法 JSON 且能被 json.load 解析
2. openapi 版本字段存在且为 3.0.x
3. 三个 operationId（listVenues / listMyOrders / applyOrderRefund）全部生成
4. 至少一处 nullable:true（U1 的 shortName / U5 的 paidDate 等）
5. 至少一处 x-dict 扩展字段（U5 的 status 引用 Dict_OrderStatus）
6. 至少一处 $ref 被成功解析到 components.schemas（U1 的 data.items → VenueItem）
7. 约束关键字抽样落位正确（minLength/maxLength/pattern/multipleOf/format 等按类型正确映射）

用法：
    python3 selftest_md2openapi.py
退出码 0 = 全部通过；非 0 = 失败（stderr 打印失败断言）。
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT = SKILL_DIR / "scripts" / "md2openapi.py"
FIXTURES = SKILL_DIR / "fixtures"

failures = []


def check(label: str, condition: bool, detail: str = ""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}" + (f" — {detail}" if detail and not condition else ""))
    if not condition:
        failures.append(label)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = Path(tmpdir) / "openapi.json"
        proc = subprocess.run(
            [
                sys.executable, str(SCRIPT),
                str(FIXTURES / "schemas-sample.md"),
                str(FIXTURES / "u1-u5-u7-sample.md"),
                "-o", str(out_path),
                "--title", "Fixture API",
                "--version", "0.1.0",
            ],
            capture_output=True, text=True,
        )
        print("--- md2openapi.py stdout ---")
        print(proc.stdout)
        print("--- md2openapi.py stderr ---")
        print(proc.stderr)

        check("md2openapi.py 退出码为 0", proc.returncode == 0, f"实得 {proc.returncode}")
        if proc.returncode != 0:
            print("转换失败，后续断言跳过", file=sys.stderr)
            return 1

        check("输出文件存在", out_path.exists())

        # 1. 合法 JSON
        try:
            doc = json.loads(out_path.read_text(encoding="utf-8"))
            check("输出是合法 JSON", True)
        except json.JSONDecodeError as e:
            check("输出是合法 JSON", False, str(e))
            return 1

        # 2. openapi 版本字段
        check("openapi 版本字段存在且为 3.0.x", doc.get("openapi", "").startswith("3.0"),
              f"实得 {doc.get('openapi')!r}")

        # 3. 三个 operationId 齐全
        op_ids = set()
        for path_item in doc.get("paths", {}).values():
            for op in path_item.values():
                op_ids.add(op.get("operationId"))
        expected_ops = {"listVenues", "listMyOrders", "applyOrderRefund"}
        check("三个 operationId（listVenues/listMyOrders/applyOrderRefund）全部生成",
              expected_ops.issubset(op_ids), f"实得 {op_ids}")

        # 4. 至少一处 nullable
        def walk_schemas(node):
            if isinstance(node, dict):
                yield node
                for v in node.values():
                    yield from walk_schemas(v)
            elif isinstance(node, list):
                for v in node:
                    yield from walk_schemas(v)

        all_nodes = list(walk_schemas(doc))
        nullable_nodes = [n for n in all_nodes if n.get("nullable") is True]
        check("至少一处 nullable:true", len(nullable_nodes) >= 1, f"实得 {len(nullable_nodes)} 处")

        # 5. 至少一处 x-dict
        xdict_nodes = [n for n in all_nodes if "x-dict" in n]
        check("至少一处 x-dict 扩展字段", len(xdict_nodes) >= 1,
              f"实得 {[n.get('x-dict') for n in xdict_nodes]}")

        # 6. 至少一处 $ref 解析成功（引用目标存在于 components.schemas）
        schemas = doc.get("components", {}).get("schemas", {})
        ref_nodes = [n for n in all_nodes if "$ref" in n]
        resolved = [n for n in ref_nodes
                    if n["$ref"].startswith("#/components/schemas/")
                    and n["$ref"].rsplit("/", 1)[-1] in schemas]
        check("至少一处 $ref 解析成功（目标 schema 存在）", len(resolved) >= 1,
              f"共 {len(ref_nodes)} 处 $ref，{len(resolved)} 处可解析")

        # 7. 约束关键字抽样落位
        venue_item = schemas.get("VenueItem", {}).get("properties", {})
        short_name = venue_item.get("venueCode", {})
        check("字符串约束 minLength/maxLength/pattern 落位（VenueItem.venueCode）",
              short_name.get("minLength") == 24 and short_name.get("maxLength") == 50
              and short_name.get("pattern") == "^VEN-",
              f"实得 {short_name}")

        order_item = schemas.get("OrderListItem", {}).get("properties", {})
        total_amount = order_item.get("totalAmount", {})
        check("数值约束 minimum/maximum/multipleOf 落位（OrderListItem.totalAmount）",
              total_amount.get("minimum") == 0 and total_amount.get("maximum") == 99999.99
              and total_amount.get("multipleOf") == 0.01,
              f"实得 {total_amount}")

        paid_date = order_item.get("paidDate", {})
        check("时间字段 format:date-time 落位（OrderListItem.paidDate）",
              paid_date.get("format") == "date-time", f"实得 {paid_date}")

        # 幂等三类错误码场景齐全（U7）
        refund_responses = None
        for path_item in doc.get("paths", {}).values():
            for op in path_item.values():
                if op.get("operationId") == "applyOrderRefund":
                    refund_responses = op.get("responses", {})
        check("applyOrderRefund 的幂等三类响应码齐全（400/409/200 补充描述）",
              refund_responses is not None
              and "400" in refund_responses and "409" in refund_responses
              and "idempotency-003" in refund_responses.get("200", {}).get("description", ""),
              f"实得 {list((refund_responses or {}).keys())}")

    print()
    if failures:
        print(f"自检失败：{len(failures)} 项未通过 -> {failures}", file=sys.stderr)
        return 1
    print("自检通过：全部断言通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
