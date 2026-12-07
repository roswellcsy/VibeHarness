"""
DBDesign 核心数据模型 + MD/PDManer 双向解析器。
S3+S4 产出：canonical AST + MD parser/renderer + PDManer parser/renderer。
"""

import json
import re
import os
from dataclasses import dataclass, field as dc_field
from typing import Optional
from pathlib import Path

DOMAIN_TO_BASETYPE = {
    "domains_Id": "dataType_long",
    "domains_ApplyNo": "dataType_string",
    "domains_Code": "dataType_string",
    "domains_LongCode": "dataType_string",
    "domains_LinkUrl": "dataType_string",
    "domains_JsonData": "dataType_Json",
    "domains_Title": "dataType_chsString",
    "domains_ShortTitle": "dataType_chsString",
    "domains_LongTitle": "dataType_chsString",
    "domains_DescText": "dataType_largeText",
    "domains_Status": "dataType_smallInt",
    "domains_BitStatus": "dataType_int",
    "domains_Boolean": "dataType_bit",
    "domains_Int": "dataType_int",
    "domains_Count": "dataType_long",
    "domains_Amount": "dataType_double",
    "domains_Percent": "dataType_double",
    "domains_Double": "dataType_double",
    "domains_Money": "dataType_double",
    "domains_LongMoney": "dataType_double",
    "domains_DateTime": "dataType_date",
}


@dataclass
class FieldDef:
    defKey: str
    defName: str
    domain: str
    comment: str = ""
    notNull: bool = False
    defaultValue: str = ""
    primaryKey: bool = False
    autoIncrement: bool = False
    type: str = ""
    len: str = ""
    scale: str = ""
    refDict: Optional[str] = None
    uiHint: Optional[str] = None


@dataclass
class IndexDef:
    name: str
    indexType: str = "INDEX"
    isUnique: bool = False
    fields: str = ""
    order: str = "ASC"
    condition: str = ""
    comment: str = ""


@dataclass
class LogicEntityDef:
    defKey: str
    defName: str = ""
    fields: list = dc_field(default_factory=list)


@dataclass
class DictItemDef:
    defKey: str
    defName: str
    sort: str = ""
    intro: str = ""
    parentKey: str = ""
    enabled: bool = True


@dataclass
class DictDef:
    defKey: str
    defName: str
    intro: str = ""
    items: list = dc_field(default_factory=list)


@dataclass
class TableDef:
    defKey: str
    defName: str
    module: str = ""
    comment: str = ""
    primaryKeyType: str = ""
    fields: list = dc_field(default_factory=list)
    indexes: list = dc_field(default_factory=list)
    logicEntities: list = dc_field(default_factory=list)


# --- MD Parsing ---

def _parse_bool(val: str) -> bool:
    return val.strip().upper() in ("Y", "YES", "1", "TRUE")


def _to_md_bool(val: bool) -> str:
    return "Y" if val else "N"


def _parse_nullable(val: str) -> Optional[str]:
    v = val.strip()
    if v in ("-", "", "null", "NULL", "None"):
        return None
    return v


def _to_md_nullable(val: Optional[str]) -> str:
    if val is None:
        return "-"
    return val


def _parse_md_row(cells: list[str]) -> Optional[FieldDef]:
    if len(cells) < 14:
        return None
    _, defKey, defName, domain, comment, notNull, default, pk, ai, dtype, length, scale, refDict, uiHint = [
        c.strip() for c in cells[:14]
    ]
    return FieldDef(
        defKey=defKey,
        defName=defName,
        domain=domain,
        comment=comment,
        notNull=_parse_bool(notNull),
        defaultValue=default if default != "-" else "",
        primaryKey=_parse_bool(pk),
        autoIncrement=_parse_bool(ai),
        type=dtype,
        len=length if length != "-" else "",
        scale=scale if scale != "-" else "",
        refDict=_parse_nullable(refDict),
        uiHint=_parse_nullable(uiHint),
    )


def _parse_md_table(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    rows = []
    i = start
    while i < len(lines):
        line = lines[i].strip()
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.split("|")]
        if cells and cells[0] == "":
            cells = cells[1:]
        if cells and cells[-1] == "":
            cells = cells[:-1]
        if all(c.replace("-", "").replace(":", "").strip() == "" for c in cells):
            i += 1
            continue
        rows.append(cells)
        i += 1
    return rows, i


def parse_table_md(filepath: str) -> TableDef:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    table = TableDef(defKey="", defName="")
    section = ""

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        h1 = re.match(r"^#\s+(\S+)\s+--\s+(.+)$", line)
        if h1:
            table.defKey = h1.group(1).strip()
            table.defName = h1.group(2).strip()
            for look in range(1, min(5, len(lines) - i)):
                meta_line = lines[i + look]
                if re.search(r"模块[：:]", meta_line):
                    m_mod = re.search(r"模块[：:]\s*(\w+)", meta_line)
                    if m_mod:
                        table.module = m_mod.group(1)
                    m_pk = re.search(r"主键[：:]\s*(\w+)", meta_line)
                    if m_pk:
                        table.primaryKeyType = m_pk.group(1)
                    break
            i += 1
            continue

        h2 = re.match(r"^##\s+(.+)$", line)
        if h2:
            section = h2.group(1).strip()
            i += 1
            continue

        h3 = re.match(r"^###\s+LogicEntity:\s*(\S+)(?:\s+--\s+(.+))?$", line)
        if h3:
            le = LogicEntityDef(defKey=h3.group(1), defName=h3.group(2) or "")
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("|"):
                i += 1
            if i < len(lines) and lines[i].strip().startswith("|"):
                rows, i = _parse_md_table(lines, i)
                if len(rows) > 1:
                    for row in rows[1:]:
                        if len(row) >= 4:
                            le.fields.append(FieldDef(
                                defKey=row[0], defName=row[1],
                                domain=row[2], comment=row[3] if len(row) > 3 else "",
                            ))
            table.logicEntities.append(le)
            continue

        if line.strip().startswith("|") and section:
            rows, i = _parse_md_table(lines, i)
            if not rows:
                continue

            if "字段" in section:
                for row in rows[1:]:
                    fd = _parse_md_row(row)
                    if fd:
                        table.fields.append(fd)

            elif "索引" in section:
                for row in rows[1:]:
                    if len(row) >= 7:
                        table.indexes.append(IndexDef(
                            name=row[0], indexType=row[1],
                            isUnique=_parse_bool(row[2]),
                            fields=row[3], order=row[4],
                            condition=row[5] if row[5] != "-" else "",
                            comment=row[6] if len(row) > 6 else "",
                        ))
            continue

        if not section and line.strip() and not line.startswith(">") and not line.startswith("#"):
            if table.defKey and not table.comment:
                table.comment = line.strip()

        i += 1

    return table


def parse_dicts_md(filepath: str) -> list[DictDef]:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    dicts = []
    current: Optional[DictDef] = None
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()

        h3 = re.match(r"^###\s+(Dict_\S+)\s+--\s+(.+)$", line)
        if h3:
            if current:
                dicts.append(current)
            current = DictDef(defKey=h3.group(1), defName=h3.group(2).strip())
            i += 1
            continue

        if current and line.strip().startswith("|"):
            rows, i = _parse_md_table(lines, i)
            for row in rows[1:]:
                if len(row) >= 2:
                    item = DictItemDef(defKey=row[0], defName=row[1])
                    if len(row) >= 3:
                        item.sort = row[2]
                    if len(row) >= 4:
                        item.intro = row[3]
                    current.items.append(item)
            continue

        i += 1

    if current:
        dicts.append(current)
    return dicts


# --- MD Rendering ---

def render_table_md(table: TableDef) -> str:
    lines = []
    pk_info = f"{table.primaryKeyType}（业务主键）" if table.primaryKeyType else ""
    lines.append(f"# {table.defKey} -- {table.defName}")
    lines.append("")
    lines.append(f"> [<- 返回汇总](index.md) | 模块：{table.module} | 主键：{pk_info}")
    lines.append("")
    if table.comment:
        lines.append(table.comment)
        lines.append("")

    lines.append("## 字段定义")
    lines.append("")
    hdr = "| # | 字段代码 | 显示名称 | 数据域 | 说明 | 不空 | 默认值 | 主键 | 自增 | 数据类型 | 长度 | 小数位 | 数据字典 | UI建议 |"
    sep = "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    lines.append(hdr)
    lines.append(sep)
    for idx, f in enumerate(table.fields, 1):
        row = (
            f"| {idx} | {f.defKey} | {f.defName} | {f.domain} | {f.comment} "
            f"| {_to_md_bool(f.notNull)} | {f.defaultValue or '-'} "
            f"| {_to_md_bool(f.primaryKey)} | {_to_md_bool(f.autoIncrement)} "
            f"| {f.type} | {f.len or '-'} | {f.scale or '-'} "
            f"| {_to_md_nullable(f.refDict)} | {_to_md_nullable(f.uiHint)} |"
        )
        lines.append(row)

    lines.append("")
    lines.append("## 索引")
    lines.append("")
    lines.append("| 索引名 | 类型 | 唯一 | 字段 | 排序 | 条件 | 说明 |")
    lines.append("|---|---|---|---|---|---|---|")
    for ix in table.indexes:
        lines.append(
            f"| {ix.name} | {ix.indexType} | {_to_md_bool(ix.isUnique)} "
            f"| {ix.fields} | {ix.order} | {ix.condition or '-'} | {ix.comment} |"
        )

    if table.logicEntities:
        lines.append("")
        lines.append("## 逻辑实体")
        for le in table.logicEntities:
            lines.append("")
            title = f"### LogicEntity: {le.defKey}"
            if le.defName:
                title += f" -- {le.defName}"
            lines.append(title)
            lines.append("")
            lines.append("| 字段代码 | 显示名称 | 数据域 | 说明 |")
            lines.append("|---|---|---|---|")
            for lf in le.fields:
                lines.append(f"| {lf.defKey} | {lf.defName} | {lf.domain} | {lf.comment} |")
    else:
        lines.append("")
        lines.append("## 逻辑实体")
        lines.append("")
        lines.append("无逻辑实体")

    lines.append("")
    return "\n".join(lines)


def render_dicts_md(dicts: list[DictDef]) -> str:
    lines = ["# 全局数据字典", "", "> [<- 返回汇总](index.md)", ""]

    std_keys = {"Dict_Status", "Dict_YesNo"}
    std = [d for d in dicts if d.defKey in std_keys]
    biz = [d for d in dicts if d.defKey not in std_keys]

    if std:
        lines.append("## 标准字典")
        for d in std:
            lines.append("")
            lines.append(f"### {d.defKey} -- {d.defName}")
            lines.append("")
            has_intro = any(it.intro for it in d.items)
            if has_intro:
                lines.append("| 值 | 名称 | 排序 | 说明 |")
                lines.append("|---|---|---|---|")
                for it in d.items:
                    lines.append(f"| {it.defKey} | {it.defName} | {it.sort} | {it.intro} |")
            else:
                lines.append("| 值 | 名称 | 排序 |")
                lines.append("|---|---|---|")
                for it in d.items:
                    lines.append(f"| {it.defKey} | {it.defName} | {it.sort} |")

    if biz:
        lines.append("")
        lines.append("## 业务字典")
        for d in biz:
            lines.append("")
            lines.append(f"### {d.defKey} -- {d.defName}")
            lines.append("")
            has_intro = any(it.intro for it in d.items)
            if has_intro:
                lines.append("| 值 | 名称 | 排序 | 说明 |")
                lines.append("|---|---|---|---|")
                for it in d.items:
                    lines.append(f"| {it.defKey} | {it.defName} | {it.sort} | {it.intro} |")
            else:
                lines.append("| 值 | 名称 | 排序 |")
                lines.append("|---|---|---|")
                for it in d.items:
                    lines.append(f"| {it.defKey} | {it.defName} | {it.sort} |")

    lines.append("")
    return "\n".join(lines)


def render_index_md(tables: list[TableDef], dicts_file: str = "dicts.md", pdma_file: str = "project.pdma.json") -> str:
    from datetime import date
    project = pdma_file.replace(".pdma.json", "")
    lines = [f"# {project} 数据库设计", ""]
    lines.append(f"> 最后更新：{date.today().isoformat()} | PDManer 文件：[{pdma_file}]({pdma_file}) | 字典：[{dicts_file}]({dicts_file})")
    lines.append("")

    groups: dict[str, list[TableDef]] = {}
    for t in tables:
        mod = t.module or "Other"
        groups.setdefault(mod, []).append(t)

    MODULE_NAMES = {
        "TKT": "门票模块", "OMS": "订单管理", "Common": "通用",
        "SharedMall": "跨项目复用", "Other": "其他",
    }
    for mod, tbls in groups.items():
        mod_name = MODULE_NAMES.get(mod, mod)
        lines.append(f"## {mod} -- {mod_name}（{len(tbls)} 表）")
        lines.append("")
        lines.append("| 表名 | 中文名 | 主键 | 用途 |")
        lines.append("|---|---|---|---|")
        for t in tbls:
            pk = t.primaryKeyType or "Id"
            desc = t.comment[:40] if t.comment else ""
            lines.append(f"| [{t.defKey}]({t.defKey}.md) | {t.defName} | {pk} | {desc} |")
        lines.append("")

    return "\n".join(lines)


# --- PDManer JSON Conversion (UUID-based) ---

import uuid as _uuid

def _genuuid() -> str:
    return str(_uuid.uuid4()).upper()


def _load_uuid_map() -> dict:
    map_path = Path(__file__).parent.parent / "references" / "json" / "pdmaner-uuid-map.json"
    if map_path.exists():
        with open(map_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"domain_map": {}, "basetype_map": {}}


_UUID_MAP = None

def _get_uuid_map():
    global _UUID_MAP
    if _UUID_MAP is None:
        _UUID_MAP = _load_uuid_map()
    return _UUID_MAP


def _domain_to_uuid(domain_str: str) -> str:
    m = _get_uuid_map()
    return m.get("domain_map", {}).get(domain_str, domain_str)


def _basetype_to_uuid(basetype_str: str) -> str:
    m = _get_uuid_map()
    return m.get("basetype_map", {}).get(basetype_str, basetype_str)


def field_to_pdma(f: FieldDef, table_key: str) -> dict:
    base_type_str = DOMAIN_TO_BASETYPE.get(f.domain, "dataType_string")
    return {
        "defKey": f.defKey,
        "defName": f.defName,
        "comment": f.comment,
        "domain": _domain_to_uuid(f.domain),
        "type": "",
        "len": f.len,
        "scale": f.scale,
        "primaryKey": f.primaryKey if f.primaryKey else False,
        "notNull": f.notNull,
        "autoIncrement": f.autoIncrement if f.autoIncrement else False,
        "defaultValue": f.defaultValue,
        "hideInGraph": f.defKey in ("CreatedBy", "CreatedDate", "UpdatedBy", "UpdatedDate"),
        "refDict": "",
        "id": _genuuid(),
        "extProps": {},
        "baseType": _basetype_to_uuid(base_type_str),
    }


_ENTITY_HEADERS = [
    {"refKey": "hideInGraph", "hideInGraph": True},
    {"refKey": "defKey", "freeze": False, "hideInGraph": False},
    {"refKey": "defName", "freeze": False, "hideInGraph": False},
    {"refKey": "domain", "freeze": False, "hideInGraph": False},
    {"refKey": "comment", "freeze": False, "hideInGraph": True},
    {"refKey": "notNull", "freeze": False, "hideInGraph": True},
    {"refKey": "defaultValue", "freeze": False, "hideInGraph": True},
    {"refKey": "primaryKey", "freeze": False, "hideInGraph": True},
    {"refKey": "autoIncrement", "freeze": False, "hideInGraph": True},
    {"refKey": "type", "freeze": False, "hideInGraph": True},
    {"refKey": "len", "freeze": False, "hideInGraph": True},
    {"refKey": "scale", "freeze": False, "hideInGraph": True},
    {"refKey": "refDict", "freeze": False, "hideInGraph": True},
    {"refKey": "isStandard", "freeze": False, "hideInGraph": True},
    {"refKey": "uiHint", "freeze": False, "hideInGraph": True},
    {"refKey": "extProps", "freeze": False, "hideInGraph": True},
    {"refKey": "attr1", "freeze": False, "hideInGraph": True},
    {"refKey": "attr2", "freeze": False, "hideInGraph": True},
    {"refKey": "attr3", "freeze": False, "hideInGraph": True},
    {"refKey": "attr4", "freeze": False, "hideInGraph": True},
    {"refKey": "attr5", "freeze": False, "hideInGraph": True},
    {"refKey": "attr6", "freeze": False, "hideInGraph": True},
    {"refKey": "attr7", "freeze": False, "hideInGraph": True},
    {"refKey": "attr8", "freeze": False, "hideInGraph": True},
    {"refKey": "attr9", "freeze": False, "hideInGraph": True},
]


def table_to_pdma_entity(table: TableDef) -> dict:
    fields = [field_to_pdma(f, table.defKey) for f in table.fields]
    return {
        "id": _genuuid(),
        "defKey": table.defKey,
        "defName": table.defName,
        "comment": table.comment,
        "properties": {},
        "fields": fields,
        "indexes": [],
        "headers": list(_ENTITY_HEADERS),
        "correlations": [],
        "type": "P",
        "sysProps": {"nameTemplate": "{defKey}[{defName}]"},
        "notes": {},
    }


def dict_to_pdma(d: DictDef) -> dict:
    items = []
    for it in d.items:
        items.append({
            "defKey": it.defKey,
            "defName": it.defName,
            "sort": it.sort,
            "parentKey": it.parentKey,
            "intro": it.intro,
            "enabled": it.enabled,
            "attr1": "", "attr2": "", "attr3": "",
            "id": _genuuid(),
        })
    return {
        "defKey": d.defKey.replace("Dict_", ""),
        "defName": d.defName,
        "sort": "",
        "intro": d.intro,
        "id": _genuuid(),
        "items": items,
    }


def logic_entity_to_pdma(le: LogicEntityDef) -> dict:
    fields = []
    for f in le.fields:
        base_type_str = DOMAIN_TO_BASETYPE.get(f.domain, "dataType_string")
        fields.append({
            "defKey": f.defKey,
            "defName": f.defName,
            "domain": _domain_to_uuid(f.domain),
            "comment": f.comment,
            "id": _genuuid(),
            "baseType": _basetype_to_uuid(base_type_str),
        })
    return {
        "id": _genuuid(),
        "defKey": le.defKey,
        "defName": le.defName,
        "fields": fields,
    }


def _uuid_to_domain(uuid_str: str) -> str:
    m = _get_uuid_map()
    domain_map = m.get("domain_map", {})
    primary = {}
    for k, v in domain_map.items():
        if v not in primary:
            primary[v] = k
    return primary.get(uuid_str, uuid_str)


def pdma_entity_to_table(entity: dict) -> TableDef:
    defKey = entity.get("defKey", "")
    parts = defKey.split("_", 1)
    module = parts[0] if len(parts) > 1 else ""

    fields = []
    for f in entity.get("fields", []):
        domain_raw = f.get("domain", "")
        domain_str = _uuid_to_domain(domain_raw)
        fields.append(FieldDef(
            defKey=f.get("defKey", ""),
            defName=f.get("defName", ""),
            domain=domain_str,
            comment=f.get("comment", ""),
            notNull=bool(f.get("notNull", False)),
            defaultValue=f.get("defaultValue", ""),
            primaryKey=bool(f.get("primaryKey", False)),
            autoIncrement=bool(f.get("autoIncrement", False)),
            type=f.get("type", ""),
            len=str(f.get("len", "")),
            scale=str(f.get("scale", "")),
            refDict=f.get("refDict") if f.get("refDict") else None,
            uiHint=f.get("uiHint") if f.get("uiHint") else None,
        ))

    pk_field = next((f for f in fields if f.primaryKey), None)
    pk_type = pk_field.defKey if pk_field else ""

    table = TableDef(
        defKey=defKey,
        defName=entity.get("defName", ""),
        module=module,
        comment=entity.get("comment", ""),
        primaryKeyType=pk_type,
        fields=fields,
    )
    return table


def pdma_dict_to_dictdef(d: dict) -> DictDef:
    raw_key = d.get("defKey", "")
    dict_key = raw_key if raw_key.startswith("Dict_") else f"Dict_{raw_key}"
    dd = DictDef(defKey=dict_key, defName=d.get("defName", ""), intro=d.get("intro", ""))
    for it in d.get("items", []):
        dd.items.append(DictItemDef(
            defKey=it.get("defKey", ""),
            defName=it.get("defName", ""),
            sort=str(it.get("sort", "")),
            intro=it.get("intro", ""),
            parentKey=it.get("parentKey", ""),
            enabled=it.get("enabled", True),
        ))
    return dd


def pdma_logic_to_logicdef(le: dict) -> LogicEntityDef:
    led = LogicEntityDef(defKey=le.get("defKey", ""), defName=le.get("defName", ""))
    for f in le.get("fields", []):
        led.fields.append(FieldDef(
            defKey=f.get("defKey", ""),
            defName=f.get("defName", ""),
            domain=f.get("domain", ""),
            comment=f.get("comment", ""),
        ))
    return led


# --- Diff / sync_check ---

class DiffItem:
    def __init__(self, level: str, category: str, path: str, message: str):
        self.level = level
        self.category = category
        self.path = path
        self.message = message

    def __repr__(self):
        return f"[{self.level}] {self.category} | {self.path}: {self.message}"


def diff_fields(md_fields: list[FieldDef], json_fields: list[FieldDef], table_key: str) -> list[DiffItem]:
    diffs = []
    md_map = {f.defKey: f for f in md_fields}
    json_map = {f.defKey: f for f in json_fields}

    for key in md_map:
        if key not in json_map:
            diffs.append(DiffItem("SEMANTIC", "field", f"{table_key}.{key}", "MD 有但 JSON 无（新增字段）"))

    for key in json_map:
        if key not in md_map:
            diffs.append(DiffItem("DESTRUCTIVE", "field", f"{table_key}.{key}", "JSON 有但 MD 无（删除字段）"))

    for key in md_map:
        if key not in json_map:
            continue
        mf, jf = md_map[key], json_map[key]
        props = ["defName", "domain", "comment", "notNull", "defaultValue",
                 "primaryKey", "autoIncrement", "len", "scale"]
        for prop in props:
            mv = getattr(mf, prop)
            jv = getattr(jf, prop)
            if str(mv) != str(jv):
                level = "DESTRUCTIVE" if prop in ("primaryKey", "domain") else "SEMANTIC" if prop != "comment" else "DOC"
                diffs.append(DiffItem(level, "field", f"{table_key}.{key}.{prop}", f"MD={mv} vs JSON={jv}"))

    return diffs


def diff_tables(md_tables: list[TableDef], json_tables: list[TableDef]) -> list[DiffItem]:
    diffs = []
    md_map = {t.defKey: t for t in md_tables}
    json_map = {t.defKey: t for t in json_tables}

    for key in md_map:
        if key not in json_map:
            diffs.append(DiffItem("SEMANTIC", "entity", key, "MD 有但 JSON 无（新增表）"))

    for key in json_map:
        if key not in md_map:
            diffs.append(DiffItem("DESTRUCTIVE", "entity", key, "JSON 有但 MD 无（删除表）"))

    for key in md_map:
        if key not in json_map:
            continue
        mt, jt = md_map[key], json_map[key]
        if mt.defName != jt.defName:
            diffs.append(DiffItem("DOC", "entity", key, f"defName: MD={mt.defName} vs JSON={jt.defName}"))
        diffs.extend(diff_fields(mt.fields, jt.fields, key))

    return diffs


def diff_dicts(md_dicts: list[DictDef], json_dicts: list[DictDef]) -> list[DiffItem]:
    diffs = []
    md_map = {d.defKey: d for d in md_dicts}
    json_map = {d.defKey: d for d in json_dicts}

    for key in md_map:
        if key not in json_map:
            diffs.append(DiffItem("SEMANTIC", "dict", key, "MD 有但 JSON 无"))

    for key in json_map:
        if key not in md_map:
            diffs.append(DiffItem("DESTRUCTIVE", "dict", key, "JSON 有但 MD 无"))

    for key in md_map:
        if key not in json_map:
            continue
        md, jd = md_map[key], json_map[key]
        md_items = {it.defKey: it for it in md.items}
        jd_items = {it.defKey: it for it in jd.items}
        for ik in md_items:
            if ik not in jd_items:
                diffs.append(DiffItem("SEMANTIC", "dict_item", f"{key}.{ik}", "MD 有但 JSON 无"))
        for ik in jd_items:
            if ik not in md_items:
                diffs.append(DiffItem("SEMANTIC", "dict_item", f"{key}.{ik}", "JSON 有但 MD 无"))
        for ik in md_items:
            if ik not in jd_items:
                continue
            mi, ji = md_items[ik], jd_items[ik]
            if mi.defName != ji.defName:
                diffs.append(DiffItem("DOC", "dict_item", f"{key}.{ik}", f"名称: {mi.defName} vs {ji.defName}"))

    return diffs
