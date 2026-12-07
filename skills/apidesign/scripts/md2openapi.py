#!/usr/bin/env python3
"""md2openapi.py — apidesign skill 的 endpoint md → OpenAPI 3.0 JSON 转换脚本。

纯标准库实现（无第三方依赖），输出 JSON 格式的 OpenAPI 3.0 文档，供 Apifox 直接导入
（Apifox 支持 JSON 导入，避免引入 pyyaml）。

文法假设（严格对齐 ~/.claude/skills/apidesign/SKILL.md §4 / §5，任何偏离即报错并给出
"文件:行号" 定位，不静默跳过、不猜测容错）：

1. endpoint 文件：每个 endpoint 以一段 3~4 行 blockquote 开头：
     > **{METHOD}** `{PATH}` | **operationId**: `{opId}` | **Tags**: {tags} | **Auth**: {auth}
       [| **Content-Type**: {ct}]
     > **Resource**: `{Name}`（{中文名}）| **Operation**: {op} | **Idempotent**: {idem} | **Cacheable**: {cache}
     > **Summary**: {summary}
     [> **Deprecated**: {...}]
   紧随其后按固定顺序出现 11 个小节标题行（每行独占一行，形如 `**Path Params**`）：
   Path Params / Query Params / Headers / Body / Response 200 / Response 4xx/5xx /
   处理流程 / 关联 DB 表 / 字段来源 / 测试要点，外加可选的 `**复杂校验**`。
   Path/Query/Headers/Body/Response 200 五节内容 = 7 列字段表，或字面 "（无）"。
   Response 4xx/5xx 节内容 = 4 列错误码表（HTTP / 业务码 / 描述 / 触发场景）。
   处理流程/关联 DB 表/字段来源/测试要点/复杂校验节的原始 markdown 原样拼入
   operation.description，不做结构化解析。

2. schemas 文件（文件名含 "schemas"，或整份文件内一个 endpoint blockquote 都没有）：
   每个 `###` 标题对应一个可复用 schema，标题中第一个 PascalCase 词作为 schema 名，
   紧随其后的 7 列字段表（字段路径相对于该 schema 自身，不带 `data.` 前缀）定义其字段。

3. 字段表 7 列固定：字段路径 / 类型 / 必填 / 描述 / 枚举字典 / 约束 / 示例值。
   - 字段路径用 jsonpath 风格：`.` 分隔嵌套，`[]` 后缀表示该层是数组。
   - 类型：`string` / `number` / `boolean` / `unknown` / `T|null` / `array<T>` / `'literal'`；
     `T` 为大写开头的自定义 schema 名且描述列未标注 `$ref:` 时视为解析失败（报错，不臆造结构）。
   - 必填：`是` / `否`（允许 `**是**` / `**否**` 加粗写法）。
   - 枚举/字典：`$dict: Dict_X (N 态)` → 写入 description 尾注 + `x-dict` 扩展字段；
     `enum: [a, b, c]` → `enum`；`-` → 无。
   - 约束：逗号分隔的 `min/max/pattern/format/multipleOf/minItems/maxItems/uniqueItems/
     readOnly/writeOnly/default/additionalProperties` 任意组合，按字段实际类型映射到
     OpenAPI 关键字（string 用 minLength/maxLength，number 用 minimum/maximum）。
   - `` `$ref: XxxItem` `` 文字引用 → `$ref: #/components/schemas/XxxItem`；引用目标未在任意
     schemas 文件定义时报错（唯一例外：`ErrorBody` 未定义时自动生成占位 schema 并告警，
     因为 Response 4xx/5xx 节按规范总是引用它，而它不一定总有专门的 schemas.md 定义）。

已知不支持项（明确报错，不静默兼容）：
   - extended-endpoint-templates.md 的 webhook / multipart / binary / SSE / batch /
     async-job / long-poll 扩展模板（Content-Type 非 application/json 时，requestBody /
     responses 的 content-type 会按 blockquote 标注切换，但 multipart 的文件字段、SSE 的
     事件流结构不做专门结构化，落入字段表按普通 7 列解析，复杂之处需在"复杂校验"节人工描述）。
   - 一个 md 文件内 schemas 小节与 endpoint 小节混排（本脚本按“文件内是否存在 endpoint
     blockquote”整份文件二选一分类，不支持同文件混排）。
   - `T|U` 形式的通用联合类型（U 非 null）落地为 `oneOf`，但不做跨分支约束列拆分——
     约束列此时仅应用于外层（如需分支各自独立约束，请改用 `#### 复杂校验` 节人工描述）。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}

SECTION_ORDER = [
    "Path Params",
    "Query Params",
    "Headers",
    "Body",
    "Response 200",
    "Response 4xx/5xx",
    "处理流程",
    "关联 DB 表",
    "字段来源",
    "测试要点",
    "复杂校验",
]

FIELD_TABLE_SECTIONS = {"Path Params", "Query Params", "Headers", "Body", "Response 200"}
ERROR_TABLE_SECTIONS = {"Response 4xx/5xx"}
NARRATIVE_SECTIONS = {"处理流程", "关联 DB 表", "字段来源", "测试要点", "复杂校验"}

BASE_TYPES = {"string", "number", "boolean", "unknown", "null"}


class ParseError(Exception):
    def __init__(self, file: Path, line: int, msg: str):
        super().__init__(f"{file}:{line}: {msg}")
        self.file = file
        self.line = line
        self.msg = msg


# ---------------------------------------------------------------------------
# 通用小工具
# ---------------------------------------------------------------------------


def clean_cell(s: str) -> str:
    s = s.strip()
    if s.startswith("**") and s.endswith("**") and len(s) >= 4:
        s = s[2:-2].strip()
    return s


def split_table_row(line: str) -> List[str]:
    """按未转义的 `|` 切分表格行；`\\|` 视为字面量竖线，不切分。"""
    parts = re.split(r"(?<!\\)\|", line)
    cells = [p.replace("\\|", "|").strip() for p in parts]
    # 表格行形如 "| a | b |"，首尾会各多出一个空字符串
    if cells and cells[0] == "":
        cells = cells[1:]
    if cells and cells[-1] == "":
        cells = cells[:-1]
    return cells


def is_table_separator(cells: List[str]) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c.strip()) is not None for c in cells) if cells else False


def parse_example(raw: str) -> Tuple[bool, Any]:
    """解析示例值列。返回 (是否有值, 值)。"""
    raw = raw.strip()
    if raw in ("", "-"):
        return False, None
    if raw.startswith("`") and raw.endswith("`") and len(raw) >= 2:
        raw = raw[1:-1]
    try:
        return True, json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return True, raw


def parse_dict_enum(cell: str, file: Path, line: int) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """解析"枚举/字典"列。返回 (description 尾注 或 None, 追加到 schema 的额外字段 dict 或 None)。"""
    cell = cell.strip()
    if cell in ("", "-"):
        return None, None
    m = re.fullmatch(r"\$dict:\s*(\w+)\s*\((\d+)\s*态\)", cell)
    if m:
        dict_name, n = m.group(1), m.group(2)
        note = f"[$dict: {dict_name} ({n} 态)]"
        return note, {"x-dict": dict_name}
    m = re.fullmatch(r"enum:\s*\[(.*)\]", cell)
    if m:
        raw_items = m.group(1)
        items = [it.strip() for it in raw_items.split(",")] if raw_items.strip() else []
        return None, {"enum": items}
    raise ParseError(
        file, line,
        f"无法识别的枚举/字典列写法：{cell!r}（应为 `$dict: Dict_X (N 态)` / `enum: [a, b, c]` / `-`）",
    )


CONSTRAINT_TOKEN_RE = re.compile(r"^(\w+)(?::(.*))?$")


def parse_constraints(cell: str, file: Path, line: int) -> List[Tuple[str, Optional[str]]]:
    cell = cell.strip()
    if cell in ("", "-"):
        return []
    tokens = [t.strip() for t in cell.split(",") if t.strip()]
    out = []
    for tok in tokens:
        m = CONSTRAINT_TOKEN_RE.match(tok)
        if not m:
            raise ParseError(file, line, f"无法识别的约束写法：{tok!r}")
        out.append((m.group(1), m.group(2)))
    return out


def coerce_default(raw: str) -> Any:
    raw = raw.strip()
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        return raw[1:-1]
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return raw


def apply_constraints(schema: Dict[str, Any], base_type: str, tokens: List[Tuple[str, Optional[str]]],
                       file: Path, line: int) -> None:
    for key, val in tokens:
        if key == "min":
            if base_type == "string":
                schema["minLength"] = int(val)
            elif base_type in ("number", "integer"):
                schema["minimum"] = float(val) if "." in (val or "") else int(val)
            else:
                raise ParseError(file, line, f"约束 `min` 不适用于类型 {base_type}")
        elif key == "max":
            if base_type == "string":
                schema["maxLength"] = int(val)
            elif base_type in ("number", "integer"):
                schema["maximum"] = float(val) if "." in (val or "") else int(val)
            else:
                raise ParseError(file, line, f"约束 `max` 不适用于类型 {base_type}")
        elif key == "pattern":
            schema["pattern"] = val
        elif key == "format":
            schema["format"] = val
        elif key == "multipleOf":
            schema["multipleOf"] = float(val) if "." in (val or "") else int(val)
        elif key == "minItems":
            schema["minItems"] = int(val)
        elif key == "maxItems":
            schema["maxItems"] = int(val)
        elif key == "uniqueItems":
            schema["uniqueItems"] = True
        elif key == "readOnly":
            schema["readOnly"] = True
        elif key == "writeOnly":
            schema["writeOnly"] = True
        elif key == "default":
            schema["default"] = coerce_default(val) if val is not None else None
        elif key == "additionalProperties":
            schema["additionalProperties"] = (val == "true")
        else:
            raise ParseError(file, line, f"未知约束关键字：{key!r}")


REF_IN_DESC_RE = re.compile(r"\$ref:\s*([A-Za-z_][A-Za-z0-9_]*)")


def find_ref(description: str) -> Optional[str]:
    stripped = description.replace("`", "")
    m = REF_IN_DESC_RE.search(stripped)
    return m.group(1) if m else None


def parse_type_string(type_str: str, file: Path, line: int) -> Dict[str, Any]:
    """将类型列解析为 (未套用约束/示例的) 基础 schema，同时返回其"标量基础类型名"
    （string/number/boolean/array/unknown/oneOf）供约束列换算 min/max 语义使用。
    自定义 PascalCase 类型名（既不是 base type 也不是 array<...>）无法在此独立解析——
    调用方需先经由描述列的 $ref 分支处理，走到这里说明缺少 $ref 标注，直接报错。
    """
    t = type_str.strip()

    if t.startswith("array<") and t.endswith(">"):
        inner = t[len("array<"):-1].strip()
        inner_schema, _ = parse_type_string(inner, file, line), None
        return {"type": "array", "items": inner_schema}

    if t.startswith("'") and t.endswith("'") and len(t) >= 2:
        literal = t[1:-1]
        return {"type": "string", "enum": [literal]}

    if "|" in t:
        parts = [p.strip() for p in t.split("|")]
        non_null = [p for p in parts if p != "null"]
        has_null = len(non_null) != len(parts)
        if len(non_null) == 1:
            schema = parse_type_string(non_null[0], file, line)
            if has_null:
                schema["nullable"] = True
            return schema
        schema = {"oneOf": [parse_type_string(p, file, line) for p in non_null]}
        if has_null:
            schema["nullable"] = True
        return schema

    if t == "string":
        return {"type": "string"}
    if t == "number":
        return {"type": "number"}
    if t == "boolean":
        return {"type": "boolean"}
    if t == "unknown":
        return {}
    if t == "null":
        return {"nullable": True}

    raise ParseError(
        file, line,
        f"未知类型引用 {t!r}：既不是基础类型（string/number/boolean/unknown）也不是 "
        f"`array<T>`/`T|null` 形式，且描述列未标注 `$ref: {t}` —— 若这是复用 schema 名，"
        f"请在描述列补充 `` `$ref: {t}` ``",
    )


def base_type_name(schema: Dict[str, Any]) -> str:
    if "type" in schema:
        return schema["type"]
    if "oneOf" in schema:
        return "oneOf"
    return "unknown"


# ---------------------------------------------------------------------------
# 字段表 → schema 树
# ---------------------------------------------------------------------------


class FieldRow:
    __slots__ = ("path", "type_str", "required", "desc", "dictenum", "constraint", "example_raw", "line")

    def __init__(self, path, type_str, required, desc, dictenum, constraint, example_raw, line):
        self.path = path
        self.type_str = type_str
        self.required = required
        self.desc = desc
        self.dictenum = dictenum
        self.constraint = constraint
        self.example_raw = example_raw
        self.line = line


def parse_field_table(lines: List[Tuple[int, str]], file: Path) -> List[FieldRow]:
    """lines: [(行号, 原始行文本), ...]，已定位到表格区域（含表头 + 分隔行 + 数据行）。"""
    rows: List[FieldRow] = []
    if not lines:
        return rows
    header_cells = [clean_cell(c) for c in split_table_row(lines[0][1])]
    expected = ["字段路径", "类型", "必填", "描述", "枚举/字典", "约束", "示例值"]
    if header_cells != expected:
        raise ParseError(file, lines[0][0], f"字段表表头不符合 7 列规范，实得：{header_cells}")
    body = lines[2:]  # 跳过表头 + 分隔行
    for lineno, raw in body:
        if not raw.strip().startswith("|"):
            break
        cells = [clean_cell(c) for c in split_table_row(raw)]
        if len(cells) != 7:
            raise ParseError(file, lineno, f"字段表行应为 7 列，实得 {len(cells)} 列：{raw!r}")
        path, type_str, required, desc, dictenum, constraint, example = cells
        req = required.strip()
        if req == "是":
            required_bool = True
        elif req == "否":
            required_bool = False
        else:
            raise ParseError(file, lineno, f"必填列只能是 `是`/`否`（含加粗），实得 {required!r}")
        rows.append(FieldRow(path, type_str, required_bool, desc, dictenum, constraint, example, lineno))
    return rows


def build_schema_tree(rows: List[FieldRow], file: Path, schema_registry: Dict[str, Any],
                       ref_usages: List[Tuple[str, Path, int]]) -> Dict[str, Any]:
    """把一组 FieldRow（同一个 schema / 同一个 Response 200 / Body 的字段表）组装成
    一棵 OpenAPI schema 树。ref_usages 收集所有 $ref 用法，供最终统一校验解析结果。
    """
    root: Dict[str, Any] = {"type": "object", "properties": {}, "_required": []}

    # 第一遍：找出带 $ref 标注的行，记录其"路径前缀"，其子孙行（描述性重复）跳过。
    ref_rows: Dict[str, Tuple[str, bool]] = {}  # path -> (schema_name, is_array)
    for row in rows:
        ref_name = find_ref(row.desc)
        if ref_name:
            is_array = row.type_str.strip().startswith("array<")
            ref_rows[row.path] = (ref_name, is_array)

    def is_descendant_of_ref(path: str) -> bool:
        for ref_path in ref_rows:
            if path.startswith(ref_path + "[].") or path.startswith(ref_path + "."):
                return True
        return False

    for row in rows:
        if row.path not in ref_rows and is_descendant_of_ref(row.path):
            continue  # 有 $ref 时，子字段仅作人工阅读用的重复说明，不参与结构化 schema

        segments = row.path.split(".")
        node = root
        for i, seg in enumerate(segments):
            is_array_seg = seg.endswith("[]")
            name = seg[:-2] if is_array_seg else seg
            is_last = i == len(segments) - 1

            if name not in node["properties"]:
                node["properties"][name] = {}
            target = node["properties"][name]

            if is_last:
                if row.path in ref_rows:
                    ref_name, is_array = ref_rows[row.path]
                    ref_usages.append((ref_name, file, row.line))
                    ref_obj = {"$ref": f"#/components/schemas/{ref_name}"}
                    if is_array:
                        target["type"] = "array"
                        target["items"] = ref_obj
                        cons = parse_constraints(row.constraint, file, row.line)
                        apply_constraints(target, "array", cons, file, row.line)
                    else:
                        target.clear()
                        target.update(ref_obj)
                else:
                    if is_array_seg:
                        target["type"] = "array"
                        inner = parse_type_string(row.type_str, file, row.line)
                        target["items"] = inner
                    else:
                        leaf = parse_type_string(row.type_str, file, row.line)
                        target.update(leaf)
                        cons = parse_constraints(row.constraint, file, row.line)
                        apply_constraints(target, base_type_name(target), cons, file, row.line)

                    desc = row.desc.strip()
                    note, extra = parse_dict_enum(row.dictenum, file, row.line)
                    if extra:
                        target.update(extra)
                    if note:
                        desc = f"{desc} {note}" if desc else note
                    if desc:
                        target["description"] = desc

                    has_example, example_val = parse_example(row.example_raw)
                    if has_example:
                        target["example"] = example_val

                if row.required and name not in node["_required"]:
                    node["_required"].append(name)
            else:
                if is_array_seg:
                    target.setdefault("type", "array")
                    target.setdefault("items", {"type": "object", "properties": {}, "_required": []})
                    node = target["items"]
                else:
                    target.setdefault("type", "object")
                    target.setdefault("properties", {})
                    target.setdefault("_required", [])
                    node = target

    return root


def finalize_tree(node: Any) -> Any:
    if not isinstance(node, dict):
        return node
    if "properties" in node:
        for k, v in list(node["properties"].items()):
            node["properties"][k] = finalize_tree(v)
    if "_required" in node:
        req = node.pop("_required")
        if req:
            node["required"] = req
    if "items" in node:
        node["items"] = finalize_tree(node["items"])
    return node


# ---------------------------------------------------------------------------
# 错误码表
# ---------------------------------------------------------------------------


def parse_error_table(lines: List[Tuple[int, str]], file: Path) -> Dict[str, Dict[str, Any]]:
    responses: Dict[str, Dict[str, Any]] = {}
    if not lines:
        return responses
    header_cells = [clean_cell(c) for c in split_table_row(lines[0][1])]
    expected = ["HTTP", "业务码", "描述", "触发场景"]
    if header_cells != expected:
        raise ParseError(file, lines[0][0], f"错误码表表头不符合 4 列规范，实得：{header_cells}")
    body = lines[2:]
    grouped: Dict[str, List[str]] = {}
    for lineno, raw in body:
        if not raw.strip().startswith("|"):
            break
        cells = [clean_cell(c) for c in split_table_row(raw)]
        if len(cells) != 4:
            raise ParseError(file, lineno, f"错误码表行应为 4 列，实得 {len(cells)} 列：{raw!r}")
        http, code, desc, trigger = cells
        if not re.fullmatch(r"\d{3}", http):
            raise ParseError(file, lineno, f"HTTP 列应为三位数字状态码，实得 {http!r}")
        grouped.setdefault(http, []).append(f"- **{code}**：{desc}（{trigger}）")
    for http, entries in grouped.items():
        responses[http] = {"description": "\n".join(entries)}
    return responses


# ---------------------------------------------------------------------------
# blockquote 解析
# ---------------------------------------------------------------------------

LINE1_RE = re.compile(
    r"^>\s*\*\*(\w+)\*\*\s*`([^`]+)`\s*\|\s*\*\*operationId\*\*:\s*`([^`]+)`\s*\|\s*"
    r"\*\*Tags\*\*:\s*([^|]+?)\s*\|\s*\*\*Auth\*\*:\s*([^|]+?)"
    r"(?:\s*\|\s*\*\*Content-Type\*\*:\s*(.+?))?\s*$"
)
LINE2_RE = re.compile(
    r"^>\s*\*\*Resource\*\*:\s*`([^`]+)`（([^）]*)）\s*\|\s*\*\*Operation\*\*:\s*([^|]+?)\s*\|\s*"
    r"\*\*Idempotent\*\*:\s*([^|]+?)\s*\|\s*\*\*Cacheable\*\*:\s*(.+?)\s*$"
)
LINE3_RE = re.compile(r"^>\s*\*\*Summary\*\*:\s*(.+)$")
LINE4_RE = re.compile(r"^>\s*\*\*Deprecated\*\*:\s*(.+)$")


def parse_blockquote(lines: List[Tuple[int, str]], file: Path) -> Dict[str, Any]:
    if len(lines) < 3:
        raise ParseError(file, lines[0][0] if lines else 0, "顶部 blockquote 应至少含 3 行")
    l1no, l1 = lines[0]
    l2no, l2 = lines[1]
    l3no, l3 = lines[2]

    m1 = LINE1_RE.match(l1)
    if not m1:
        raise ParseError(file, l1no, f"顶部 blockquote 第 1 行格式不符：{l1!r}")
    method, path, op_id, tags, auth, content_type = m1.groups()
    if method not in METHODS:
        raise ParseError(file, l1no, f"未知 HTTP 方法：{method!r}")

    m2 = LINE2_RE.match(l2)
    if not m2:
        raise ParseError(file, l2no, f"顶部 blockquote 第 2 行格式不符：{l2!r}")
    resource, resource_cn, operation, idempotent, cacheable = m2.groups()

    m3 = LINE3_RE.match(l3)
    if not m3:
        raise ParseError(file, l3no, f"顶部 blockquote 第 3 行格式不符：{l3!r}")
    summary = m3.group(1).strip()

    deprecated = False
    if len(lines) >= 4:
        l4no, l4 = lines[3]
        m4 = LINE4_RE.match(l4)
        if m4:
            deprecated = m4.group(1).strip().lower().startswith("true")

    return {
        "method": method.lower(),
        "path": path.strip(),
        "operationId": op_id.strip(),
        "tags": [t.strip() for t in tags.split("/") if t.strip()],
        "auth": auth.strip(),
        "content_type": (content_type or "application/json").strip(),
        "resource": resource.strip(),
        "resource_cn": resource_cn.strip(),
        "operation": operation.strip(),
        "idempotent": idempotent.strip(),
        "cacheable": cacheable.strip(),
        "summary": summary,
        "deprecated": deprecated,
    }


# ---------------------------------------------------------------------------
# endpoint 文件切分与逐节解析
# ---------------------------------------------------------------------------

SECTION_HEADER_RE = re.compile(r"^\*\*(.+?)\*\*$")
BLOCKQUOTE_START_RE = re.compile(r"^>\s*\*\*(\w+)\*\*\s*`")


def split_endpoints(numbered_lines: List[Tuple[int, str]]) -> List[List[Tuple[int, str]]]:
    starts = [i for i, (_, line) in enumerate(numbered_lines) if BLOCKQUOTE_START_RE.match(line)]
    blocks = []
    for idx, start in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else len(numbered_lines)
        blocks.append(numbered_lines[start:end])
    return blocks


def collect_blockquote_lines(block: List[Tuple[int, str]]) -> Tuple[List[Tuple[int, str]], int]:
    bq = []
    i = 0
    while i < len(block) and block[i][1].strip().startswith(">"):
        bq.append(block[i])
        i += 1
    return bq, i


def split_sections(block: List[Tuple[int, str]], file: Path) -> Dict[str, List[Tuple[int, str]]]:
    sections: Dict[str, List[Tuple[int, str]]] = {}
    current: Optional[str] = None
    for lineno, line in block:
        stripped = line.strip()
        m = SECTION_HEADER_RE.match(stripped)
        if m and m.group(1) in SECTION_ORDER:
            current = m.group(1)
            sections[current] = []
            continue
        if current is not None:
            sections[current].append((lineno, line))
    return sections


def extract_table_lines(section_lines: List[Tuple[int, str]]) -> List[Tuple[int, str]]:
    """section_lines 前导空行跳过后，若不是"（无）"，取表头起的连续表格行。"""
    trimmed = [(n, l) for n, l in section_lines]
    # 去掉首尾空白行
    while trimmed and not trimmed[0][1].strip():
        trimmed.pop(0)
    if not trimmed:
        return []
    if trimmed[0][1].strip() in ("（无）", "(无)"):
        return []
    table_lines = []
    for lineno, line in trimmed:
        if line.strip().startswith("|"):
            table_lines.append((lineno, line))
        elif table_lines:
            break
    return table_lines


def narrative_markdown(section_name: str, section_lines: List[Tuple[int, str]]) -> str:
    body = "\n".join(l for _, l in section_lines).strip("\n")
    return f"#### {section_name}\n\n{body}" if body else f"#### {section_name}\n\n（无）"


# ---------------------------------------------------------------------------
# schemas 文件解析
# ---------------------------------------------------------------------------

SCHEMA_HEADER_RE = re.compile(r"^#{1,4}\s+.*")
SCHEMA_NAME_RE = re.compile(r"\b([A-Z][A-Za-z0-9]+)\b")


def is_endpoint_file(numbered_lines: List[Tuple[int, str]]) -> bool:
    return any(BLOCKQUOTE_START_RE.match(line) for _, line in numbered_lines)


def parse_schemas_file(numbered_lines: List[Tuple[int, str]], file: Path,
                        schema_registry: Dict[str, Any], ref_usages: List[Tuple[str, Path, int]]) -> None:
    headers = [i for i, (_, l) in enumerate(numbered_lines) if SCHEMA_HEADER_RE.match(l.strip())]
    for idx, start in enumerate(headers):
        end = headers[idx + 1] if idx + 1 < len(headers) else len(numbered_lines)
        header_line = numbered_lines[start][1].strip()
        m = SCHEMA_NAME_RE.search(header_line.lstrip("#").strip())
        if not m:
            continue  # 非 schema 标题（如纯中文小节标题），跳过
        name = m.group(1)
        block = numbered_lines[start + 1:end]
        table_lines = extract_table_lines(block)
        if not table_lines:
            continue  # 该标题下没有 7 列字段表，视为说明性标题而非 schema 定义
        rows = parse_field_table(table_lines, file)
        tree = build_schema_tree(rows, file, schema_registry, ref_usages)
        tree = finalize_tree(tree)
        if name in schema_registry and schema_registry[name] != tree:
            raise ParseError(file, numbered_lines[start][0],
                              f"schema `{name}` 重复定义且内容不一致（已存在于其它文件）")
        schema_registry[name] = tree


# ---------------------------------------------------------------------------
# endpoint 文件解析主流程
# ---------------------------------------------------------------------------


def parse_endpoint_file(numbered_lines: List[Tuple[int, str]], file: Path,
                         schema_registry: Dict[str, Any],
                         ref_usages: List[Tuple[str, Path, int]]) -> List[Dict[str, Any]]:
    operations = []
    for block in split_endpoints(numbered_lines):
        bq_lines, consumed = collect_blockquote_lines(block)
        header = parse_blockquote(bq_lines, file)
        rest = block[consumed:]
        sections = split_sections(rest, file)

        missing = [s for s in SECTION_ORDER if s != "复杂校验" and s not in sections]
        if missing:
            raise ParseError(
                file, bq_lines[0][0],
                f"endpoint `{header['operationId']}` 缺少必选小节：{missing}（缺项须显式写"
                f"「**{missing[0]}**」标题 + 「（无）」，不能整节省略）",
            )

        op: Dict[str, Any] = {
            "operationId": header["operationId"],
            "summary": header["summary"],
            "tags": header["tags"] or ["default"],
            "x-resource": header["resource"],
            "x-resource-cn": header["resource_cn"],
            "x-operation": header["operation"],
            "x-idempotent": header["idempotent"],
            "x-cacheable": header["cacheable"],
            "x-auth": header["auth"],
            "security": [{"default": []}],
        }
        if header["deprecated"]:
            op["deprecated"] = True

        parameters = []
        for sec, in_ in (("Path Params", "path"), ("Query Params", "query"), ("Headers", "header")):
            table_lines = extract_table_lines(sections[sec])
            rows = parse_field_table(table_lines, file) if table_lines else []
            for row in rows:
                if "." in row.path or "[]" in row.path:
                    raise ParseError(file, row.line, f"{sec} 字段路径不支持嵌套：{row.path!r}")
                schema = parse_type_string(row.type_str, file, row.line)
                cons = parse_constraints(row.constraint, file, row.line)
                apply_constraints(schema, base_type_name(schema), cons, file, row.line)
                desc = row.desc.strip()
                note, extra = parse_dict_enum(row.dictenum, file, row.line)
                if extra:
                    schema.update(extra)
                if note:
                    desc = f"{desc} {note}" if desc else note
                has_example, example_val = parse_example(row.example_raw)
                param = {
                    "name": row.path,
                    "in": in_,
                    "required": True if in_ == "path" else row.required,
                    "description": desc,
                    "schema": schema,
                }
                if has_example:
                    param["example"] = example_val
                parameters.append(param)
        if parameters:
            op["parameters"] = parameters

        body_table = extract_table_lines(sections["Body"])
        if body_table:
            rows = parse_field_table(body_table, file)
            tree = build_schema_tree(rows, file, schema_registry, ref_usages)
            tree = finalize_tree(tree)
            op["requestBody"] = {
                "required": any(r.required for r in rows),
                "content": {header["content_type"]: {"schema": tree}},
            }

        resp200_table = extract_table_lines(sections["Response 200"])
        responses: Dict[str, Any] = {}
        if resp200_table:
            rows = parse_field_table(resp200_table, file)
            tree = build_schema_tree(rows, file, schema_registry, ref_usages)
            tree = finalize_tree(tree)
            responses["200"] = {
                "description": header["summary"] or "成功响应",
                "content": {"application/json": {"schema": tree}},
            }

        err_table = extract_table_lines(sections["Response 4xx/5xx"])
        if err_table:
            err_responses = parse_error_table(err_table, file)
            for code, entry in err_responses.items():
                if code in responses:
                    responses[code]["description"] += "\n\n补充（错误码表）:\n" + entry["description"]
                else:
                    ref_usages.append(("ErrorBody", file, err_table[0][0]))
                    responses[code] = {
                        "description": entry["description"],
                        "content": {"application/json": {"schema": {"$ref": "#/components/schemas/ErrorBody"}}},
                    }
        if not responses:
            raise ParseError(file, bq_lines[0][0], "endpoint 缺少任何 Response（200 与 4xx/5xx 均为空）")
        op["responses"] = responses

        narrative_parts = []
        for sec in ("处理流程", "关联 DB 表", "字段来源", "测试要点", "复杂校验"):
            if sec in sections and sections[sec]:
                trimmed = sections[sec]
                while trimmed and not trimmed[0][1].strip():
                    trimmed = trimmed[1:]
                if trimmed:
                    narrative_parts.append(narrative_markdown(sec, sections[sec]))
        if narrative_parts:
            op["description"] = "\n\n".join(narrative_parts)

        operations.append({"method": header["method"], "path": header["path"], "operation": op})
    return operations


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------


def read_numbered_lines(file: Path) -> List[Tuple[int, str]]:
    text = file.read_text(encoding="utf-8")
    return [(i + 1, line) for i, line in enumerate(text.splitlines())]


def collect_md_files(inputs: List[str]) -> List[Path]:
    files: List[Path] = []
    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.md")))
        elif p.is_file():
            files.append(p)
        else:
            raise SystemExit(f"输入路径不存在：{raw}")
    return files


def build_openapi(files: List[Path], title: str, version: str) -> Dict[str, Any]:
    schema_registry: Dict[str, Any] = {}
    ref_usages: List[Tuple[str, Path, int]] = []
    all_ops: List[Dict[str, Any]] = []

    endpoint_files = []
    schema_files = []
    for f in files:
        lines = read_numbered_lines(f)
        if is_endpoint_file(lines):
            endpoint_files.append((f, lines))
        else:
            schema_files.append((f, lines))

    for f, lines in schema_files:
        parse_schemas_file(lines, f, schema_registry, ref_usages)

    for f, lines in endpoint_files:
        all_ops.extend(parse_endpoint_file(lines, f, schema_registry, ref_usages))

    # ErrorBody 占位（若未在任何 schemas 文件中定义）
    if any(name == "ErrorBody" for name, _, _ in ref_usages) and "ErrorBody" not in schema_registry:
        schema_registry["ErrorBody"] = {
            "type": "object",
            "properties": {
                "success": {"type": "boolean", "example": False},
                "code": {"type": "string", "description": "业务码，见 error-code-conventions.md"},
                "message": {"type": "string", "description": "错误描述"},
            },
            "required": ["success", "code", "message"],
        }
        print("警告：Response 4xx/5xx 引用了 `ErrorBody` 但未在任何 schemas 文件中定义，"
              "已自动生成占位 schema（type/properties 为最小猜测，建议在项目 schemas.md 补充定义）",
              file=sys.stderr)

    # 统一校验所有 $ref 是否可解析（ErrorBody 占位已兜底，此处仍会命中并通过）
    for name, f, lineno in ref_usages:
        if name not in schema_registry:
            raise ParseError(f, lineno, f"`$ref: {name}` 无法解析：未在任何 schemas 文件中找到该 schema 定义")

    paths: Dict[str, Any] = {}
    for item in all_ops:
        paths.setdefault(item["path"], {})[item["method"]] = item["operation"]

    doc = {
        "openapi": "3.0.3",
        "info": {"title": title, "version": version},
        "paths": paths,
        "components": {
            "schemas": schema_registry,
            "securitySchemes": {
                "default": {
                    "type": "http",
                    "scheme": "bearer",
                    "description": "占位鉴权方案 — 实际鉴权口径见项目 conventions.md 1；"
                                    "各 operation 的 Auth 原文见 x-auth 扩展字段",
                }
            },
        },
    }
    return doc


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs", nargs="+", help="endpoint/schemas md 文件或目录（可多个）")
    parser.add_argument("-o", "--output", default="openapi.json", help="输出文件路径")
    parser.add_argument("--title", default="API", help="OpenAPI info.title")
    parser.add_argument("--version", default="0.1.0", help="OpenAPI info.version")
    args = parser.parse_args(argv)

    files = collect_md_files(args.inputs)
    if not files:
        print("未找到任何 .md 文件", file=sys.stderr)
        return 1

    try:
        doc = build_openapi(files, args.title, args.version)
    except ParseError as e:
        print(f"解析失败：{e}", file=sys.stderr)
        return 2

    out_path = Path(args.output)
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已生成 {out_path}（{len(doc['paths'])} 个 path，{len(doc['components']['schemas'])} 个 schema）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
