#!/usr/bin/env python3
"""
md2pdma.py — Markdown -> PDManer JSON（merge 模式）。
S6 产出。

用法:
  python md2pdma.py <dbdesign_dir>
  python md2pdma.py db-design/

从 dbdesign_dir 下的 *.md 文件解析表定义，从 dicts.md 解析字典，
与旧 DemoTicket.pdma.json merge 后输出新 JSON。
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from dbdesign_core import (
    parse_table_md, parse_dicts_md,
    table_to_pdma_entity, dict_to_pdma, logic_entity_to_pdma,
)

TEMPLATE_DIR = Path(__file__).parent.parent / "references" / "json"


def load_template_part(filename: str) -> dict:
    path = TEMPLATE_DIR / filename
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def merge_entity(old_entity: dict, new_entity: dict) -> dict:
    merged = dict(old_entity)
    merged["defKey"] = new_entity["defKey"]
    merged["defName"] = new_entity["defName"]
    merged["comment"] = new_entity["comment"]
    merged["fields"] = merge_fields(old_entity.get("fields", []), new_entity["fields"])
    return merged


def merge_fields(old_fields: list, new_fields: list) -> list:
    old_map = {f["defKey"]: f for f in old_fields}
    result = []
    for nf in new_fields:
        key = nf["defKey"]
        if key in old_map:
            merged = dict(old_map[key])
            for prop in ["defName", "comment", "domain", "type", "len", "scale",
                         "notNull", "defaultValue", "primaryKey", "autoIncrement",
                         "refDict", "uiHint", "baseType", "id"]:
                merged[prop] = nf[prop]
            result.append(merged)
        else:
            result.append(nf)
    return result



def find_pdma(dbdir, must_exist):
    cands = sorted(dbdir.glob("*.pdma.json"))
    if len(cands) == 1:
        return cands[0]
    if len(cands) > 1:
        raise SystemExit(f"[ERROR] 目录下存在多个 .pdma.json，请只保留一个: {[c.name for c in cands]}")
    derived = dbdir / (dbdir.resolve().name + ".pdma.json")
    if must_exist and not derived.exists():
        raise SystemExit(f"[ERROR] 目录下无 .pdma.json（期望 {derived.name}）")
    return derived

def main():
    if len(sys.argv) < 2:
        print("用法: python md2pdma.py <dbdesign_dir>")
        sys.exit(1)

    dbdir = Path(sys.argv[1])
    pdma_path = find_pdma(dbdir, must_exist=False)
    dicts_path = dbdir / "dicts.md"

    old_pdma = {}
    if pdma_path.exists():
        with open(pdma_path, "r", encoding="utf-8") as f:
            old_pdma = json.load(f)

    template = load_template_part("pdmaner-template.json")

    skip_files = {"index.md", "dicts.md", "readme.md"}
    md_files = sorted([
        f for f in dbdir.glob("*.md")
        if f.name.lower() not in skip_files
    ])

    tables = []
    all_logic_entities = []
    for mf in md_files:
        try:
            t = parse_table_md(str(mf))
            if t.defKey:
                tables.append(t)
                for le in t.logicEntities:
                    all_logic_entities.append(le)
        except Exception as e:
            print(f"[ERROR] 解析 {mf.name} 失败: {e}")

    dicts = []
    if dicts_path.exists():
        dicts = parse_dicts_md(str(dicts_path))

    old_entities_map = {e["defKey"]: e for e in old_pdma.get("entities", [])}
    new_entities = []
    for t in tables:
        new_entity = table_to_pdma_entity(t)
        if t.defKey in old_entities_map:
            new_entity = merge_entity(old_entities_map[t.defKey], new_entity)
        new_entities.append(new_entity)

    for key, old_e in old_entities_map.items():
        if not any(t.defKey == key for t in tables):
            print(f"[WARN] JSON 中有表 {key} 但 MD 中无对应文件，保留在 JSON 中")
            new_entities.append(old_e)

    new_dicts = [dict_to_pdma(d) for d in dicts]

    new_logic_entities = [logic_entity_to_pdma(le) for le in all_logic_entities]

    uuid_map_path = TEMPLATE_DIR / "pdmaner-uuid-map.json"
    infra = {}
    if uuid_map_path.exists():
        with open(uuid_map_path, "r", encoding="utf-8") as f:
            infra = json.load(f).get("infra", {})

    view_groups = old_pdma.get("viewGroups", [])
    if not view_groups:
        groups: dict[str, list[str]] = {}
        module_names = {
            "TKT": "门票", "OMS": "订单", "Common": "通用", "Orders": "支付",
        }
        for e in new_entities:
            mod = e["defKey"].split("_")[0]
            groups.setdefault(mod, []).append(e["id"])
        from dbdesign_core import _genuuid
        for mod, entity_ids in groups.items():
            view_groups.append({
                "id": _genuuid(),
                "defKey": mod,
                "defName": module_names.get(mod, mod),
                "refEntities": entity_ids,
                "refViews": [],
                "refDiagrams": [],
                "refDicts": [],
            })

    pdma = {
        "name": old_pdma.get("name", pdma_path.name.replace(".pdma.json", "")),
        "describe": old_pdma.get("describe", pdma_path.name.replace(".pdma.json", "") + " 数据库设计"),
        "avatar": "",
        "version": "4.9.4",
        "createdTime": old_pdma.get("createdTime", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "updatedTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "dbConns": [],
        "profile": infra.get("profile", template.get("profile", {})),
        "entities": new_entities,
        "views": old_pdma.get("views", []),
        "dicts": new_dicts,
        "viewGroups": view_groups,
        "domains": infra.get("domains", template.get("domains", [])),
        "dataTypeMapping": infra.get("dataTypeMapping", template.get("dataTypeMapping", {})),
        "diagrams": old_pdma.get("diagrams", []),
        "standardFields": old_pdma.get("standardFields", []),
        "dbConn": [],
        "namingRules": old_pdma.get("namingRules", []),
    }

    with open(pdma_path, "w", encoding="utf-8") as f:
        json.dump(pdma, f, ensure_ascii=False, indent=2)

    print(f"md2pdma: 生成 {pdma_path}")
    print(f"  entities: {len(new_entities)}")
    print(f"  dicts: {len(new_dicts)}")
    print(f"  logicEntities: {len(new_logic_entities)}")


if __name__ == "__main__":
    main()
