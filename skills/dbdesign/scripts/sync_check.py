#!/usr/bin/env python3
"""
sync_check.py — 检查 MD 和 PDManer JSON 两端一致性。
S5 产出。

用法:
  python sync_check.py <dbdesign_dir>
  python sync_check.py db-design/

exit code: 0=无差异 / 1=有语义差异 / 2=有 destructive 差异
"""

import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from dbdesign_core import (
    parse_table_md, parse_dicts_md,
    pdma_entity_to_table, pdma_dict_to_dictdef,
    diff_tables, diff_dicts,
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
        print("用法: python sync_check.py <dbdesign_dir>")
        sys.exit(1)

    dbdir = Path(sys.argv[1])
    pdma_path = find_pdma(dbdir, must_exist=False)
    dicts_path = dbdir / "dicts.md"

    if not pdma_path.exists():
        print(f"[WARN] PDManer JSON 不存在: {pdma_path}")
        print("无法比较，请先运行 md2pdma.py 生成 JSON。")
        sys.exit(0)

    skip_files = {"index.md", "dicts.md", "readme.md"}
    md_files = sorted([
        f for f in dbdir.glob("*.md")
        if f.name.lower() not in skip_files
    ])

    md_tables = []
    for mf in md_files:
        try:
            t = parse_table_md(str(mf))
            if t.defKey:
                md_tables.append(t)
        except Exception as e:
            print(f"[ERROR] 解析 {mf.name} 失败: {e}")

    md_dicts = []
    if dicts_path.exists():
        md_dicts = parse_dicts_md(str(dicts_path))

    with open(pdma_path, "r", encoding="utf-8") as f:
        pdma = json.load(f)

    json_tables = [pdma_entity_to_table(e) for e in pdma.get("entities", [])]
    json_dicts = [pdma_dict_to_dictdef(d) for d in pdma.get("dicts", [])]

    diffs = []
    diffs.extend(diff_tables(md_tables, json_tables))
    diffs.extend(diff_dicts(md_dicts, json_dicts))

    if not diffs:
        print("sync_check: 无差异")
        sys.exit(0)

    destructive = [d for d in diffs if d.level == "DESTRUCTIVE"]
    semantic = [d for d in diffs if d.level == "SEMANTIC"]
    doc = [d for d in diffs if d.level == "DOC"]

    print(f"sync_check: 发现 {len(diffs)} 处差异")
    print(f"  DESTRUCTIVE: {len(destructive)}")
    print(f"  SEMANTIC: {len(semantic)}")
    print(f"  DOC: {len(doc)}")
    print()

    for level_name, items in [("DESTRUCTIVE", destructive), ("SEMANTIC", semantic), ("DOC", doc)]:
        if items:
            print(f"--- {level_name} ---")
            for d in items:
                print(f"  [{d.category}] {d.path}: {d.message}")
            print()

    if destructive:
        sys.exit(2)
    elif semantic:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
