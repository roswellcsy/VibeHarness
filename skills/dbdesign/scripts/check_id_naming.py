#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ID 命名规范检查工具

检查 PDManer JSON 文件中的 ID 命名是否符合规范

用法:
    python check_id_naming.py <pdma_file> [选项]

选项:
    --fix    尝试自动修复不规范的 ID

示例:
    python check_id_naming.py LibraryManagement.pdma.json
    python check_id_naming.py LibraryManagement.pdma.json --fix
"""

import json
import sys
import re
import argparse
from pathlib import Path
from typing import List, Dict, Any, Tuple, Set


class IDNamingChecker:
    """ID 命名规范检查器"""
    
    # ID 命名规则正则表达式
    PATTERNS = {
        'table': re.compile(r'^Table_[A-Z][A-Z0-9]*_[A-Za-z][A-Za-z0-9]*$'),
        'field': re.compile(r'^Table_[A-Z][A-Z0-9]*_[A-Za-z][A-Za-z0-9]*_[A-Za-z][A-Za-z0-9]*$'),
        'dict': re.compile(r'^Dict_[A-Z][a-zA-Z0-9]*$'),
        'dict_item': re.compile(r'^Dict_[A-Z][a-zA-Z0-9]*_[a-zA-Z0-9_-]+$'),
        'domain': re.compile(r'^domains_[A-Z][a-zA-Z0-9]*$'),
        'data_type': re.compile(r'^dataType_[a-z][a-zA-Z0-9]*$'),
        'data_type_support': re.compile(r'^dataTypeSupports_[A-Z][a-zA-Z0-9#]*$'),
        'ui_hint': re.compile(r'^Input_[A-Z][a-zA-Z0-9]*$'),
    }
    
    # ID 前缀说明
    PREFIX_DESC = {
        'Table_': '表 ID (Table_{模块}_{表名})',
        'Dict_': '字典 ID (Dict_{字典名})',
        'domains_': '数据域 ID (domains_{域名})',
        'dataType_': '数据类型 ID (dataType_{类型})',
        'dataTypeSupports_': '数据类型支持 ID (dataTypeSupports_{数据库})',
        'Input_': 'UI控件 ID (Input_{类型})',
    }
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.data: Dict[str, Any] = {}
        self.issues: List[Tuple[str, str, str]] = []  # (类型, ID, 建议)
        self.all_ids: Set[str] = set()
        
    def load(self) -> bool:
        """加载 JSON 文件"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            return True
        except Exception as e:
            print(f"❌ 文件加载失败: {e}")
            return False
    
    def check(self):
        """执行所有检查"""
        self._check_domains()
        self._check_data_types()
        self._check_dicts()
        self._check_entities()
        self._check_ui_hints()
        self._check_data_type_supports()
        self._check_duplicates()
    
    def _add_issue(self, type_name: str, id_value: str, suggestion: str):
        """添加问题记录"""
        self.issues.append((type_name, id_value, suggestion))
    
    def _check_domains(self):
        """检查数据域 ID"""
        domains = self.data.get('domains', [])
        for domain in domains:
            domain_id = domain.get('id', '')
            self.all_ids.add(domain_id)
            
            if not self.PATTERNS['domain'].match(domain_id):
                self._add_issue(
                    '数据域', 
                    domain_id,
                    f'应为 domains_{{Name}} 格式，如 domains_Id, domains_Code'
                )
    
    def _check_data_types(self):
        """检查数据类型 ID"""
        mappings = self.data.get('dataTypeMapping', {}).get('mappings', [])
        for mapping in mappings:
            type_id = mapping.get('id', '')
            self.all_ids.add(type_id)
            
            if not self.PATTERNS['data_type'].match(type_id):
                self._add_issue(
                    '数据类型',
                    type_id,
                    f'应为 dataType_{{name}} 格式，如 dataType_string, dataType_int'
                )
    
    def _check_dicts(self):
        """检查字典 ID"""
        dicts = self.data.get('dicts', [])
        for dict_item in dicts:
            dict_id = dict_item.get('id', '')
            self.all_ids.add(dict_id)
            
            if not self.PATTERNS['dict'].match(dict_id):
                self._add_issue(
                    '字典',
                    dict_id,
                    f'应为 Dict_{{Name}} 格式，如 Dict_Status, Dict_YesNo'
                )
            
            # 检查字典项
            items = dict_item.get('items', [])
            for item in items:
                item_id = item.get('id', '')
                self.all_ids.add(item_id)
                
                if not self.PATTERNS['dict_item'].match(item_id):
                    expected_prefix = f"{dict_id}_"
                    if not item_id.startswith(expected_prefix):
                        self._add_issue(
                            '字典项',
                            item_id,
                            f'应以 {expected_prefix} 开头，如 {expected_prefix}1, {expected_prefix}Active'
                        )
    
    def _check_entities(self):
        """检查实体表和字段 ID"""
        entities = self.data.get('entities', [])
        for entity in entities:
            entity_id = entity.get('id', '')
            self.all_ids.add(entity_id)
            
            # 检查表 ID
            if not self.PATTERNS['table'].match(entity_id):
                self._add_issue(
                    '实体表',
                    entity_id,
                    f'应为 Table_{{模块}}_{{表名}} 格式，如 Table_LIB_BookInfo, Table_SYS_User'
                )
            
            # 检查字段 ID
            fields = entity.get('fields', [])
            for field in fields:
                field_id = field.get('id', '')
                self.all_ids.add(field_id)
                
                if not self.PATTERNS['field'].match(field_id):
                    expected_prefix = f"{entity_id}_"
                    if not field_id.startswith(expected_prefix):
                        self._add_issue(
                            '字段',
                            field_id,
                            f'应以 {expected_prefix} 开头，如 {expected_prefix}Id, {expected_prefix}Status'
                        )
    
    def _check_ui_hints(self):
        """检查 UI Hint ID"""
        ui_hints = self.data.get('profile', {}).get('uiHint', [])
        for hint in ui_hints:
            hint_id = hint.get('id', '')
            self.all_ids.add(hint_id)
            
            if not self.PATTERNS['ui_hint'].match(hint_id):
                self._add_issue(
                    'UI控件',
                    hint_id,
                    f'应为 Input_{{Type}} 格式，如 Input_TextBox, Input_Select'
                )
    
    def _check_data_type_supports(self):
        """检查数据类型支持 ID"""
        supports = self.data.get('profile', {}).get('dataTypeSupports', [])
        for support in supports:
            support_id = support.get('id', '')
            self.all_ids.add(support_id)
            
            if not self.PATTERNS['data_type_support'].match(support_id):
                self._add_issue(
                    '数据类型支持',
                    support_id,
                    f'应为 dataTypeSupports_{{Database}} 格式，如 dataTypeSupports_MYSQL, dataTypeSupports_SQLServer'
                )
    
    def _check_duplicates(self):
        """检查重复的 ID"""
        seen = set()
        duplicates = set()
        
        for id_value in self.all_ids:
            if id_value in seen:
                duplicates.add(id_value)
            seen.add(id_value)
        
        for dup_id in duplicates:
            self._add_issue('重复ID', dup_id, '此 ID 在文件中出现多次，请确保唯一性')
    
    def print_report(self):
        """打印检查报告"""
        print(f"\n{'='*70}")
        print(f"ID 命名规范检查报告")
        print(f"{'='*70}")
        print(f"文件: {self.file_path}")
        print(f"总 ID 数: {len(self.all_ids)}")
        print(f"{'='*70}\n")
        
        if not self.issues:
            print("✅ 所有 ID 命名符合规范！\n")
            return
        
        # 按类型分组
        issues_by_type: Dict[str, List[Tuple[str, str]]] = {}
        for type_name, id_value, suggestion in self.issues:
            if type_name not in issues_by_type:
                issues_by_type[type_name] = []
            issues_by_type[type_name].append((id_value, suggestion))
        
        # 打印问题
        for type_name in sorted(issues_by_type.keys()):
            issues = issues_by_type[type_name]
            print(f"\n❌ {type_name} ({len(issues)} 项):")
            print("-" * 70)
            for i, (id_value, suggestion) in enumerate(issues, 1):
                print(f"  {i}. ID: {id_value}")
                print(f"     建议: {suggestion}")
        
        print(f"\n{'='*70}")
        print(f"总计: {len(self.issues)} 个问题\n")
    
    def generate_fixed(self, output_path: str):
        """生成修复后的文件（简化版，仅报告问题）"""
        print(f"\n⚠️ 自动修复功能暂未实现")
        print(f"请根据上述报告手动修复 ID 命名问题\n")


def print_id_naming_guide():
    """打印 ID 命名规范指南"""
    guide = """
╔══════════════════════════════════════════════════════════════════════╗
║                     PDManer ID 命名规范指南                          ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  1. 表 ID:        Table_{模块}_{表名}                                ║
║                   示例: Table_LIB_BookInfo, Table_SYS_User           ║
║                                                                      ║
║  2. 字段 ID:      Table_{模块}_{表}_{字段}                           ║
║                   示例: Table_LIB_BookInfo_ISBN                      ║
║                                                                      ║
║  3. 字典 ID:      Dict_{字典名}                                      ║
║                   示例: Dict_Status, Dict_YesNo                      ║
║                                                                      ║
║  4. 字典项 ID:    Dict_{字典}_{值}                                   ║
║                   示例: Dict_Status_1, Dict_YesNo_0                  ║
║                                                                      ║
║  5. 数据域 ID:    domains_{域名}                                     ║
║                   示例: domains_Id, domains_Code                     ║
║                                                                      ║
║  6. 数据类型 ID:  dataType_{类型}                                    ║
║                   示例: dataType_string, dataType_int                ║
║                                                                      ║
║  7. UI控件 ID:    Input_{类型}                                       ║
║                   示例: Input_TextBox, Input_Select                  ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""
    print(guide)


def main():
    parser = argparse.ArgumentParser(
        description='检查 PDManer JSON 文件的 ID 命名规范',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument('file', help='PDManer JSON 文件路径')
    parser.add_argument('--fix', action='store_true', help='尝试自动修复')
    parser.add_argument('--guide', action='store_true', help='显示 ID 命名规范指南')
    
    args = parser.parse_args()
    
    if args.guide:
        print_id_naming_guide()
        return
    
    checker = IDNamingChecker(args.file)
    
    if not checker.load():
        sys.exit(1)
    
    checker.check()
    checker.print_report()
    
    if args.fix and checker.issues:
        checker.generate_fixed(args.file)
    
    sys.exit(0 if not checker.issues else 1)


if __name__ == '__main__':
    main()
