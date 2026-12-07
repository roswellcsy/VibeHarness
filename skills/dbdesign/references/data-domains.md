# 数据域定义

> PDManer 数据域（Domain）标准定义参考
> 
> ⚠️ **重要提示：数据库设计时，字段类型应严格使用以下数据域范围内的定义，不应自行扩展其他类型。**

---

## 一、什么是数据域

数据域（Domain）是 PDManer 中的**字段标准模板**。通过预定义数据域，可以：
- 统一字段的数据类型、长度
- 快速创建表字段
- 避免同一含义字段类型不一致
- 提高设计效率

---

## 二、标准数据域定义（设计时必须使用）

> ⚠️ **数据库设计时，必须且只能使用以下21个数据域，禁止自行创建其他数据域**

### 2.1 完整数据域列表

| 序号 | 数据域 | 数据域ID | 基础类型 | 长度 | 精度 | 说明 |
|------|--------|----------|----------|------|------|------|
| 1 | **Id** | `domains_Id` | dataType_long | - | - | 自增主键ID |
| 2 | **ApplyNo** | `domains_ApplyNo` | dataType_string | 100 | - | 申请号/单号/配置编码 |
| 3 | **Code** | `domains_Code` | dataType_string | 50 | - | 短编码 |
| 4 | **LongCode** | `domains_LongCode` | dataType_string | 200 | - | 长编码 |
| 5 | **LinkUrl** | `domains_LinkUrl` | dataType_string | 500 | - | URL链接 |
| 6 | **JsonData** | `domains_JsonData` | dataType_largeText | - | - | JSON数据 |
| 7 | **Title** | `domains_Title` | dataType_chsString | 200 | - | 标题/名称 |
| 8 | **ShortTitle** | `domains_ShortTitle` | dataType_chsString | 100 | - | 短标题 |
| 9 | **LongTitle** | `domains_LongTitle` | dataType_chsString | 500 | - | 长标题/名称 |
| 10 | **DescText** | `domains_DescText` | dataType_largeText | - | - | 描述/富文本/内容 |
| 11 | **Status** | `domains_Status` | dataType_smallInt | - | - | 状态（配合Dict_Status使用） |
| 12 | **BitStatus** | `domains_BitStatus` | dataType_smallInt | - | - | 位状态（0/1） |
| 13 | **Boolean** | `domains_Boolean` | dataType_int | - | - | 布尔值 |
| 14 | **Int** | `domains_Int` | dataType_int | - | - | 普通整数 |
| 15 | **Count** | `domains_Count` | dataType_int | - | - | 计数/数量 |
| 16 | **Amount** | `domains_Amount` | dataType_decimal | 10 | 4 | 数值（高精度） |
| 17 | **Percent** | `domains_Percent` | dataType_decimal | 5 | 2 | 百分比 |
| 18 | **Double** | `domains_Double` | dataType_decimal | 10 | 4 | 双精度小数/排序值 |
| 19 | **Money** | `domains_Money` | dataType_decimal | 10 | 2 | 金额 |
| 20 | **LongMoney** | `domains_LongMoney` | dataType_decimal | 16 | 2 | 大金额 |
| 21 | **DateTime** | `domains_DateTime` | dataType_date | - | - | 日期时间 |

### 2.2 分类说明

#### 主键类
- **Id**: 自增主键，BIGINT类型

#### 编码类
- **Code**: 短编码，50字符
- **ApplyNo**: 单号/申请号，100字符
- **LongCode**: 长编码，200字符

#### 名称类
- **ShortTitle**: 短标题，100字符
- **Title**: 标题/名称，200字符（最常用）
- **LongTitle**: 长标题，500字符

#### 状态类
- **Status**: 状态字段，SMALLINT，配合 Dict_Status 字典使用（1=可用, 0=不可用, -100=已删除）
- **BitStatus**: 位状态，INT，用于0/1布尔场景
- **Boolean**: 布尔值，INT

#### 数值类
- **Int**: 普通整数
- **Count**: 计数/数量
- **Amount**: 高精度数值，DECIMAL(10,4)
- **Percent**: 百分比，DECIMAL(5,2)
- **Double**: 双精度/排序值，DECIMAL(10,4)
- **Money**: 金额，DECIMAL(10,2)
- **LongMoney**: 大金额，DECIMAL(16,2)

#### 时间类
- **DateTime**: 日期时间

#### 文本类
- **DescText**: 描述/富文本，大文本类型
- **JsonData**: JSON数据，大文本类型

#### URL类
- **LinkUrl**: URL链接，500字符

---

## 三、基础类型（BaseType）映射

数据域继承自基础类型，基础类型定义如下：

| 基础类型 | 说明 | MySQL | SQLServer | SQLite | C# |
|----------|------|-------|-----------|--------|-----|
| **dataType_string** | 英文字符串 | VARCHAR | VARCHAR | TEXT | string |
| **dataType_chsString** | 中文字符串 | VARCHAR | NVARCHAR | TEXT | string |
| **dataType_largeText** | 大文本 | TEXT | NTEXT | TEXT | string |
| **dataType_int** | 整数 | INT | INT | INTEGER | int |
| **dataType_long** | 长整型 | BIGINT | BIGINT | INTEGER | long |
| **dataType_smallInt** | 小整数 | SMALLINT | SMALLINT | INTEGER | short |
| **dataType_decimal** | 小数 | DECIMAL | DECIMAL | REAL | decimal |
| **dataType_double** | 双精度 | DOUBLE | FLOAT | REAL | double |
| **dataType_date** | 日期时间 | DATETIME | DATETIME | NUMERIC | DateTime |

---

## 四、数据域引用方式

### 4.1 在表字段中引用数据域

```json
{
  "defKey": "BookId",
  "defName": "图书ID",
  "domain": "domains_Id",
  "primaryKey": true,
  "autoIncrement": true,
  "notNull": true,
  "id": "Table_LIB_BookInfo_BookId",
  "baseType": "dataType_long"
}
```

### 4.2 同时设置 domain 和 baseType

PDManer 要求字段中同时包含 `domain` 和 `baseType`：
- `domain`: 数据域ID（如 `domains_Title`）
- `baseType`: 基础类型ID（如 `dataType_chsString`）

```json
{
  "defKey": "BookName",
  "defName": "图书名称",
  "domain": "domains_Title",
  "baseType": "dataType_chsString",
  "notNull": true,
  "id": "Table_LIB_BookInfo_BookName"
}
```

---

## 五、JSON 数据域使用示例

### 5.1 子表 JSON 存储字段

当子表不涉及搜索时，使用 `domains_JsonData` 存储子表数组：

```json
{
  "defKey": "Items",
  "defName": "明细项",
  "domain": "domains_JsonData",
  "comment": "子表数据 JSON 数组",
  "id": "Table_{模块}_{表}_Items",
  "baseType": "dataType_Json"
}
```

配合逻辑实体（LogicEntity）定义子表结构，不生成物理表。

---

## 六、常用字段组合示例

### 6.1 标准主键字段

```json
{
  "defKey": "Id",
  "defName": "ID",
  "domain": "domains_Id",
  "type": "bigint",
  "primaryKey": true,
  "autoIncrement": true,
  "notNull": true,
  "defaultValue": "",
  "hideInGraph": false,
  "refDict": null,
  "id": "Table_{模块}_{表}_Id",
  "baseType": "dataType_long",
  "uiHint": null
}
```

### 6.2 状态字段（引用字典）

```json
{
  "defKey": "Status",
  "defName": "状态",
  "domain": "domains_Status",
  "type": "smallint",
  "notNull": true,
  "defaultValue": "1",
  "refDict": "Dict_Status",
  "id": "Table_{模块}_{表}_Status",
  "baseType": "dataType_smallInt",
  "uiHint": null
}
```

### 6.3 名称字段（字符串类型，允许为空）

```json
{
  "defKey": "Name",
  "defName": "名称",
  "domain": "domains_Title",
  "type": "varchar",
  "notNull": false,
  "defaultValue": "",
  "refDict": null,
  "id": "Table_{模块}_{表}_Name",
  "baseType": "dataType_chsString",
  "uiHint": "Input_TextBox"
}
```

**注意**：字符串字段 `notNull` 设为 `false`，允许为空。

### 6.4 金额字段（数字类型，必须不为空，有默认值）

```json
{
  "defKey": "Price",
  "defName": "价格",
  "domain": "domains_Money",
  "type": "decimal",
  "notNull": true,
  "defaultValue": "0",
  "refDict": null,
  "id": "Table_{模块}_{表}_Price",
  "baseType": "dataType_decimal",
  "uiHint": "Input_Money"
}
```

**注意**：数字字段 `notNull` 设为 `true`，必须设置默认值（如 `0`）。

### 6.5 创建时间字段

```json
{
  "defKey": "CreatedDate",
  "defName": "创建时间",
  "domain": "domains_DateTime",
  "type": "datetime",
  "notNull": true,
  "defaultValue": "getdate()",
  "hideInGraph": true,
  "refDict": null,
  "id": "Table_{模块}_{表}_CreatedDate",
  "baseType": "dataType_date",
  "uiHint": null
}
```

### 6.6 计数字段（数字类型，必须不为空，默认0）

```json
{
  "defKey": "TotalQuantity",
  "defName": "总数量",
  "domain": "domains_Count",
  "type": "int",
  "notNull": true,
  "defaultValue": "0",
  "refDict": null,
  "id": "Table_{模块}_{表}_TotalQuantity",
  "baseType": "dataType_int",
  "uiHint": null
}
```

**注意**：计数/数量等数字字段 `notNull` 设为 `true`，默认值为 `0`。

---

## 七、数据域与数据库类型映射表

| 数据域 | type 值 | SQLServer | MySQL | SQLite | 说明 |
|--------|---------|-----------|-------|--------|------|
| Id | `bigint` | BIGINT | BIGINT | INTEGER | 自增主键 |
| ApplyNo | `varchar` | VARCHAR(100) | VARCHAR(100) | TEXT | 单号 |
| Code | `varchar` | VARCHAR(50) | VARCHAR(50) | TEXT | 短编码 |
| LongCode | `varchar` | VARCHAR(200) | VARCHAR(200) | TEXT | 长编码 |
| LinkUrl | `varchar` | VARCHAR(500) | VARCHAR(500) | TEXT | URL |
| JsonData | `text` | NVARCHAR(MAX) | TEXT | TEXT | JSON |
| Title | `varchar` | NVARCHAR(200) | VARCHAR(200) | TEXT | 标题 |
| ShortTitle | `varchar` | NVARCHAR(100) | VARCHAR(100) | TEXT | 短标题 |
| LongTitle | `varchar` | NVARCHAR(500) | VARCHAR(500) | TEXT | 长标题 |
| DescText | `text` | NVARCHAR(MAX) | TEXT | TEXT | 描述 |
| Status | `smallint` | SMALLINT | SMALLINT | INTEGER | 状态 |
| BitStatus | `smallint` | SMALLINT | SMALLINT | INTEGER | 位状态 |
| Boolean | `int` | INT | INT | INTEGER | 布尔 |
| Int | `int` | INT | INT | INTEGER | 整数 |
| Count | `int` | INT | INT | INTEGER | 计数 |
| Amount | `decimal` | DECIMAL(10,4) | DECIMAL(10,4) | REAL | 数值 |
| Percent | `decimal` | DECIMAL(5,2) | DECIMAL(5,2) | REAL | 百分比 |
| Double | `decimal` | DECIMAL(10,4) | DECIMAL(10,4) | REAL | 双精度 |
| Money | `decimal` | DECIMAL(10,2) | DECIMAL(10,2) | REAL | 金额 |
| LongMoney | `decimal` | DECIMAL(16,2) | DECIMAL(16,2) | REAL | 大金额 |
| DateTime | `datetime` | DATETIME | DATETIME | NUMERIC | 日期时间 |

**重要**：实体表字段的 `type` 属性必须设置为对应值，不能留空。`refDict` 没有字典引用时必须设置为 `null`，不能是空字符串。

---

## 八、字段默认值规范

### 8.1 字符串字段（varchar/text）

**原则**：字符串字段**不强制设置不为空**，`notNull` 默认为 `false`。

| 数据域 | type | notNull | 默认值 | 说明 |
|--------|------|---------|--------|------|
| domains_Code | varchar | false | "" | 编码字段允许为空 |
| domains_Title | varchar | false | "" | 名称字段允许为空 |
| domains_DescText | text | false | "" | 描述字段允许为空 |
| domains_JsonData | text | false | "" | JSON字段允许为空 |

**示例**：
```json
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
}
```

### 8.2 数字字段（int/bigint/decimal/smallint）

**原则**：数字字段**尽可能不为空**，必须设置默认值。

| 数据域 | type | notNull | 默认值 | 说明 |
|--------|------|---------|--------|------|
| domains_Id | bigint | true | - | 主键自增，不需要默认值 |
| domains_Int | int | true | 0 | 整数字段默认0 |
| domains_Count | int | true | 0 | 计数字段默认0 |
| domains_Status | smallint | true | 1 | 状态字段默认1（可用） |
| domains_Money | decimal | true | 0 | 金额字段默认0 |
| domains_Amount | decimal | true | 0 | 数值字段默认0 |

**示例**：
```json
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
}
```

### 8.3 日期时间字段（datetime）

**原则**：根据业务需求设置。

| 场景 | notNull | 默认值 | 说明 |
|------|---------|--------|------|
| 创建时间 | true | getdate() | 自动填充当前时间 |
| 更新时间 | true | getdate() | 自动填充当前时间 |
| 业务日期 | false | "" | 允许为空 |

---

## 九、使用建议

### 9.1 如何选择数据域

| 场景 | 推荐数据域 | 说明 |
|------|-----------|------|
| 表主键 | Id | 自增BIGINT |
| 业务编码 | Code | 50字符足够 |
| 订单号/单号 | ApplyNo | 100字符 |
| 名称/标题 | Title | 最常用，200字符 |
| 长描述 | DescText | 大文本 |
| 状态标志 | Status | 配合Dict_Status |
| 是/否标志 | BitStatus | 0/1场景 |
| 金额 | Money | DECIMAL(10,2) |
| 价格/高精度 | Amount | DECIMAL(10,4) |
| 日期时间 | DateTime | 含时分秒 |
| JSON存储 | JsonData | 大文本 |
| URL | LinkUrl | 500字符 |

### 9.2 命名规范

- **数据域命名**: 使用驼峰命名，首字母大写
- **字段命名**: 使用大驼峰（PascalCase）
- **避免混用**: 同一含义统一使用一个数据域

### 9.3 注意事项

1. **禁止自定义数据域**：所有字段必须从21个标准数据域中选择
2. **必须同时设置** `domain` 和 `baseType`
3. **状态字段** 必须配合 `Dict_Status` 字典使用
4. **审计字段** 使用 `domains_Code` 和 `domains_DateTime`
