# 字段表 7 列规范

请求参数（Path/Query/Header/Body）和响应（Response 200）字段统一用 7 列表，列顺序与列名不可改。

---

## 1 7 列定义

```markdown
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
```

| 列 | 含义 | 详见节 |
|---|---|---|
| 字段路径 | jsonpath 风格的字段定位 | 2 |
| 类型 | TypeScript 类型表达 | 3 |
| 必填 | OpenAPI required（"出现性"，非"非空性"）| 4 |
| 描述 | 中文 + 派生规则简注 | 5 |
| 枚举/字典 | 三种取值（`$dict` / `enum` / `-`）| 6 |
| 约束 | OpenAPI / zod 校验关键字（min/max/pattern/format/...）| 7 |
| 示例值 | apifox mock 用 | 8 |

---

## 2 字段路径（jsonpath 写法）

### 2.1 基本规则

- 顶层字段直接写名：`success` / `data` / `errorCode`
- 嵌套对象用点号：`data.items` / `data.pagination.total`
- 数组项用 `[]`：`data.items[]` 表示数组每一项
- 数组项的字段：`data.items[].venueCode`
- 多层嵌套：`data.items[].visitors[].idNoMasked`

### 2.2 何时展开嵌套

**顶层 + 一层嵌套对象必须展开**：
- `data` 顶层必须有
- `data.items` 数组顶层必须有
- `data.items[].xxx` 列表项字段必须列出

**两层及以下嵌套对象**视情况展开：
- 字段数 ≤ 3 个：在父表里继续列（路径 `data.items[].nested.xxx`）
- 字段数 > 3 个：抽到 `schemas.md` 用 `$ref: NestedSchema` 引用，本表只列父字段路径 + 类型

### 2.3 字段路径示例

| 场景 | 字段路径写法 |
|---|---|
| 响应顶层 | `success` / `data` / `errorCode` |
| 列表数组 | `data.items` / `data.items[]` |
| 数组项字段 | `data.items[].orderNo` |
| 对象嵌套 | `data.pagination.total` |
| 数组嵌套 | `data.items[].visitors[].idNoMasked` |
| 请求 Body | `reason` / `visitors[].idNo` / `payment.method` |

---

## 3 类型列（TypeScript 类型表达）

### 3.1 基础类型

| 写法 | 含义 | OpenAPI 映射 |
|---|---|---|
| `string` | 字符串 | type:string |
| `number` | 数值（含 int / decimal）| type:number 或 type:integer（视约束） |
| `boolean` | 布尔 | type:boolean |
| `null` | 空值（独立用极少 / 一般和其他类型联合）| nullable:true |
| `unknown` | 未知 / 占位 | type:object（无具体属性）|

**时间字段**：用 `string` + 约束列 `format:date-time`，**不用 `Date`**（`Date` 在 TypeScript 像对象类型 / 实际约定 ISO 8601 字符串 / 录入歧义）。

例：

```
| paidDate | string\|null | 是 | 支付时间 | - | format:date-time | "2026-04-29T14:30:52Z" |
```

### 3.2 复合类型

| 写法 | 含义 | OpenAPI 映射 |
|---|---|---|
| `string\|null` | 可空字符串（pipe 用 `\|` 转义） | type:string + nullable:true |
| `number\|null` | 可空数值 | type:number + nullable:true |
| `array<T>` | 数组（T 是元素类型） | type:array + items |
| `T\|U` | 联合类型 | oneOf |
| `'literal'` | 字面量类型 | type:string + enum:[literal] |

### 3.3 引用 schema

```markdown
| data.items | array<VenueItem> | 是 | 场馆数组 / `$ref: VenueItem` | - | minItems:0 | - |
```

引用复用 schema 时，类型写 `array<SchemaName>` / `SchemaName`，描述列加 `$ref: SchemaName` 文字标注。详见 `schemas-reuse.md`。

### 3.4 类型与 DB 数据域映射

| API 类型 | DB 数据域（domains_*）| DB 物理类型 |
|---|---|---|
| `string` | Code / Title / ShortTitle / LongTitle / DescText | varchar / text / longtext |
| `string` | LinkUrl / ApplyNo / LongCode | varchar |
| `string` | JsonData（解析后视实际字段类型） | longtext |
| `number` | Id / Count | bigint |
| `number` | Int / Status / BitStatus | int / smallint |
| `number` | Amount / Money / LongMoney / Percent / Double | decimal |
| `boolean` | Boolean | bit |
| `string` (format:date-time) | DateTime | datetime |

详见 `dbdesign skill` §4 数据域定义。

---

## 4 必填列（OpenAPI required / 非 nullable）

`必填` 列对应 OpenAPI `required`（"**出现性**"，非"非空性"）。

### 4.1 请求参数

- `是` = 客户端必传
- `否` = 可选

### 4.2 响应字段（细化规则 / 必读）

- **总是返回**（含值可能为 null）→ `必填: 是` + 类型 `T|null`
- **条件返回**（某场景才出现）→ `必填: 否` + 描述列写触发条件

### 4.3 OpenAPI / TypeScript 含义对照表

| 必填 | 类型 | OpenAPI | TS 表达 | 含义 |
|---|---|---|---|---|
| 是 | `T` | required + 不可 null | `T` | 字段必出现 + 值非 null |
| 是 | `T\|null` | required + nullable | `T \| null` | 字段必出现 + 值可能 null |
| 否 | `T` | optional + 不可 null | `T?` | 字段可能不出现 / 出现时非 null |
| 否 | `T\|null` | optional + nullable | `T? \| null` | 字段可能不出现 / 出现时可能 null |

### 4.4 禁止

**禁止**：响应字段标 `必填: 否` 来表达"值可能 null" — 应该用 `必填: 是 + T|null`。

正确示例（U1 VenueItem）：

```
| data.items[].shortName | string|null | 是 | 短名 / DisplayConfig 解析失败时 null | - | min:1, max:50 | "星河馆" |
```

错误示例（H3 修订前）：

```
| data.items[].shortName | string|null | 否 | 短名（DisplayConfig.shortName）| - | - | "星河馆" |
```

错误后果：codegen 推导出 `shortName?: string | null`（字段可能不存在），与"总是返回"语义不一致。

---

## 5 描述列

### 5.1 描述写作规范

- 中文为主，专有名词保留英文
- 一句话简洁，不重复"必填" / "类型"已表达的信息
- 含派生规则时简注引用：`派生 / 见 conventions 10.1`
- 含业务规则时简注引用：`仅 Status=1 场馆可见 / 见 conventions 6`
- 含字典详解时简注引用：`订单状态 / 见 13.7`
- 条件返回字段必须在描述列写触发条件（H3）

### 5.2 描述列禁止内容

- 不写"必填"（已有列）
- 不写"类型为 string"（已有列）
- 不写完整字典取值（已在"枚举/字典"列）
- 不写完整约束规则（已在"约束"列）
- 不写完整示例（已在"示例值"列）

---

## 6 枚举/字典列（机审钩子）

### 6.1 三种取值

| 取值形式 | 含义 | 例子 |
|---|---|---|
| `$dict: Dict_XXX (N 态)` | DB 字典名 + **数量提示**（取值在 conventions 13） | `$dict: Dict_OrderStatus (6 态)` |
| `enum: [a, b, c]` | API 自定义枚举（数组语法）| `enum: [pending_pay, paid, issued, canceled]` |
| `-` | 非枚举字段 | `-` |

### 6.2 `$dict` 写法详解（H2 数量提示模式）

格式：`$dict: {字典 ID} ({N 态 / 状态数量})`

```
$dict: Dict_OrderStatus (6 态)
$dict: Dict_VenueStatus (3 态)
$dict: Dict_IdType (4 态)
```

**取值集合不在 endpoint 字段表硬编码**，仅在 `conventions.md 13` 维护。endpoint 仅引用字典名 + 数量提示，DB Dict 变更时只改 13 一处。

数量提示作用：
- 人 review endpoint 时知道"这字段有 6 态"，对状态字段密度有快速感知
- 数量变化（5 态 → 6 态）触发同步 / 但不像取值数值漂移那么频繁
- 不影响机审（codex 仅匹配字典名）

### 6.3 `enum: [a, b, c]` 数组语法（L2）

格式：`enum: [{取值列表 / 用 `, ` 分隔}]`

```
enum: [pending_pay, paid, issued, canceling, canceled, refunding, refunded, issue_failed]
enum: [schedule_change, quality, other]
enum: [ticket, card]
```

**为什么数组语法**：枚举值自身可能含 `/`（如 URL / 路径分隔），用 `/` 分隔会歧义。`[a, b, c]` 数组语法兼容机审解析 + apifox 录入。

API 自定义枚举通常出现在：
- 派生字段（如 `displayCode` / `refundSubStatus` / 见 conventions 10）
- 请求参数选项（如 `productType: 'ticket'|'card'`）
- 状态字面量（API 暴露字面量而非 DB 数值）

### 6.4 何时用 `$dict` / 何时用 `enum`

| 场景 | 用法 | 原因 |
|---|---|---|
| 字段值 = DB Status 字段直传（数值）| `$dict: Dict_X (N 态)` | 与 DB 字典一一对应 |
| 字段值 = DB Type 字段直传（字符串）| `$dict: Dict_X (N 态)` | 同上（如 ProductType） |
| 字段值 = 派生（DB 状态 → 字面量）| `enum: [...]` | 字面量是 API 层定义 / 非 DB 直接值 |
| 字段值 = 业务规则枚举（无 DB 字典）| `enum: [...]` | 无 DB 来源 / 仅 API 约定 |
| 数值字段 / 文本字段 / 时间字段 | `-` | 非枚举 |

### 6.5 嵌套数组的字典字段

```markdown
| data.items[].visitors[].idType | number | 是 | 证件类型 | $dict: Dict_IdType (4 态) | - | 1 |
```

数组项的枚举字段照常用 `$dict:` 引用，路径用 `[].` 表达层级。

---

## 7 约束列规范（H5 / OpenAPI 校验关键字）

约束列承载 OpenAPI 3.x / zod 兼容的 validation 关键字，让 codegen / apifox / lint 可机器消费。

### 7.1 三种取值

| 取值形式 | 含义 |
|---|---|
| 单约束 | `min:1` / `max:200` / `pattern:^TKT-` |
| 多约束 | 逗号分隔 `min:1, max:200, pattern:^[\w-]+$` |
| 无约束 | `-` |

### 7.2 支持的约束关键字

**字符串**

| 关键字 | OpenAPI 关键字 | 含义 | 例 |
|---|---|---|---|
| `min:N` | minLength | 最小长度 | `min:1` |
| `max:N` | maxLength | 最大长度 | `max:200` |
| `pattern:regex` | pattern | 正则 | `pattern:^TKT-` / `pattern:^1\d{10}$` |
| `format:X` | format | 格式约束 | `format:date-time` / `format:email` / `format:uuid` / `format:uri` |
| `default:V` | default | 默认值 | `default:""` |

**数值**

| 关键字 | OpenAPI 关键字 | 含义 | 例 |
|---|---|---|---|
| `min:N` | minimum | 最小值 | `min:0` |
| `max:N` | maximum | 最大值 | `max:99999.99` |
| `multipleOf:N` | multipleOf | 倍数约束 | `multipleOf:0.01`（金额精度） |
| `default:V` | default | 默认值 | `default:0` |

**数组**

| 关键字 | OpenAPI 关键字 | 含义 | 例 |
|---|---|---|---|
| `minItems:N` | minItems | 最小元素数 | `minItems:1` |
| `maxItems:N` | maxItems | 最大元素数 | `maxItems:100` |
| `uniqueItems` | uniqueItems | 元素唯一 | `uniqueItems` |

**对象**

| 关键字 | OpenAPI 关键字 | 含义 | 例 |
|---|---|---|---|
| `additionalProperties:false` | additionalProperties | 禁止额外字段 | `additionalProperties:false` |

**修饰符**

| 关键字 | OpenAPI 关键字 | 含义 | 例 |
|---|---|---|---|
| `readOnly` | readOnly | 仅响应（不可写）| `readOnly` |
| `writeOnly` | writeOnly | 仅请求（不在响应）| `writeOnly` |

### 7.3 复杂约束（不在约束列）

约束列**只承载单字段 OpenAPI 关键字**。以下场景放 endpoint 末尾 `#### 复杂校验` 可选节：

- 跨字段约束（`paidDate ≤ issuedDate`）
- 跨字段联合（`refundType=full → refundAmount = totalAmount`）
- 多行 pattern（含多个 lookahead）
- oneOf 联合校验（`payment` is `WechatPayment | AliPayment | UnionPayPayment` discriminated by `method`）

### 7.4 约束列示例

```markdown
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| skuCode | string | 是 | SKU 编码 | - | min:24, max:50, pattern:^SKU- | `"SKU-..."` |
| quantity | number | 是 | 购买数量 | - | min:1, max:10, multipleOf:1 | `2` |
| visitors | array<VisitorPlain> | 是 | 游客列表 | - | minItems:1, maxItems:10 | - |
| visitors[].idNoPlain | string | 是 | 身份证 | - | pattern:^\d{17}[\dX]$ | `"110000199001010000"` |
| visitors[].phonePlain | string | 是 | 手机 | - | pattern:^1\d{10}$ | `"13800000000"` |
| reasonCode | string | 否 | 原因码 | enum: [schedule_change, quality, other] | default:other | `"schedule_change"` |
| createdDate | string | 是 | 创建时间 | - | format:date-time | `"2026-04-29T14:30:52Z"` |
| email | string\|null | 是 | 邮箱 | - | format:email, max:200 | `"user@example.com"` |
```

---

## 8 ts type 附录规则

字段表覆盖**顶层 + 一层嵌套**；更深层嵌套用 ts type 块作为附录，紧跟字段表后：

```markdown
完整 type 附录：
\`\`\`ts
type VenueListResponse = {
  success: true;
  data: { items: Array<VenueItem> };
};
\`\`\`
```

ts type 块作用：
- 让协作者一眼看完整结构（无需翻 schemas.md）
- 给 apifox 录入时的"对照参考"
- 但**不替代字段表**（字段表是机审主体）

---

## 9 字段表常见错误

| 错误 | 错误示例 | 正确示例 |
|---|---|---|
| 列顺序乱 | 类型在第 1 列 | 字段路径在第 1 列 |
| 缺约束列 | 6 列字段表 | 7 列字段表 |
| 状态字段无字典 | `status / number / 是 / 状态 / - / - / 20` | `status / number / 是 / 状态 / $dict: Dict_OrderStatus (6 态) / - / 20` |
| 字典硬编码取值 | `$dict: Dict_OrderStatus (10/20/30/40/50/60)` | `$dict: Dict_OrderStatus (6 态)` |
| 派生字段无 10 引用 | `displayCode / string / 是 / 展示码 / enum: [...] / - / "paid"` | `displayCode / string / 是 / 派生 见 conventions 10.1 / enum: [...] / - / "paid"` |
| 用纯 ts type 无字段表 | 仅 \`\`\`ts type X = ...\`\`\` | 字段表 + ts type 附录 |
| 类型列描述含可空 | `string nullable` | `string\|null` |
| 类型用 Date | `Date` | `string` + 约束 `format:date-time` |
| pipe 未转义 | `string|null` | `string\|null` |
| 数组未标元素类型 | `array` | `array<VenueItem>` / `array<string>` |
| 复用 schema 重复定义 | 每 endpoint 列全部 VenueItem 字段 | endpoint 用 `array<VenueItem>` + `$ref:` 引用 |
| 示例值缺失 | 示例值列空 | 示例值列必填（apifox mock 依赖）|
| 字段路径用驼峰 | `dataItems.venueCode` | `data.items[].venueCode` |
| `必填:否` 表达可空 | `string\|null / 必填:否` 表"总是返回但可能 null" | `string\|null / 必填:是` |
| 时间字段约束缺失 | `paidDate / string\|null / 是 / 支付时间 / - / - / "2026-04-29..."` | `paidDate / string\|null / 是 / 支付时间 / - / format:date-time / "2026-04-29..."` |
| enum 用 / 分隔 | `enum: a/b/c` | `enum: [a, b, c]` |

---

## 10 checklist：字段表撰写自检

### 10.1 结构
- [ ] 7 列固定（路径 / 类型 / 必填 / 描述 / 枚举字典 / 约束 / 示例值）
- [ ] 字段路径用 jsonpath 风格
- [ ] 顶层 + 一层嵌套展开，深层抽 schema
- [ ] 类型用 ts 表达（含 `\|null` / `array<T>` / 联合）
- [ ] 时间字段用 `string` + `format:date-time`，不用 `Date`

### 10.2 必填 / nullable（H3）
- [ ] 响应字段总是返回 + 可空值 → `必填:是 + T|null`
- [ ] 响应字段条件返回 → `必填:否 + 描述列写触发条件`
- [ ] **禁止** `string|null + 必填:否` 表"总是返回但可能 null"

### 10.3 枚举 / 字典（H2 / L2）
- [ ] 状态字段在"枚举/字典"列引用 `$dict: Dict_X (N 态)` 或 `enum: [a, b, c]`
- [ ] `$dict` 用数量提示，不硬编码取值（取值仅在 conventions 13）
- [ ] `enum` 用数组语法 `[a, b, c]`，不用 `a/b/c`
- [ ] 派生字段描述列引用 `conventions 10.X`

### 10.4 约束（H5）
- [ ] 字符串字段含 `min` / `max` / `pattern` / `format` 任一（视情况）
- [ ] 数值字段含 `min` / `max` / `multipleOf` 任一（视情况）
- [ ] 数组字段含 `minItems` / `maxItems`（视情况）
- [ ] 时间字段必含 `format:date-time`
- [ ] PII 字段（手机 / 身份证）必含 `pattern`
- [ ] 复杂约束放 endpoint `#### 复杂校验` 节

### 10.5 业务编码 / PII / 示例
- [ ] 业务编码字段示例值含正确前缀（`VEN-` / `SPU-` / `SKU-` / `TKT-` / ...）
- [ ] PII 字段示例值用明显测试域（`13800000000` / `110000199001010000`）
- [ ] 嵌套用 ts type 附录补充
- [ ] schema 复用用 `$ref:` 引用
