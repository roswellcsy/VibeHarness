# PDManer JSON 文件规范指南

基于 Demo.pdma.json 标准范式的 PDManer 文件结构规范。

---

## 一、文件基本信息

| 属性 | 值 |
|------|-----|
| **文件格式** | `.pdma.json` (UTF-8编码) |
| **PDManer版本** | 4.9.4 |
| **文件类型** | JSON |

---

## 二、文件结构概览

```json
{
  "name": "项目名称",
  "describe": "项目描述",
  "avatar": "",
  "version": "4.9.4",
  "createdTime": "2026-01-01 00:00:00",
  "updatedTime": "2026-01-01 00:00:00",
  "dbConns": [],
  "profile": { ... },
  "entities": [],
  "views": [],
  "dicts": [],
  "viewGroups": [],
  "domains": [ ... ],
  "dataTypeMapping": { ... },
  "graphCanvas": { ... },
  "relations": []
}
```

### 2.1 各部分组成说明

| 字段 | 类型 | 可编辑 | 说明 |
|------|------|--------|------|
| `name` | string | ✓ | 项目名称 |
| `describe` | string | ✓ | 项目描述 |
| `avatar` | string | ✗ | 头像（固定为空） |
| `version` | string | ✗ | 固定 "4.9.4" |
| `createdTime` | string | ✓ | 创建时间 |
| `updatedTime` | string | ✓ | 更新时间 |
| `dbConns` | array | ✗ | 数据库连接（固定空数组） |
| `profile` | object | ✗ | 项目配置（从profile.json加载） |
| `entities` | array | ✓ | 数据表定义 |
| `views` | array | ✓ | 视图定义 |
| `dicts` | array | ✓ | 数据字典（必须包含Status、YesNo） |
| `viewGroups` | array | ✓ | 视图分组 |
| `domains` | array | ✗ | 数据域定义（从dataType.json加载） |
| `dataTypeMapping` | object | ✗ | 数据类型映射（从dataType.json加载） |
| `graphCanvas` | object | ✗ | 图形画布配置 |
| `relations` | array | ✓ | 表关系定义 |

---

## 三、ID 命名规范（关键）

所有 ID 必须遵循 `{前缀}_{模块}_{标识}` 格式，使用下划线分隔。

### 3.1 ID 格式规则

| 类型 | ID 格式 | 示例 |
|------|---------|------|
| **表 ID** | `Table_{模块}_{表名}` | `Table_LIB_BookInfo` |
| **字段 ID** | `Table_{模块}_{表}_{字段}` | `Table_LIB_BookInfo_BookId` |
| **字典 ID** | `Dict_{字典名}` | `Dict_Status` |
| **字典项 ID** | `Dict_{字典}_{值}` | `Dict_Status_1` |
| **数据域引用** | `domains_{域名}` | `domains_Id` |
| **数据域支持 ID** | `dataTypeSupports_{类型}` | `dataTypeSupports_MYSQL` |
| **UI控件 ID** | `Input_{类型}` | `Input_TextBox` |
| **数据类型 ID** | `dataType_{类型}` | `dataType_string` |

### 3.2 ID 生成示例

```json
// 表定义
{
  "id": "Table_LIB_BookInfo",
  "defKey": "LIB_BookInfo",
  "defName": "图书信息"
}

// 字段定义
{
  "id": "Table_LIB_BookInfo_BookId",
  "defKey": "BookId",
  "defName": "图书ID"
}

// 字典定义
{
  "id": "Dict_Status",
  "defKey": "Status",
  "defName": "状态"
}
```

---

## 四、实体（表）配置

### 4.1 实体完整结构

```json
{
  "id": "Table_{模块}_{表名}",
  "defKey": "{模块}_{表名}",
  "defName": "表中文名",
  "comment": "表说明",
  "properties": {},
  "fields": [],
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

### 4.2 字段完整结构

```json
{
  "defKey": "字段代码",
  "defName": "显示名称",
  "comment": "字段说明",
  "domain": "domains_XXX",
  "type": "varchar",
  "len": "",
  "scale": "",
  "primaryKey": true/false,
  "notNull": true/false,
  "autoIncrement": true/false,
  "defaultValue": "",
  "hideInGraph": true/false,
  "refDict": "Dict_XXX",
  "attr1": "",
  "attr2": "",
  "attr3": "",
  "attr4": "",
  "attr5": "",
  "attr6": "",
  "attr7": "",
  "attr8": "",
  "attr9": "",
  "id": "Table_{模块}_{表}_{字段}",
  "extProps": {},
  "baseType": "dataType_XXX",
  "uiHint": "Input_XXX"
}
```

**重要属性说明**：
- `type`: 必须设置为对应的数据库类型（如 `varchar`, `bigint`, `datetime` 等），不能留空
- `refDict`: 没有字典引用时必须设置为 `null`，不能是空字符串
- `uiHint`: 没有 UI 提示时必须设置为 `null`

### 4.3 字段属性详解

| 属性 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `defKey` | string | ✓ | 字段代码（大驼峰） | `BookId` |
| `defName` | string | ✓ | 显示名称 | `图书ID` |
| `comment` | string | - | 字段说明 | `主键` |
| `domain` | string | ✓ | 数据域ID | `domains_Id` |
| `type` | string | ✓ | 数据类型（必须设置） | `varchar`/`bigint`/`datetime` |
| `len` | string/number | - | 长度（从domain继承） | `""` |
| `scale` | string/number | - | 小数位（从domain继承） | `""` |
| `primaryKey` | boolean | - | 是否主键 | `true`/`false`/`null` |
| `notNull` | boolean | - | 是否非空 | `true`/`false` |
| `autoIncrement` | boolean | - | 是否自增 | `true`/`false` |
| `defaultValue` | string | - | 默认值 | `getdate()` |
| `hideInGraph` | boolean | - | 关系图中隐藏 | `true`/`false` |
| `refDict` | string/null | - | 引用字典ID，无引用时为null | `Dict_Status`/`null` |
| `id` | string | ✓ | 字段唯一ID | `Table_LIB_BookInfo_BookId` |
| `baseType` | string | ✓ | 基础类型ID | `dataType_long` |
| `uiHint` | string/null | - | UI控件类型，无提示时为null | `Input_TextBox`/`null` |
| `extProps` | object | - | 扩展属性 | `{}` |
| `attr1-9` | string | - | 自定义属性1-9 | `""` |

**重要提示**：
- `type` 必须设置为具体的数据库类型，不能留空
- `refDict` 没有字典引用时必须为 `null`
- `uiHint` 没有 UI 提示时必须为 `null`

### 4.4 必须包含的审计字段

每个表通过 `profile.default.entityInitFields` 自动添加以下4个字段：

| 字段 | 数据域 | 必填 | 默认值 | 隐藏 |
|------|--------|------|--------|------|
| CreatedBy | domains_Code | - | - | ✓ |
| CreatedDate | domains_DateTime | ✓ | getdate() | ✓ |
| UpdatedBy | domains_Code | - | - | ✓ |
| UpdatedDate | domains_DateTime | ✓ | getdate() | ✓ |

---

## 五、数据字典配置

### 5.1 dicts 数组结构

**重要：dicts 是直接数组 `[]`，不是嵌套对象 `{"dicts": []}`**

```json
{
  "dicts": [
    {
      "defKey": "Status",
      "defName": "状态",
      "sort": "",
      "intro": "1:可用 0:不可用 -100:删除",
      "id": "Dict_Status",
      "items": [
        {
          "defKey": "1",
          "defName": "可用",
          "sort": "1",
          "parentKey": "",
          "intro": "",
          "enabled": true,
          "attr1": "",
          "attr2": "",
          "attr3": "",
          "id": "Dict_Status_1"
        }
      ]
    }
  ]
}
```

### 5.2 默认数据字典（必须包含）

每个项目**必须**包含以下两个字典：

#### Status（状态）

| 值 | 名称 | 说明 |
|----|------|------|
| 1 | 可用 | 正常可用状态 |
| 0 | 不可用 | 禁用/草稿状态 |
| -100 | 已删除 | 逻辑删除状态 |

#### YesNo（是否）

| 值 | 名称 |
|----|------|
| 1 | 是 |
| 0 | 否 |

### 5.3 业务自定义字典

**根据业务系统设计需要，可以添加自定义数据字典。**

自定义字典命名规范：
- **字典 ID**: `Dict_{字典名}`
- **字典项 ID**: `Dict_{字典名}_{值}`

#### 示例：订单状态字典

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

---

## 六、逻辑实体（LogicEntity）与 JSON 存储

### 6.1 适用场景

当子表数据满足以下条件时，可将子表以 JSON 数组格式存储在主表字段中：
- 子表字段**不涉及搜索/查询条件**
- 子表数据**随主表一起加载/保存**
- 子表数据量**相对较小**

### 6.2 逻辑实体定义

在 `logicEntities` 中定义子表结构（不生成实体表）：

```json
{
  "logicEntities": [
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
        }
      ]
    }
  ]
}
```

### 6.3 主表 JSON 字段

主表使用 `domains_JsonData` 存储子表数据：

```json
{
  "defKey": "OrderItems",
  "defName": "订单明细",
  "domain": "domains_JsonData",
  "comment": "订单明细列表 JSON 数组",
  "id": "Table_OMS_Order_OrderItems",
  "baseType": "dataType_Json"
}
```

### 6.4 决策指南

| 场景 | 推荐方案 |
|------|----------|
| 子表需要独立查询 | 创建实体子表 |
| 子表需要分页加载 | 创建实体子表 |
| 子表数据量小且固定 | JSON 存储 + 逻辑实体 |
| 子表随主表一起操作 | JSON 存储 + 逻辑实体 |

---

## 七、数据域（Domain）配置

### 6.1 数据域引用格式

数据域使用 `domains_{DefKey}` 格式引用：

```json
{
  "domain": "domains_Title",
  "baseType": "dataType_chsString"
}
```

### 6.2 21个标准数据域

| 数据域 | 数据域ID | 基础类型 | 长度 | 精度 | 说明 |
|--------|----------|----------|------|------|------|
| Id | domains_Id | dataType_long | - | - | 自增ID |
| ApplyNo | domains_ApplyNo | dataType_string | 100 | - | Code/单号/配置 |
| Code | domains_Code | dataType_string | 50 | - | 短Code |
| LongCode | domains_LongCode | dataType_string | 200 | - | 长Code |
| LinkUrl | domains_LinkUrl | dataType_string | 500 | - | Url |
| JsonData | domains_JsonData | dataType_Json | - | - | Json参数 |
| Title | domains_Title | dataType_chsString | 200 | - | 标题/名称 |
| ShortTitle | domains_ShortTitle | dataType_chsString | 50 | - | 简称 |
| LongTitle | domains_LongTitle | dataType_chsString | 500 | - | 长标题/名称 |
| DescText | domains_DescText | dataType_largeText | - | - | 描述/富文本/内容 |
| Status | domains_Status | dataType_smallInt | - | - | 状态 |
| BitStatus | domains_BitStatus | dataType_int | - | - | Bit状态 |
| Boolean | domains_Boolean | dataType_bit | - | - | 是否 |
| Int | domains_Int | dataType_int | - | - | 整数 |
| Count | domains_Count | dataType_long | - | - | 计数 |
| Amount | domains_Amount | dataType_double | 10 | 2 | 数值 |
| Percent | domains_Percent | dataType_double | 5 | 2 | 百分比 |
| Double | domains_Double | dataType_double | 8 | 4 | 排序 |
| Money | domains_Money | dataType_double | 10 | 2 | 金额 |
| LongMoney | domains_LongMoney | dataType_double | 18 | 2 | 大金额 |
| DateTime | domains_DateTime | dataType_date | - | - | 日期时间 |

---

## 八、Profile 配置

### 8.1 profile.default 结构

```json
{
  "profile": {
    "default": {
      "db": "BFC87171-C74F-494A-B7C2-76B9C55FACC9",
      "dbConn": "",
      "entityInitFields": [ ... ],
      "entityInitProperties": { ... }
    },
    "javaHome": "",
    "sql": { "delimiter": "" },
    "dataTypeSupports": [ ... ],
    "uiHint": [ ... ],
    "headers": [ ... ],
    "modelType": "modalGroup",
    "DDLToggleCase": "L"
  }
}
```

### 8.2 entityInitFields 模板

```json
{
  "entityInitFields": [
    {
      "defKey": "CreatedBy",
      "defName": "创建人",
      "domain": "domains_Code",
      "notNull": false,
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
      "notNull": false,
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
}
```

**注意**：`{模块}` 是占位符，生成实际文件时需替换为实际模块代码（如 `LIB`、`BPM`）。

---

## 九、标准字段（standardFields）

### 9.1 标准字段定义

`standardFields` 用于定义可复用的字段模板：

```json
{
  "standardFields": [
    {
      "id": "CommonColumn_BPM",
      "defKey": "BPM",
      "defName": "流程相关",
      "fields": [
        {
          "defKey": "ActivityCode",
          "defName": "节点Code",
          "domain": "domains_Code",
          "type": "varchar",
          "primaryKey": false,
          "refDict": null,
          "id": "CommonColumn_BPM_ActivityCode",
          "baseType": "dataType_string",
          "uiHint": null
        }
      ]
    }
  ]
}
```

### 9.2 ID 命名规范

- 标准字段组 ID: `CommonColumn_{模块}`
- 标准字段项 ID: `CommonColumn_{模块}_{字段名}`

---

## 十、UI控件类型

### 10.1 预定义 UI Hint

| defKey | defName | ID | 用途 |
|--------|---------|-----|------|
| TextBox | 普通输入框 | Input_TextBox | 单行文本 |
| Select | 下拉输入框 | Input_Select | 下拉选择 |
| CheckBox | 复选框 | Input_CheckBox | 多选 |
| RadioBox | 单选框 | Input_RadioBox | 单选 |
| Double | 小数输入 | Input_Double | 浮点数 |
| Integer | 整数输入 | Input_Integer | 整数 |
| Money | 金额输入 | Input_Money | 金额字段 |
| Date | 日期输入 | Input_Date | 日期选择 |
| DataYearMonth | 年月输入 | Input_DataYearMonth | 年月选择 |
| TextArea | 长文本输入 | Input_TextArea | 多行文本 |
| RichText | 富文本输入 | Input_RichText | 富文本编辑器 |
| Hidden | 隐藏 | Input_Hidden | 不显示字段 |
| JsonSetting | 多字段录入（JSON） | Input_JsonSetting | JSON配置 |

---

## 十、设计规范

### 10.1 表命名规范

- **格式**: `{模块}_{表名}`
- **示例**: `LIB_BookInfo`, `BPM_ProcessConfig`
- **模块前缀**: 
  - `LIB` - 图书/借阅
  - `BPM` - 业务流程
  - `SYS` - 系统管理
  - `OMS` - 订单管理
  - `CMS` - 内容管理

### 10.2 字段命名规范

- **格式**: 大驼峰（PascalCase）
- **主键**: `Id` 或 `{表名}Id`（如 `BookId`）
- **状态**: `Status`
- **名称**: `Name` 或 `{对象}Name`（如 `BookName`）
- **编码**: `Code` 或 `{对象}Code`

### 10.3 设计原则

1. **每个表必须有主键**（通常是 Id）
2. **状态字段必须引用 Dict_Status**
3. **字符串字段**（varchar/text）：`notNull` 设为 `false`，允许为空，不给默认值或给 `""`
4. **数字字段**（int/bigint/decimal/smallint）：`notNull` 设为 `true`，必须给默认值（如 `0`）
5. **审计字段必须隐藏**（hideInGraph: true）
6. **使用标准数据域**，禁止自定义

---

## 十一、常见错误

### 11.1 数组 vs 对象错误

```json
// ❌ 错误：dicts 是对象包装
{ "dicts": { "dicts": [...] } }

// ✓ 正确：dicts 是直接数组
{ "dicts": [...] }
```

### 11.2 domain 格式错误

**所有字段（包括 entityInitFields）**：
```json
// ❌ 错误：使用 UUID
"domain": "5F4B8A1E-91C9-432E-9318-6AF7563FC59C"

// ✓ 正确：使用命名格式 domains_{DefKey}，从标准数据域中选择
"domain": "domains_Code"
"domain": "domains_DateTime"
```

**注意**：所有 `domain` 必须从预定义的 21 个标准数据域中选择，禁止随意使用 UUID。

### 11.3 缺少必填字段

```json
// ❌ 错误：缺少 baseType
{
  "defKey": "BookId",
  "domain": "domains_Id"
}

// ✓ 正确：同时有 domain 和 baseType
{
  "defKey": "BookId",
  "domain": "domains_Id",
  "baseType": "dataType_long"
}
```

### 11.4 type 为空

```json
// ❌ 错误：type 为空字符串
{
  "defKey": "BookName",
  "domain": "domains_Title",
  "type": ""
}

// ✓ 正确：type 设置为具体类型
{
  "defKey": "BookName",
  "domain": "domains_Title",
  "type": "varchar"
}
```

### 11.5 refDict 为空字符串

```json
// ❌ 错误：refDict 为空字符串
{
  "defKey": "BookName",
  "refDict": ""
}

// ✓ 正确：没有字典引用时为 null
{
  "defKey": "BookName",
  "refDict": null
}
```
