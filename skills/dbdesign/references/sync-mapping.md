# PDManer <-> Markdown 同步映射矩阵

> S0 产出：定义每个 PDManer JSON 属性在双向同步中的权威端和处理策略。

## 1. 根节点

| JSON 根属性 | 策略 | 说明 |
|---|---|---|
| name / describe | 模板 | md2pdma 从 index.md 标题提取或使用固定值 |
| version / avatar | 模板 | 固定 "4.9.4" / "" |
| createdTime / updatedTime | 生成 | md2pdma 写入当前时间 |
| profile | 模板 | 从 json/profile.json 加载 |
| domains | 模板 | 从 json/dataType.json 加载 |
| dataTypeMapping | 模板 | 从 json/dataType.json 加载 |
| entities | 双向同步 | MD 表文件 <-> JSON entities |
| dicts | 双向同步 | dicts.md <-> JSON dicts |
| logicEntities | 双向同步 | 表文件 "逻辑实体" 区块 <-> JSON logicEntities |
| views | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| viewGroups | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| diagrams | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| graphCanvas | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| relations | JSON 保留 | 空数组（无物理外键原则） |
| standardFields | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| namingRules | JSON 保留 | md2pdma 从旧 JSON 原样保留 |
| dbConns / dbConn | 模板 | 空数组 |

## 2. Entity 属性

| entity 属性 | 策略 | MD 来源 | 说明 |
|---|---|---|---|
| id | 派生 | `Table_{module}_{defKey}` | 由 defKey 确定性生成 |
| defKey | 双向同步 | H1 标题 `# {defKey} -- {defName}` | 表名 |
| defName | 双向同步 | H1 标题 | 中文名 |
| comment | 双向同步 | H1 下方描述段落 | 表说明 |
| fields | 双向同步 | "字段定义" 表格 | 核心数据 |
| indexes | 双向同步 | "索引" 表格 | 结构化 7 列 |
| type | 模板 | "P" | 物理表 |
| sysProps | 模板 | `{"nameTemplate": "{defKey}[{defName}]"}` | 固定 |
| headers | 模板 | 空数组（使用全局 headers） | |
| correlations | JSON 保留 | - | 从旧 JSON 保留 |
| properties | JSON 保留 | - | 从旧 JSON 保留 |
| notes | JSON 保留 | - | 从旧 JSON 保留 |

## 3. Field 属性

| field 属性 | 策略 | MD 列 | 说明 |
|---|---|---|---|
| defKey | 双向同步 | 字段代码 | |
| defName | 双向同步 | 显示名称 | |
| comment | 双向同步 | 说明 | |
| domain | 双向同步 | 数据域 | `domains_*` 格式 |
| notNull | 双向同步 | 不空 | MD 中 Y/N -> JSON true/false |
| defaultValue | 双向同步 | 默认值 | MD 中 `-` -> JSON `""` |
| primaryKey | 双向同步 | 主键 | MD 中 Y/N -> JSON true/false |
| autoIncrement | 双向同步 | 自增 | MD 中 Y/N -> JSON true/false |
| type | 双向同步 | 数据类型 | varchar/bigint/datetime 等 |
| len | 双向同步 | 长度 | MD 中 `-` -> JSON `""` |
| scale | 双向同步 | 小数位 | MD 中 `-` -> JSON `""` |
| refDict | 双向同步 | 数据字典 | MD 中 `-` -> JSON `null`（非空字符串） |
| uiHint | 双向同步 | UI建议 | MD 中 `-` -> JSON `null`（非空字符串） |
| id | 派生 | - | `Table_{module}_{table}_{field}` |
| baseType | 派生 | - | 由 domain 的 applyFor 映射 |
| hideInGraph | JSON 保留 | - | 从旧 JSON merge；新字段默认 false（审计字段默认 true） |
| extProps | JSON 保留 | - | 从旧 JSON merge；新字段默认 `{}` |
| attr1-9 | JSON 保留 | - | 从旧 JSON merge；新字段默认 `""` |

## 4. Dict 属性

| dict 属性 | 策略 | MD 来源 | 说明 |
|---|---|---|---|
| id | 派生 | `Dict_{defKey}` | |
| defKey | 双向同步 | H3 标题 `### Dict_{key} -- {name}` | |
| defName | 双向同步 | H3 标题 | |
| sort | 双向同步 | - | 按 dicts.md 中出现顺序 |
| intro | 双向同步 | H3 下方描述（可选） | |
| items[].defKey | 双向同步 | 值 列 | |
| items[].defName | 双向同步 | 名称 列 | |
| items[].sort | 双向同步 | 排序 列 | |
| items[].intro | 双向同步 | 说明 列（可选） | |
| items[].parentKey | 双向同步 | - | 多数字典无层级，默认 `""` |
| items[].enabled | 双向同步 | - | 默认 `true` |
| items[].id | 派生 | `Dict_{dictKey}_{itemKey}` | |
| items[].attr1-3 | JSON 保留 | - | 从旧 JSON merge |

## 5. Index 属性

| index 属性 | 策略 | MD 列 | 说明 |
|---|---|---|---|
| name | 双向同步 | 索引名 | |
| isUnique | 双向同步 | 唯一 | Y/N |
| fields | 双向同步 | 字段 | 逗号分隔多字段 |
| fieldDefKey + ascOrDesc | 双向同步 | 字段 + 排序 | ASC/DESC |
| 类型 | 双向同步 | 类型 | PRIMARY KEY / INDEX |
| 条件 | 双向同步 | 条件 | WHERE 子句（partial index） |
| 说明 | 双向同步 | 说明 | |

## 6. LogicEntity 属性

| logicEntity 属性 | 策略 | MD 来源 | 说明 |
|---|---|---|---|
| id | 派生 | `Logic_{defKey}` | |
| defKey | 双向同步 | H3 标题 `### LogicEntity: {defKey}` | |
| defName | 双向同步 | H3 标题后说明 | |
| fields | 双向同步 | 逻辑实体表格（4 列） | |
| fields[].id | 派生 | `Logic_{entity}_{field}` | |
| fields[].baseType | 派生 | 由 domain 映射 | |

## 7. domain -> baseType 映射表

md2pdma 自动派生 baseType 时使用：

| domain | baseType |
|---|---|
| domains_Id | dataType_long |
| domains_ApplyNo | dataType_string |
| domains_Code | dataType_string |
| domains_LongCode | dataType_string |
| domains_LinkUrl | dataType_string |
| domains_JsonData | dataType_Json |
| domains_Title | dataType_chsString |
| domains_ShortTitle | dataType_chsString |
| domains_LongTitle | dataType_chsString |
| domains_DescText | dataType_largeText |
| domains_Status | dataType_smallInt |
| domains_BitStatus | dataType_int |
| domains_Boolean | dataType_bit |
| domains_Int | dataType_int |
| domains_Count | dataType_long |
| domains_Amount | dataType_double |
| domains_Percent | dataType_double |
| domains_Double | dataType_double |
| domains_Money | dataType_double |
| domains_LongMoney | dataType_double |
| domains_DateTime | dataType_date |
