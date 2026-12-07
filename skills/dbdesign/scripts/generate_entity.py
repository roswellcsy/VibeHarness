#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实体表模板生成工具

根据参数生成符合规范的 PDManer 实体表 JSON 结构

用法:
    python generate_entity.py <模块> <表名> <表注释> [选项]

选项:
    --business-key <字段名>  使用业务主键（如 ISBN, CategoryCode）
    --auto-increment         使用自增 ID 主键（默认）
    --fields <文件>          从 JSON 文件加载字段定义

示例:
    # 生成自增 ID 主键的表
    python generate_entity.py LIB BookInfo "图书信息"
    
    # 生成业务主键的表
    python generate_entity.py LIB BookInfo "图书信息" --business-key ISBN
    
    # 从字段定义文件生成
    python generate_entity.py LIB Order "订单" --fields order_fields.json
"""

import json
import sys
import uuid
import argparse
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


# 审计字段模板（固定 UUID）
AUDIT_FIELDS = [
    {
        "defKey": "CreatedBy",
        "defName": "创建人",
        "comment": "",
        "domain": "domains_Code",
        "type": "varchar",
        "len": "50",
        "scale": "",
        "primaryKey": False,
        "notNull": False,
        "autoIncrement": False,
        "defaultValue": "",
        "hideInGraph": True,
        "refDict": None,
        "uiHint": None,
        "baseType": "dataType_string"
    },
    {
        "defKey": "CreatedDate",
        "defName": "创建时间",
        "comment": "",
        "domain": "domains_DateTime",
        "type": "datetime",
        "len": "",
        "scale": "",
        "primaryKey": False,
        "notNull": True,
        "autoIncrement": False,
        "defaultValue": "getdate()",
        "hideInGraph": True,
        "refDict": None,
        "uiHint": None,
        "baseType": "dataType_date"
    },
    {
        "defKey": "UpdatedBy",
        "defName": "更新人",
        "comment": "",
        "domain": "domains_Code",
        "type": "varchar",
        "len": "50",
        "scale": "",
        "primaryKey": False,
        "notNull": False,
        "autoIncrement": False,
        "defaultValue": "",
        "hideInGraph": True,
        "refDict": None,
        "uiHint": None,
        "baseType": "dataType_string"
    },
    {
        "defKey": "UpdatedDate",
        "defName": "更新时间",
        "comment": "",
        "domain": "domains_DateTime",
        "type": "datetime",
        "len": "",
        "scale": "",
        "primaryKey": False,
        "notNull": True,
        "autoIncrement": False,
        "defaultValue": "getdate()",
        "hideInGraph": True,
        "refDict": None,
        "uiHint": None,
        "baseType": "dataType_date"
    }
]

# 标准表头配置
STANDARD_HEADERS = [
    {"refKey": "hideInGraph", "hideInGraph": True},
    {"refKey": "defKey", "freeze": True, "hideInGraph": False},
    {"refKey": "defName", "freeze": True, "hideInGraph": False},
    {"refKey": "comment", "freeze": False, "hideInGraph": False},
    {"refKey": "domain", "freeze": False, "hideInGraph": False},
    {"refKey": "notNull", "freeze": False, "hideInGraph": True},
    {"refKey": "defaultValue", "freeze": False, "hideInGraph": True},
    {"refKey": "refDict", "freeze": False, "hideInGraph": True},
    {"refKey": "primaryKey", "freeze": False, "hideInGraph": True},
    {"refKey": "autoIncrement", "freeze": False, "hideInGraph": True},
    {"refKey": "type", "freeze": False, "hideInGraph": True},
    {"refKey": "len", "freeze": False, "hideInGraph": True},
    {"refKey": "scale", "freeze": False, "hideInGraph": True},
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
    {"refKey": "attr9", "freeze": False, "hideInGraph": True}
]


def generate_id() -> str:
    """生成 UUID"""
    return str(uuid.uuid4()).upper()


def create_auto_increment_pk(entity_id: str) -> Dict[str, Any]:
    """创建自增 ID 主键字段"""
    return {
        "defKey": "Id",
        "defName": "ID",
        "comment": "主键，自增ID",
        "domain": "domains_Id",
        "type": "bigint",
        "len": "",
        "scale": "",
        "primaryKey": True,
        "notNull": True,
        "autoIncrement": True,
        "defaultValue": "",
        "hideInGraph": False,
        "refDict": None,
        "attr1": "",
        "attr2": "",
        "attr3": "",
        "attr4": "",
        "attr5": "",
        "attr6": "",
        "attr7": "",
        "attr8": "",
        "attr9": "",
        "extProps": {},
        "baseType": "dataType_long",
        "uiHint": None
    }


def create_business_pk(field_name: str, comment: str = "") -> Dict[str, Any]:
    """创建业务主键字段"""
    return {
        "defKey": field_name,
        "defName": field_name,
        "comment": comment or f"主键，{field_name}",
        "domain": "domains_Code",
        "type": "varchar",
        "len": "50",
        "scale": "",
        "primaryKey": True,
        "notNull": True,
        "autoIncrement": False,
        "defaultValue": "",
        "hideInGraph": False,
        "refDict": None,
        "attr1": "",
        "attr2": "",
        "attr3": "",
        "attr4": "",
        "attr5": "",
        "attr6": "",
        "attr7": "",
        "attr8": "",
        "attr9": "",
        "extProps": {},
        "baseType": "dataType_string",
        "uiHint": "Input_TextBox"
    }


def create_status_field() -> Dict[str, Any]:
    """创建状态字段"""
    return {
        "defKey": "Status",
        "defName": "状态",
        "comment": "",
        "domain": "domains_Status",
        "type": "smallint",
        "len": "",
        "scale": "",
        "primaryKey": False,
        "notNull": True,
        "autoIncrement": False,
        "defaultValue": "1",
        "hideInGraph": False,
        "refDict": "Dict_Status",
        "attr1": "",
        "attr2": "",
        "attr3": "",
        "attr4": "",
        "attr5": "",
        "attr6": "",
        "attr7": "",
        "attr8": "",
        "attr9": "",
        "extProps": {},
        "baseType": "dataType_smallInt",
        "uiHint": None
    }


def generate_entity(module: str, table_name: str, comment: str, 
                   business_key: Optional[str] = None,
                   custom_fields: Optional[List[Dict]] = None) -> Dict[str, Any]:
    """生成实体表结构"""
    
    entity_id = f"Table_{module}_{table_name}"
    
    # 构建字段列表
    fields = []
    
    # 添加主键
    if business_key:
        pk = create_business_pk(business_key, f"主键，{business_key}")
    else:
        pk = create_auto_increment_pk(entity_id)
    
    pk["id"] = f"{entity_id}_{pk['defKey']}"
    fields.append(pk)
    
    # 添加自定义字段
    if custom_fields:
        for field in custom_fields:
            field["id"] = f"{entity_id}_{field['defKey']}"
            # 确保所有必需属性存在
            for i in range(1, 10):
                key = f"attr{i}"
                if key not in field:
                    field[key] = ""
            if "extProps" not in field:
                field["extProps"] = {}
            fields.append(field)
    
    # 添加状态字段
    status_field = create_status_field()
    status_field["id"] = f"{entity_id}_Status"
    fields.append(status_field)
    
    # 添加审计字段
    for audit in AUDIT_FIELDS:
        audit_copy = audit.copy()
        audit_copy["id"] = f"{entity_id}_{audit_copy['defKey']}"
        fields.append(audit_copy)
    
    # 构建实体结构
    entity = {
        "id": entity_id,
        "defKey": f"{module}_{table_name}",
        "defName": comment,
        "comment": comment,
        "properties": {},
        "fields": fields,
        "indexes": [],
        "headers": STANDARD_HEADERS,
        "correlations": [],
        "type": "P",
        "sysProps": {
            "nameTemplate": "{defKey}[{defName}]"
        },
        "notes": {}
    }
    
    return entity


def main():
    parser = argparse.ArgumentParser(
        description='生成 PDManer 实体表模板',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument('module', help='模块代码（如 LIB, BPM, SYS）')
    parser.add_argument('table_name', help='表名（如 BookInfo, User）')
    parser.add_argument('comment', help='表注释')
    parser.add_argument('--business-key', help='业务主键字段名（如 ISBN, CategoryCode）')
    parser.add_argument('--fields', help='字段定义 JSON 文件路径')
    parser.add_argument('-o', '--output', help='输出文件路径（默认输出到控制台）')
    
    args = parser.parse_args()
    
    # 加载自定义字段
    custom_fields = None
    if args.fields:
        with open(args.fields, 'r', encoding='utf-8') as f:
            custom_fields = json.load(f)
    
    # 生成实体
    entity = generate_entity(
        module=args.module.upper(),
        table_name=args.table_name,
        comment=args.comment,
        business_key=args.business_key,
        custom_fields=custom_fields
    )
    
    # 输出结果
    output_json = json.dumps(entity, ensure_ascii=False, indent=2)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output_json)
        print(f"✅ 实体表模板已生成: {args.output}")
    else:
        print(output_json)


if __name__ == '__main__':
    main()
