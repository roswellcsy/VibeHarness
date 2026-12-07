#!/usr/bin/env python3
"""
pdma2md.py — PDManer JSON -> Markdown。
S6 产出。

用法:
  python pdma2md.py <dbdesign_dir>
  python pdma2md.py db-design/

从 DemoTicket.pdma.json 解析 entities/dicts/logicEntities，
生成/更新对应的 *.md + dicts.md + index.md。
"""

import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from dbdesign_core import (
    pdma_entity_to_table, pdma_dict_to_dictdef, pdma_logic_to_logicdef,
    render_table_md, render_dicts_md, render_index_md,
    TableDef,
)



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
        print("用法: python pdma2md.py <dbdesign_dir>")
        sys.exit(1)

    dbdir = Path(sys.argv[1])
    pdma_path = find_pdma(dbdir, must_exist=True)

    if not pdma_path.exists():
        print(f"[ERROR] PDManer JSON 不存在: {pdma_path}")
        sys.exit(1)

    with open(pdma_path, "r", encoding="utf-8") as f:
        pdma = json.load(f)

    tables = [pdma_entity_to_table(e) for e in pdma.get("entities", [])]
    dicts = [pdma_dict_to_dictdef(d) for d in pdma.get("dicts", [])]
    logic_entities = [pdma_logic_to_logicdef(le) for le in pdma.get("logicEntities", [])]

    le_map: dict[str, list] = {}
    for le in logic_entities:
        matched = False
        for t in tables:
            for f in t.fields:
                if f.domain == "domains_JsonData" and le.defKey in f.defKey:
                    le_map.setdefault(t.defKey, []).append(le)
                    matched = True
                    break
            if matched:
                break
        if not matched:
            le_map.setdefault("_unmatched", []).append(le)

    for t in tables:
        if t.defKey in le_map:
            t.logicEntities = le_map[t.defKey]

    skip_files = {"index.md", "dicts.md", "readme.md"}
    existing_md = {
        f.stem: f for f in dbdir.glob("*.md")
        if f.name.lower() not in skip_files
    }

    written = 0
    for t in tables:
        md_content = render_table_md(t)
        md_path = dbdir / f"{t.defKey}.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        written += 1

    json_table_keys = {t.defKey for t in tables}
    for stem, fpath in existing_md.items():
        if stem not in json_table_keys:
            print(f"[WARN] MD 文件 {fpath.name} 在 JSON 中无对应 entity（疑似删表，需人工确认）")

    if dicts:
        dicts_content = render_dicts_md(dicts)
        dicts_path = dbdir / "dicts.md"
        with open(dicts_path, "w", encoding="utf-8") as f:
            f.write(dicts_content)

    index_content = render_index_md(tables, pdma_file=pdma_path.name)
    index_path = dbdir / "index.md"
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index_content)

    print(f"pdma2md: 更新 {dbdir}")
    print(f"  表文件: {written}")
    print(f"  字典: {len(dicts)}")
    print(f"  逻辑实体: {len(logic_entities)}")
    if "_unmatched" in le_map:
        print(f"  [WARN] {len(le_map['_unmatched'])} 个逻辑实体未匹配到表")


if __name__ == "__main__":
    main()
