---
name: dbdesign
description: 全局数据库设计规范（VibeHarness 公开版） - 基于 PDManer（元数建模）的数据库设计标准，包含 21 个标准数据域、严格 ID 命名规则（Table_{模块}_{表名}/Dict_{字典名}）、业务主键设计规范（Code vs 自增ID）、无物理外键原则、审计字段规范，以及 MD ↔ PDManer 双向同步脚本。当需要进行数据库设计、创建 PDManer JSON 文件时使用此 skill。
---

# PDManer 数据库设计规范

基于 PDManer（元数建模）的数据库设计标准与规范。

---

## 一、快速开始

### 1.1 Skill 文件结构

```
skills/dbdesign/
├── SKILL.json                    # 技能元数据
├── SKILL.md                      # 技能主文档（本文件）
├── scripts/                      # Python 工具脚本
│   ├── validate_pdma.py          # 验证 PDManer JSON 格式
│   ├── generate_entity.py        # 生成实体表模板
│   ├── check_id_naming.py        # 检查 ID 命名规范
│   ├── dbdesign_core.py          # MD ↔ PDManer 共用解析/渲染
│   ├── md2pdma.py                # Markdown → PDManer JSON（merge）
│   ├── pdma2md.py                # PDManer JSON → Markdown
│   └── sync_check.py             # MD / JSON 一致性检查
├── fixtures/                     # 最小示例（DemoTicket 场馆门票）
│   ├── TKT_Venue.md              # 场馆表示例
│   └── dicts.md                  # 字典示例
└── references/
    ├── pdmaner-guid.md           # PDManer JSON 结构详细规范
    ├── data-domains.md           # 21个标准数据域定义
    ├── sync-mapping.md           # 双向同步属性映射
    └── json/                     # JSON 配置模板
        ├── dataType.json         # 数据域 + 数据类型映射
        ├── dicts.json            # 标准字典（Status/YesNo/InputType）
        ├── header.json           # 表头配置
        ├── profile.json          # 项目配置（含审计字段）
        ├── pdmaner-template.json # 完整文件模板
        └── pdmaner-uuid-map.json # 标准 UUID 映射表
```

### 1.2 工具脚本使用

#### validate_pdma.py - 验证 JSON 格式

验证 PDManer 设计文件是否符合规范：

```bash
python scripts/validate_pdma.py LibraryManagement.pdma.json
```

检查项包括：
- JSON 格式正确性
- 数据域是否为标准 21 个
- 实体表 ID 命名规范
- 字段定义完整性（type, refDict, uiHint）
- 审计字段完整性
- 字典定义规范
- 外键关系（警告）

#### generate_entity.py - 生成实体表模板

快速生成符合规范的实体表结构：

```bash
# 生成自增 ID 主键的表
python scripts/generate_entity.py LIB BookInfo "图书信息"

# 生成业务主键的表
python scripts/generate_entity.py LIB BookInfo "图书信息" --business-key ISBN

# 输出到文件
python scripts/generate_entity.py LIB BookInfo "图书信息" -o book_entity.json
```

#### check_id_naming.py - 检查 ID 命名规范

检查并报告所有 ID 命名问题：

```bash
# 检查 ID 命名
python scripts/check_id_naming.py LibraryManagement.pdma.json

# 显示 ID 命名规范指南
python scripts/check_id_naming.py --guide
```

### 1.2 设计流程

```
1. 加载配置模板 → 2. 定义项目信息 → 3. 添加默认字典 
→ 4. 设计数据表 → 5. 输出 pdma.json
```

---

## 二、PDManer 文件结构

### 2.1 完整文件结构

```json
{
  "name": "项目名称",
  "describe": "项目描述",
  "avatar": "",
  "version": "4.9.4",
  "createdTime": "2026-01-01 00:00:00",
  "updatedTime": "2026-01-01 00:00:00",
  "dbConns": [],
  "profile": { ... },           // 固定：从 profile.json 加载
  "entities": [],               // 可编辑：数据表定义
  "views": [],                  // 可编辑：视图定义
  "dicts": [],                  // 可编辑：数据字典
  "viewGroups": [],             // 可编辑：视图分组
  "domains": [ ... ],           // 固定：从 dataType.json 加载
  "dataTypeMapping": { ... },   // 固定：从 dataType.json 加载
  "graphCanvas": { ... },       // 固定：标准画布配置
  "relations": []               // 可编辑：表关系
}
```

### 2.2 可编辑 vs 固定部分

| 部分 | 类型 | 说明 |
|------|------|------|
| name, describe, version, createdTime, updatedTime | 可编辑 | 项目基本信息 |
| entities, views, dicts, viewGroups, relations | 可编辑 | 用户设计内容 |
| profile, domains, dataTypeMapping, graphCanvas | **固定** | 从 JSON 模板加载 |

---

## 三、ID 命名规范（关键）

### 3.1 ID 格式规则

所有 ID 必须遵循 `{前缀}_{模块}_{标识}` 格式：

| 类型 | ID 格式 | 示例 |
|------|---------|------|
| 表 ID | `Table_{模块}_{表名}` | `Table_LIB_BookInfo` |
| 字段 ID | `Table_{模块}_{表}_{字段}` | `Table_LIB_BookInfo_BookId` |
| 字典 ID | `Dict_{字典名}` | `Dict_Status` |
| 字典项 ID | `Dict_{字典}_{值}` | `Dict_Status_1` |
| 数据域 ID | `domains_{域名}` | `domains_Id` |
| 数据域支持 ID | `dataTypeSupports_{类型}` | `dataTypeSupports_MYSQL` |
| UI控件 ID | `Input_{类型}` | `Input_TextBox` |
| 数据类型 ID | `dataType_{类型}` | `dataType_string` |

### 3.2 生成示例

```json
// 表定义
{
  "id": "Table_LIB_BookInfo",
  "defKey": "LIB_BookInfo",
  "defName": "图书信息"
}

// 字段定义 - 主键
{
  "defKey": "BookId",
  "defName": "图书ID",
  "domain": "domains_Id",
  "primaryKey": true,
  "autoIncrement": true,
  "id": "Table_LIB_BookInfo_BookId",
  "baseType": "dataType_long"
}

// 字段定义 - 状态（引用字典）
{
  "defKey": "Status",
  "defName": "状态",
  "domain": "domains_Status",
  "defaultValue": "1",
  "refDict": "Dict_Status",
  "id": "Table_LIB_BookInfo_Status",
  "baseType": "dataType_smallInt"
}
```

---

## 四、21个标准数据域

### 4.1 数据域列表（禁止自定义）

**所有项目必须复用这21个标准数据域，严禁创建新的 domain 定义！**

| 数据域 | 数据域ID | 基础类型 | 长度 | 精度 | 说明 |
|--------|----------|----------|------|------|------|
| Id | `domains_Id` | dataType_long | - | - | 自增主键 |
| ApplyNo | `domains_ApplyNo` | dataType_string | 100 | - | 申请号/单号/配置 |
| Code | `domains_Code` | dataType_string | 50 | - | 短编码 |
| LongCode | `domains_LongCode` | dataType_string | 200 | - | 长编码 |
| LinkUrl | `domains_LinkUrl` | dataType_string | 500 | - | URL链接 |
| JsonData | `domains_JsonData` | dataType_Json | - | - | JSON数据 |
| Title | `domains_Title` | dataType_chsString | 200 | - | 标题/名称 |
| ShortTitle | `domains_ShortTitle` | dataType_chsString | 50 | - | 简称 |
| LongTitle | `domains_LongTitle` | dataType_chsString | 500 | - | 长标题/名称 |
| DescText | `domains_DescText` | dataType_largeText | - | - | 描述/富文本/内容 |
| Status | `domains_Status` | dataType_smallInt | - | - | 状态（配合Dict_Status） |
| BitStatus | `domains_BitStatus` | dataType_int | - | - | 位状态 |
| Boolean | `domains_Boolean` | dataType_bit | - | - | 是否 |
| Int | `domains_Int` | dataType_int | - | - | 整数 |
| Count | `domains_Count` | dataType_long | - | - | 计数 |
| Amount | `domains_Amount` | dataType_double | 10 | 2 | 数值 |
| Percent | `domains_Percent` | dataType_double | 5 | 2 | 百分比 |
| Double | `domains_Double` | dataType_double | 8 | 4 | 排序 |
| Money | `domains_Money` | dataType_double | 10 | 2 | 金额 |
| LongMoney | `domains_LongMoney` | dataType_double | 18 | 2 | 大金额 |
| DateTime | `domains_DateTime` | dataType_date | - | - | 日期时间 |

### 4.2 字段属性要求

每个字段必须同时包含：
- `domain`: 数据域ID（如 `domains_Title`）
- `baseType`: 基础类型ID（如 `dataType_chsString`）

```json
{
  "defKey": "BookName",
  "defName": "图书名称",
  "domain": "domains_Title",           // 数据域
  "baseType": "dataType_chsString",    // 基础类型
  "notNull": true,
  "id": "Table_LIB_BookInfo_BookName"
}
```

---

## 五、数据字典

### 5.1 默认字典（每个项目必须包含）

每个项目必须包含以下两个默认字典：

#### Status（状态）

```json
{
  "defKey": "Status",
  "defName": "状态",
  "id": "Dict_Status",
  "items": [
    {"defKey": "1", "defName": "可用", "id": "Dict_Status_1"},
    {"defKey": "0", "defName": "不可用", "id": "Dict_Status_0"},
    {"defKey": "-100", "defName": "已删除", "id": "Dict_Status_-100"}
  ]
}
```

| 值 | 名称 | 说明 |
|----|------|------|
| 1 | 可用 | 正常可用状态 |
| 0 | 不可用 | 禁用/草稿状态 |
| -100 | 已删除 | 逻辑删除状态 |

#### YesNo（是否）

```json
{
  "defKey": "YesNo",
  "defName": "是否",
  "id": "Dict_YesNo",
  "items": [
    {"defKey": "1", "defName": "是", "id": "Dict_YesNo_1"},
    {"defKey": "0", "defName": "否", "id": "Dict_YesNo_0"}
  ]
}
```

### 5.2 业务自定义字典

**根据业务系统设计需要，可以添加自定义数据字典。**

自定义字典命名规范：
- **字典 ID**: `Dict_{字典名}`（如 `Dict_OrderStatus`）
- **字典项 ID**: `Dict_{字典名}_{值}`（如 `Dict_OrderStatus_10`）

#### 自定义字典示例

```json
{
  "defKey": "OrderStatus",
  "defName": "订单状态",
  "id": "Dict_OrderStatus",
  "items": [
    {"defKey": "10", "defName": "待支付", "id": "Dict_OrderStatus_10"},
    {"defKey": "20", "defName": "已支付", "id": "Dict_OrderStatus_20"},
    {"defKey": "30", "defName": "已发货", "id": "Dict_OrderStatus_30"},
    {"defKey": "40", "defName": "已完成", "id": "Dict_OrderStatus_40"}
  ]
}
```

### 5.3 dicts 数组结构

**重要：dicts 是直接数组 `[]`，不是嵌套对象 `{"dicts": []}`**

```json
{
  "dicts": [
    { /* Status 字典 */ },
    { /* YesNo 字典 */ },
    { /* 项目特有字典 */ }
  ]
}
```

---

## 六、子表 JSON 存储设计模式

### 6.1 适用场景

当子表数据满足以下条件时，**可将子表以 JSON 数组格式存储在主表字段中**，而不创建实体子表：

- 子表字段**不涉及搜索/查询条件**
- 子表数据**随主表一起加载/保存**
- 子表数据量**相对较小**
- 子表**不需要独立维护**

### 6.2 设计方式

#### 方式一：仅定义逻辑子表对象（推荐）

在 `logicEntities` 中定义子表结构，主表字段使用 `domains_JsonData` 存储：

```json
// 主表字段 - 存储子表 JSON 数据
{
  "defKey": "OrderItems",
  "defName": "订单明细",
  "domain": "domains_JsonData",
  "comment": "订单明细列表 JSON 数组",
  "id": "Table_OMS_Order_OrderItems",
  "baseType": "dataType_Json"
}
```

```json
// logicEntities 中定义逻辑子表结构（不生成实体表）
{
  "id": "Logic_OrderItem",
  "defKey": "OrderItem",
  "defName": "订单明细项",
  "fields": [
    {
      "defKey": "ProductId",
      "defName": "商品ID",
      "domain": "domains_Id",
      "id": "Logic_OrderItem_ProductId",
      "baseType": "dataType_long"
    },
    {
      "defKey": "ProductName",
      "defName": "商品名称",
      "domain": "domains_Title",
      "id": "Logic_OrderItem_ProductName",
      "baseType": "dataType_chsString"
    },
    {
      "defKey": "Quantity",
      "defName": "数量",
      "domain": "domains_Count",
      "id": "Logic_OrderItem_Quantity",
      "baseType": "dataType_int"
    },
    {
      "defKey": "Price",
      "defName": "单价",
      "domain": "domains_Money",
      "id": "Logic_OrderItem_Price",
      "baseType": "dataType_decimal"
    }
  ]
}
```

#### 方式二：使用标准字段模板

在 `standardFields` 中定义可复用的子表字段模板：

```json
{
  "id": "Standard_OrderItem",
  "defKey": "OrderItem",
  "defName": "订单明细",
  "fields": [
    { /* 子表字段定义 */ }
  ]
}
```

### 6.3 存储格式示例

```json
// OrderItems 字段存储的 JSON 数据
[
  {
    "ProductId": 1001,
    "ProductName": "iPhone 15",
    "Quantity": 2,
    "Price": 5999.00
  },
  {
    "ProductId": 1002,
    "ProductName": "AirPods Pro",
    "Quantity": 1,
    "Price": 1899.00
  }
]
```

### 6.4 决策指南

| 场景 | 推荐方案 | 说明 |
|------|----------|------|
| 子表需要独立查询 | **创建实体子表** | 有独立搜索条件 |
| 子表需要分页加载 | **创建实体子表** | 数据量大 |
| 子表数据量小且固定 | **JSON 存储** | 配置项、标签等 |
| 子表随主表一起操作 | **JSON 存储** | 简化事务处理 |
| 子表需要历史版本 | **创建实体子表** | 需要审计追踪 |

---

## 七、审计字段（每个表必须包含）

### 6.1 四个标准审计字段

通过 `profile.default.entityInitFields` 定义，自动添加到每个表：

| 字段 | 数据域 | 必填 | 默认值 | 隐藏 |
|------|--------|------|--------|------|
| CreatedBy | domains_Code | - | - | ✓ |
| CreatedDate | domains_DateTime | ✓ | getdate() | ✓ |
| UpdatedBy | domains_Code | - | - | ✓ |
| UpdatedDate | domains_DateTime | ✓ | getdate() | ✓ |

### 6.2 entityInitFields 模板

```json
"entityInitFields": [
  {
    "defKey": "CreatedBy",
    "defName": "创建人",
    "domain": "domains_Code",
    "hideInGraph": true,
    "id": "entityInitField_CreatedBy",
    "baseType": "dataType_chsString"
  },
  {
    "defKey": "CreatedDate",
    "defName": "创建时间",
    "domain": "domains_DateTime",
    "notNull": true,
    "defaultValue": "getdate()",
    "hideInGraph": true,
    "id": "entityInitField_CreatedDate",
    "baseType": "dataType_date"
  },
  {
    "defKey": "UpdatedBy",
    "defName": "更新人",
    "domain": "domains_Code",
    "hideInGraph": true,
    "id": "entityInitField_UpdatedBy",
    "baseType": "dataType_chsString"
  },
  {
    "defKey": "UpdatedDate",
    "defName": "更新时间",
    "domain": "domains_DateTime",
    "notNull": true,
    "defaultValue": "getdate()",
    "hideInGraph": true,
    "id": "entityInitField_UpdatedDate",
    "baseType": "dataType_date"
  }
]
```

**重要**：所有 `domain` 必须使用 **命名格式**（如 `domains_Code`、`domains_DateTime`），从预定义的 21 个标准数据域中选择，禁止随意使用 UUID。

---

## 八、实体（表）设计规范

### 8.1 表命名规范

- **格式**: `{模块}_{表名}`
- **示例**: `LIB_BookInfo`, `BPM_ProcessConfig`, `SYS_User`
- **模块前缀**: 
  - `LIB` - 图书/借阅
  - `BPM` - 业务流程
  - `SYS` - 系统管理
  - `OMS` - 订单管理
  - `CMS` - 内容管理

### 8.2 主键设计规范

#### 业务主键（Code）vs 自增 ID

| 场景 | 主键类型 | 示例 | 说明 |
|------|----------|------|------|
| **会被其他表引用的实体** | 业务编码（Code） | `ISBN`、`CategoryCode`、`ReaderCode` | 避免迁移时ID冲突 |
| **不会被引用的关联表** | 自增 ID | `RecordId` | 仅满足设计规则要求 |
| **多对多关联表** | 自增 ID | `Id` | 关联字段用 Code，主键用自增 ID |

#### 具体规则

1. **有业务意义的编码作为主键**：
   - 图书表：主键是 `ISBN`，不是自增 ID
   - 分类表：主键是 `CategoryCode`（如 "TP3"），不是自增 ID
   - 读者表：主键是 `ReaderCode`，不是自增 ID

2. **关联字段使用 Code 而非 ID**：
   ```json
   // 图书表关联分类
   {
     "defKey": "CategoryCode",
     "domain": "domains_Code",
     "refDict": null
   }
   ```

3. **记录表/日志表使用自增 ID**：
   - 借还记录表：主键是自增 `RecordId`
   - 关联字段：`ISBN`（图书）、`ReaderCode`（读者）

### 8.3 外键规范（禁止使用）

**本规范禁止在数据库层面使用外键约束（Foreign Key）。**

#### 原因

1. **性能考虑**：外键约束会增加写操作开销，高并发场景下成为瓶颈
2. **灵活性**：应用层控制关联关系，便于分库分表和数据迁移
3. **维护性**：避免级联删除/更新带来的意外数据丢失
4. **分布式**：微服务架构下，数据可能分布在不同服务/数据库

#### 替代方案

| 外键功能 | 替代实现 | 说明 |
|----------|----------|------|
| 关联查询 | **业务字段关联** | 使用 `ISBN`、`ReaderCode` 等业务字段做逻辑关联 |
| 数据一致性 | **应用层校验** | 在业务代码中校验关联数据存在性 |
| 级联删除 | **软删除标记** | 使用 `Status` 字段标记删除状态 |
| 关联完整性 | **定时对账** | 通过定时任务检查数据一致性 |

#### 关联字段设计示例

```json
// 图书表 - 关联分类（无物理外键）
{
  "defKey": "CategoryCode",
  "defName": "分类编码",
  "domain": "domains_Code",
  "comment": "关联图书分类（逻辑关联，无外键约束）",
  "refDict": null
}

// 借还记录表 - 关联图书和读者（无物理外键）
{
  "defKey": "ISBN",
  "defName": "ISBN编号",
  "domain": "domains_Code",
  "comment": "关联图书（逻辑关联，无外键约束）"
},
{
  "defKey": "ReaderCode",
  "defName": "读者编号",
  "domain": "domains_Code",
  "comment": "关联读者（逻辑关联，无外键约束）"
}
```

#### PDManer 关系配置

**`relations` 数组保持为空**，不定义任何物理外键关系：

```json
{
  "relations": []
}
```

### 8.4 字段命名规范

- **格式**: 大驼峰（PascalCase）
- **业务主键**: `{对象}Code`（如 `ISBN`、`CategoryCode`）
- **自增主键**: `Id` 或 `{对象}Id`（如 `RecordId`）
- **状态**: `Status`（引用 Dict_Status）
- **名称**: `Name` 或 `{对象}Name`
- **编码**: `Code` 或 `{对象}Code`

### 8.5 字段格式规范

| 字段属性 | 规则 | 示例 |
|----------|------|------|
| `type` | 必须设置为具体的数据库类型，不能留空 | `varchar`, `bigint`, `datetime` |
| `refDict` | 无字典引用时必须为 `null`，不能是空字符串 | `null` 或 `"Dict_Status"` |
| `uiHint` | 无 UI 提示时必须为 `null` | `null` 或 `"Input_TextBox"` |
| `notNull` | 字符串字段设为 `false`，数字字段设为 `true` | 字符串：`false`，数字：`true` |
| `defaultValue` | 数字字段必须设置默认值 | `0`, `""`, `getdate()` |

### 8.6 表结构示例

```json
{
  "id": "Table_LIB_BookInfo",
  "defKey": "LIB_BookInfo",
  "defName": "图书信息",
  "comment": "存储图书基本信息",
  "fields": [
    {
      "defKey": "BookId",
      "defName": "图书ID",
      "domain": "domains_Id",
      "type": "bigint",
      "primaryKey": true,
      "autoIncrement": true,
      "notNull": true,
      "refDict": null,
      "id": "Table_LIB_BookInfo_BookId",
      "baseType": "dataType_long",
      "uiHint": null
    },
    {
      "defKey": "BookCode",
      "defName": "图书编码",
      "domain": "domains_Code",
      "type": "varchar",
      "notNull": false,
      "defaultValue": "",
      "refDict": null,
      "id": "Table_LIB_BookInfo_BookCode",
      "baseType": "dataType_string",
      "uiHint": "Input_TextBox"
    },
    {
      "defKey": "BookName",
      "defName": "图书名称",
      "domain": "domains_Title",
      "type": "varchar",
      "notNull": false,
      "defaultValue": "",
      "refDict": null,
      "id": "Table_LIB_BookInfo_BookName",
      "baseType": "dataType_chsString",
      "uiHint": "Input_TextBox"
    },
    {
      "defKey": "TotalQuantity",
      "defName": "总库存",
      "domain": "domains_Count",
      "type": "int",
      "notNull": true,
      "defaultValue": "0",
      "refDict": null,
      "id": "Table_LIB_BookInfo_TotalQuantity",
      "baseType": "dataType_int",
      "uiHint": null
    },
    {
      "defKey": "Price",
      "defName": "价格",
      "domain": "domains_Money",
      "type": "decimal",
      "notNull": true,
      "defaultValue": "0",
      "refDict": null,
      "id": "Table_LIB_BookInfo_Price",
      "baseType": "dataType_decimal",
      "uiHint": "Input_Money"
    },
    {
      "defKey": "Status",
      "defName": "状态",
      "domain": "domains_Status",
      "type": "smallint",
      "notNull": true,
      "defaultValue": "1",
      "refDict": "Dict_Status",
      "id": "Table_LIB_BookInfo_Status",
      "baseType": "dataType_smallInt",
      "uiHint": null
    }
    // 审计字段自动添加：CreatedBy, CreatedDate, UpdatedBy, UpdatedDate
  ],
  "indexes": [],
  "headers": [],
  "correlations": [],
  "type": "P",
  "sysProps": {
    "nameTemplate": "{defKey}[{defName}]"
  },
  "notes": {}
}
```

---

## 九、UI 控件类型

### 9.1 预定义 UI Hint

| defKey | defName | ID |
|--------|---------|-----|
| TextBox | 普通输入框 | Input_TextBox |
| Select | 下拉输入框 | Input_Select |
| CheckBox | 复选框 | Input_CheckBox |
| RadioBox | 单选框 | Input_RadioBox |
| Double | 小数输入 | Input_Double |
| Integer | 整数输入 | Input_Integer |
| Money | 金额输入 | Input_Money |
| Date | 日期输入 | Input_Date |
| DataYearMonth | 年月输入 | Input_DataYearMonth |
| TextArea | 长文本输入 | Input_TextArea |
| RichText | 富文本输入 | Input_RichText |
| Hidden | 隐藏 | Input_Hidden |
| JsonSetting | 多字段录入（JSON） | Input_JsonSetting |

---

## 十、配置文件加载说明

### 10.1 JSON 配置文件

| 文件 | 内容 | 用途 |
|------|------|------|
| `dataType.json` | domains + dataTypeMapping | 数据域和类型映射 |
| `dicts.json` | Status + YesNo + InputType | 标准字典模板 |
| `profile.json` | profile（含 entityInitFields） | 项目配置模板 |
| `header.json` | headers | 表头配置 |
| `pdmaner-template.json` | 完整文件模板 | 参考模板 |

### 10.2 加载步骤

```
1. 从 dataType.json 加载 domains 和 dataTypeMapping
2. 从 profile.json 加载 profile（替换 {模块} 占位符）
3. 从 dicts.json 加载 Status 和 YesNo 作为默认字典
4. 初始化 graphCanvas 和 relations 为空结构
5. 用户添加 entities 和项目特有 dicts
```

---

## 十一、常见错误与注意事项

### 11.1 常见错误

| 错误 | 错误示例 | 正确示例 |
|------|----------|----------|
| dicts 嵌套对象 | `{"dicts": {"dicts": []}}` | `{"dicts": []}` |
| 使用 UUID | `"domain": "5F4B..."` | `"domain": "domains_Id"` |
| 缺少 baseType | 只有 domain | 同时有 domain + baseType |
| 字典项 ID 错误 | `"id": "uuid"` | `"id": "Dict_Status_1"` |
| type 为空 | `"type": ""` | `"type": "varchar"` |
| refDict 为空字符串 | `"refDict": ""` | `"refDict": null` |
| uiHint 为空字符串 | `"uiHint": ""` | `"uiHint": null` |

### 11.2 关键注意事项

1. **ID 必须唯一**: 所有 ID 在整个文件中必须唯一
2. **引用必须存在**: `refDict` 引用的字典必须在 `dicts` 中定义
3. **数据域必须标准**: 只能使用预定义的21个 `domains_XXX`，禁止自定义
4. **审计字段必须**: 每个表必须包含 CreatedBy, CreatedDate, UpdatedBy, UpdatedDate
5. **dicts 是数组**: **不是**嵌套对象，直接是 `[]`
6. **两个默认字典**: 每个项目必须包含 Status 和 YesNo
7. **编码问题**: 确保 JSON 文件使用 UTF-8 编码
8. **type 必须设置**: 实体表字段的 `type` 必须设置为具体的数据库类型（如 `varchar`, `bigint`, `datetime`），不能留空
9. **refDict 为 null**: 没有字典引用时，`refDict` 必须为 `null`，不能是空字符串
10. **uiHint 为 null**: 没有 UI 提示时，`uiHint` 必须为 `null`
11. **字符串字段**: `varchar`/`text` 类型的字段，`notNull` 设为 `false`，允许为空
12. **数字字段**: `int`/`bigint`/`decimal`/`smallint` 类型的字段，`notNull` 设为 `true`，必须设置默认值（如 `0`）

---

## 十二、工具脚本详解

### 12.1 validate_pdma.py

验证 PDManer JSON 文件的完整性和规范性。

**功能特性：**
- ✅ 验证 JSON 格式正确性
- ✅ 检查数据域是否为标准 21 个
- ✅ 验证实体表和字段 ID 命名规范
- ✅ 检查字段属性完整性（type, refDict, uiHint）
- ✅ 验证审计字段是否完整
- ✅ 检查字典定义规范
- ⚠️ 警告物理外键关系

**使用示例：**

```bash
# 基本验证
python scripts/validate_pdma.py LibraryManagement.pdma.json

# 验证结果示例
============================================================
PDManer JSON 验证报告
============================================================
文件: LibraryManagement.pdma.json
============================================================

❌ 错误 (2 项):
  1. Table_LIB_BookInfo_Price: type 不能为空字符串
  2. Table_LIB_Category_Status: refDict 应为 null 而非空字符串

⚠️  警告 (1 项):
  1. 定义了 3 个物理外键关系（本规范建议不使用物理外键）

============================================================
```

### 12.2 generate_entity.py

生成符合规范的实体表 JSON 结构。

**功能特性：**
- 自动生成表 ID、字段 ID
- 支持自增 ID 主键或业务主键
- 自动添加审计字段
- 自动添加状态字段
- 符合所有字段格式规范

**参数说明：**

| 参数 | 说明 | 示例 |
|------|------|------|
| `module` | 模块代码（大写） | LIB, BPM, SYS |
| `table_name` | 表名（PascalCase） | BookInfo, User |
| `comment` | 表注释 | 图书信息 |
| `--business-key` | 业务主键字段名 | ISBN, CategoryCode |
| `--fields` | 自定义字段 JSON 文件 | custom_fields.json |
| `-o, --output` | 输出文件路径 | entity.json |

**使用示例：**

```bash
# 生成自增 ID 主键的表
python scripts/generate_entity.py LIB Category "图书分类"

# 输出结果（部分）
{
  "id": "Table_LIB_Category",
  "defKey": "LIB_Category",
  "defName": "图书分类",
  "fields": [
    {
      "defKey": "Id",
      "defName": "ID",
      "domain": "domains_Id",
      "type": "bigint",
      "primaryKey": true,
      "autoIncrement": true,
      ...
    },
    {
      "defKey": "Status",
      "defName": "状态",
      "domain": "domains_Status",
      "refDict": "Dict_Status",
      ...
    },
    // 审计字段自动添加
  ]
}

# 生成业务主键的表
python scripts/generate_entity.py LIB BookInfo "图书信息" --business-key ISBN

# 从字段定义文件生成
python scripts/generate_entity.py LIB Order "订单" --fields order_fields.json -o order.json
```

### 12.3 check_id_naming.py

检查 PDManer JSON 文件中所有 ID 的命名规范。

**功能特性：**
- 检查表 ID 命名（Table_{模块}_{表名}）
- 检查字段 ID 命名（Table_{模块}_{表}_{字段}）
- 检查字典 ID 命名（Dict_{字典名}）
- 检查数据域 ID 命名（domains_{域名}）
- 检查数据类型 ID 命名（dataType_{类型}）
- 检查 UI 控件 ID 命名（Input_{类型}）
- 检测重复 ID

**使用示例：**

```bash
# 检查 ID 命名
python scripts/check_id_naming.py LibraryManagement.pdma.json

# 显示 ID 命名规范指南
python scripts/check_id_naming.py --guide
```

**输出示例：**

```
======================================================================
ID 命名规范检查报告
======================================================================
文件: LibraryManagement.pdma.json
总 ID 数: 156
======================================================================

❌ 实体表 (1 项):
----------------------------------------------------------------------
  1. ID: Table_lib_bookinfo
     建议: 应为 Table_{模块}_{表名} 格式，如 Table_LIB_BookInfo

❌ 字段 (1 项):
----------------------------------------------------------------------
  1. ID: Table_LIB_BookInfo_bookName
     建议: 应以 Table_LIB_BookInfo_ 开头，如 Table_LIB_BookInfo_BookName
```

---

## 十四、标准字段（standardFields）

### 14.1 什么是标准字段

`standardFields` 用于定义可复用的字段模板，可以在多个实体中引用相同的字段定义。

### 14.2 标准字段结构

```json
{
  "standardFields": [
    {
      "id": "CommonColumn_LIB",
      "defKey": "LIB",
      "defName": "图书管理公共字段",
      "fields": [
        {
          "defKey": "BookId",
          "defName": "图书ID",
          "domain": "domains_Id",
          "type": "bigint",
          "primaryKey": true,
          "autoIncrement": true,
          "notNull": true,
          "refDict": null,
          "id": "CommonColumn_LIB_BookId",
          "baseType": "dataType_long",
          "uiHint": null
        }
      ]
    }
  ]
}
```

### 14.3 使用建议

- 将常用的字段组合定义为标准字段，提高设计效率
- 标准字段的 `id` 使用 `CommonColumn_{模块}_{字段名}` 格式

---

## 十五、双向同步工具链

### 15.1 概述

MD 为核心 schema 权威源，PDManer JSON 为结构化导出。两端各有独占数据，通过三个脚本人工触发同步。

属性分类详见 `references/sync-mapping.md`。

### 15.2 脚本清单

| 脚本 | 用途 | 命令 |
|------|------|------|
| `md2pdma.py` | MD -> PDManer JSON（merge 模式） | `python scripts/md2pdma.py <设计目录>/` |
| `pdma2md.py` | PDManer JSON -> MD | `python scripts/pdma2md.py <设计目录>/` |
| `sync_check.py` | 一致性检查（分级 diff） | `python scripts/sync_check.py <设计目录>/` |

### 15.3 工作流

AI 修改 schema：

```
1. AI 编辑 `<设计目录>/*.md`（表文件 + dicts.md）
2. 人审查 git diff 确认改动
3. 运行 md2pdma.py 同步到 JSON
4. 运行 sync_check.py 确认零差异
5. 提交（MD + JSON 一起）
```

人在 PDManer 中修改：

```
1. 人用 PDManer 打开 DemoTicket.pdma.json 编辑
2. 保存后运行 pdma2md.py 同步回 MD
3. 运行 sync_check.py 确认零差异
4. 提交（MD + JSON 一起）
```

### 15.4 提交前检查（AI 行为约束）

当设计目录下有改动待提交 git 时，AI 必须：

1. 只要 `*.md` 或 `*.pdma.json` 任一有变动 -> 运行 `sync_check.py`
2. 若报语义差异 -> 提醒用户并建议运行 md2pdma 或 pdma2md
3. 若报 DESTRUCTIVE 差异 -> 必须人工确认后才能提交
4. 两端一致 -> 正常提交

sync_check exit code：0=无差异 / 1=有语义差异 / 2=有 destructive 差异

### 15.5 设计目录结构（目录名按项目约定，如 docs/dbdesign/）

```
<设计目录>/
├── index.md              # 汇总（按 domain 分组 + 下钻链接）
├── dicts.md              # 全局字典集中管理
├── {TableName}.md        # 每表独立文件（13 列字段表）
├── {项目名}.pdma.json    # PDManer 4.9.4 设计文件（脚本自动发现：目录内唯一 *.pdma.json；不存在时按目录名派生新建）
├── archive/              # 历史版本归档
└── sql/                  # SQL 变更脚本
```

表文件命名与 PDManer entity defKey 一致，如 `TKT_Venue.md`（见 fixtures/）。

---

## 十六、参考文档

- `references/pdmaner-guid.md` - PDManer JSON 结构详细规范
- `references/data-domains.md` - 21个标准数据域详细定义
- `references/sync-mapping.md` - 双向同步属性映射矩阵
- `references/json/` - JSON 配置模板目录
- `references/json/pdmaner-uuid-map.json` - 标准 UUID 映射表（从标准模板提取）


---

## 十七、公开版说明（VibeHarness）

1. **公开范围**：本目录是 VibeHarness 仓库中的 `dbdesign` skill。规范主体（数据域、ID 命名、无物理外键、审计字段、MD ↔ PDManer 双向同步）保持原设计；fixtures 使用虚构的 **DemoTicket 场馆门票** 域（`TKT_Venue` / `Dict_VenueStatus`），不含真实客户或内部项目名。
2. **pdma 文件发现**：`md2pdma` / `pdma2md` / `sync_check` 自动发现设计目录内唯一的 `*.pdma.json`（多个则报错；md2pdma 若不存在则按目录名新建）；`index.md` 标题与新建项目名由 pdma 文件名派生。
3. **已知问题**：`references/json/dicts.json` 模板中 InputType 等字典项使用 UUID 形态 ID，`validate_pdma.py` 会按 `Dict_{字典}_{值}` 规则报错——UUID 疑为 PDManer 兼容保留（见 `pdmaner-uuid-map.json`），校验结果中该类报错可按已知项跳过，重点看 entities 部分。
4. **项目级适配原则**：本 skill 定义**格式与工具链**（pdmaner JSON、MD 权威源、双向同步、21 数据域、无物理外键）；命名风格与通用字段等**内容口径以项目定稿文档为准**（项目规范优先于本 skill），冲突时在项目设计目录 `index.md` 头部登记适配决定。
5. **不包含**：本 skill 不实现运行时 harness；知识库 / 飞轮式 workflow 另见 VibeHarness 仓库后续文档。
