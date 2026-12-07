#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDManer JSON 格式验证工具

验证 PDManer 设计文件是否符合 dbdesign skill 规范

用法:
    python validate_pdma.py <pdma_file>

示例:
    python validate_pdma.py LibraryManagement.pdma.json
"""

import json
import sys
import re
from pathlib import Path
from typing import List, Dict, Any, Tuple


class PDManerValidator:
    """PDManer JSON 验证器"""
    
    # 标准数据域列表
    STANDARD_DOMAINS = {
        "domains_Id", "domains_ApplyNo", "domains_Code", "domains_LongCode",
        "domains_LinkUrl", "domains_JsonData", "domains_Title", "domains_ShortTitle",
        "domains_LongTitle", "domains_DescText", "domains_Status", "domains_BitStatus",
        "domains_Boolean", "domains_Int", "domains_Count", "domains_Amount",
        "domains_Percent", "domains_Double", "domains_Money", "domains_LongMoney",
        "domains_DateTime"
    }
    
    # 标准基础类型
    STANDARD_BASE_TYPES = {
        "dataType_string", "dataType_chsString", "dataType_double", "dataType_int",
        "dataType_smallInt", "dataType_long", "dataType_date", "dataType_bit",
        "dataType_largeText", "dataType_Json"
    }
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self.data: Dict[str, Any] = {}
        self.errors: List[str] = []
        self.warnings: List[str] = []
        
    def load(self) -> bool:
        """加载 JSON 文件"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            return True
        except json.JSONDecodeError as e:
            self.errors.append(f"JSON 解析错误: {e}")
            return False
        except Exception as e:
            self.errors.append(f"文件读取错误: {e}")
            return False
    
    def validate(self) -> bool:
        """执行所有验证"""
        if not self.data:
            return False
            
        self._validate_basic_structure()
        self._validate_domains()
        self._validate_entities()
        self._validate_dicts()
        self._validate_relations()
        
        return len(self.errors) == 0
    
    def _validate_basic_structure(self):
        """验证基本结构"""
        required_fields = ['name', 'version', 'entities', 'dicts', 'domains']
        for field in required_fields:
            if field not in self.data:
                self.errors.append(f"缺少必需字段: {field}")
    
    def _validate_domains(self):
        """验证数据域定义"""
        domains = self.data.get('domains', [])
        domain_ids = set()
        
        for domain in domains:
            domain_id = domain.get('id', '')
            if domain_id in domain_ids:
                self.errors.append(f"数据域 ID 重复: {domain_id}")
            domain_ids.add(domain_id)
            
            # 检查是否为标准数据域
            if domain_id not in self.STANDARD_DOMAINS:
                self.warnings.append(f"非标准数据域: {domain_id}")
    
    def _validate_entities(self):
        """验证实体表定义"""
        entities = self.data.get('entities', [])
        entity_ids = set()
        
        for entity in entities:
            entity_id = entity.get('id', '')
            if entity_id in entity_ids:
                self.errors.append(f"实体表 ID 重复: {entity_id}")
            entity_ids.add(entity_id)
            
            # 验证表 ID 命名规范
            if not re.match(r'^Table_[A-Z]+_[A-Za-z]+$', entity_id):
                self.warnings.append(f"表 ID 命名不规范: {entity_id} (应为 Table_{{模块}}_{{表名}})")
            
            # 验证字段
            self._validate_entity_fields(entity, entity_id)
    
    def _validate_entity_fields(self, entity: Dict, entity_id: str):
        """验证实体字段"""
        fields = entity.get('fields', [])
        field_ids = set()
        has_primary_key = False
        
        # 检查审计字段
        audit_fields = {'CreatedBy', 'CreatedDate', 'UpdatedBy', 'UpdatedDate'}
        field_names = {f.get('defKey', '') for f in fields}
        missing_audit = audit_fields - field_names
        if missing_audit:
            self.warnings.append(f"{entity_id} 缺少审计字段: {', '.join(missing_audit)}")
        
        for field in fields:
            field_id = field.get('id', '')
            if field_id in field_ids:
                self.errors.append(f"字段 ID 重复: {field_id}")
            field_ids.add(field_id)
            
            # 验证字段 ID 命名
            expected_prefix = f"{entity_id}_"
            if not field_id.startswith(expected_prefix):
                self.warnings.append(f"字段 ID 命名不规范: {field_id} (应以 {expected_prefix} 开头)")
            
            # 验证数据域
            domain = field.get('domain', '')
            if domain and domain not in self.STANDARD_DOMAINS:
                if not domain.startswith('domains_'):
                    self.errors.append(f"{field_id}: 无效的数据域 {domain}")
            
            # 验证基础类型
            base_type = field.get('baseType', '')
            if base_type and base_type not in self.STANDARD_BASE_TYPES:
                if not base_type.startswith('dataType_'):
                    self.errors.append(f"{field_id}: 无效的基础类型 {base_type}")
            
            # 验证 type 字段
            field_type = field.get('type', '')
            if field_type == '':
                self.errors.append(f"{field_id}: type 不能为空字符串")
            
            # 验证 refDict
            ref_dict = field.get('refDict')
            if ref_dict == '':
                self.errors.append(f"{field_id}: refDict 应为 null 而非空字符串")
            
            # 验证 uiHint
            ui_hint = field.get('uiHint')
            if ui_hint == '':
                self.errors.append(f"{field_id}: uiHint 应为 null 而非空字符串")
            
            # 检查主键
            if field.get('primaryKey', False):
                has_primary_key = True
                if not field.get('notNull', False):
                    self.warnings.append(f"{field_id}: 主键应设置 notNull=true")
            
            # 验证 notNull 和 defaultValue
            not_null = field.get('notNull', False)
            default_value = field.get('defaultValue', '')
            
            if field_type in ('int', 'bigint', 'decimal', 'smallint'):
                if not not_null:
                    self.warnings.append(f"{field_id}: 数字字段建议设置 notNull=true")
                if default_value == '' and not field.get('autoIncrement', False):
                    self.warnings.append(f"{field_id}: 数字字段建议设置 defaultValue")
            elif field_type in ('varchar', 'text'):
                if not_null:
                    self.warnings.append(f"{field_id}: 字符串字段建议设置 notNull=false")
        
        if not has_primary_key:
            self.errors.append(f"{entity_id}: 缺少主键字段")
    
    def _validate_dicts(self):
        """验证数据字典"""
        dicts = self.data.get('dicts', [])
        dict_ids = set()
        
        # 检查必需字典
        required_dicts = {'Status', 'YesNo'}
        existing_dicts = {d.get('defKey', '') for d in dicts}
        missing = required_dicts - existing_dicts
        if missing:
            self.warnings.append(f"缺少推荐字典: {', '.join(missing)}")
        
        for dict_item in dicts:
            dict_id = dict_item.get('id', '')
            if dict_id in dict_ids:
                self.errors.append(f"字典 ID 重复: {dict_id}")
            dict_ids.add(dict_id)
            
            # 验证字典 ID 命名
            if not re.match(r'^Dict_[A-Za-z]+$', dict_id):
                self.warnings.append(f"字典 ID 命名不规范: {dict_id} (应为 Dict_{{字典名}})")
            
            # 验证字典项
            items = dict_item.get('items', [])
            item_ids = set()
            for item in items:
                item_id = item.get('id', '')
                if item_id in item_ids:
                    self.errors.append(f"字典项 ID 重复: {item_id}")
                item_ids.add(item_id)
                
                # 验证字典项 ID 命名
                expected_prefix = f"{dict_id}_"
                if not item_id.startswith(expected_prefix):
                    self.warnings.append(f"字典项 ID 命名不规范: {item_id} (应以 {expected_prefix} 开头)")
    
    def _validate_relations(self):
        """验证关系定义（应为空）"""
        relations = self.data.get('relations', [])
        if relations:
            self.warnings.append(f"定义了 {len(relations)} 个物理外键关系（本规范建议不使用物理外键）")
    
    def print_report(self):
        """打印验证报告"""
        print(f"\n{'='*60}")
        print(f"PDManer JSON 验证报告")
        print(f"{'='*60}")
        print(f"文件: {self.file_path}")
        print(f"{'='*60}\n")
        
        if self.errors:
            print(f"❌ 错误 ({len(self.errors)} 项):")
            for i, error in enumerate(self.errors, 1):
                print(f"  {i}. {error}")
            print()
        
        if self.warnings:
            print(f"⚠️  警告 ({len(self.warnings)} 项):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"  {i}. {warning}")
            print()
        
        if not self.errors and not self.warnings:
            print("✅ 验证通过！未发现错误或警告。\n")
        elif not self.errors:
            print("✅ 验证通过，但存在警告。\n")
        else:
            print("❌ 验证失败，请修复错误后重试。\n")
        
        print(f"{'='*60}\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    file_path = sys.argv[1]
    validator = PDManerValidator(file_path)
    
    if not validator.load():
        validator.print_report()
        sys.exit(1)
    
    validator.validate()
    validator.print_report()
    
    sys.exit(0 if len(validator.errors) == 0 else 1)


if __name__ == '__main__':
    main()
