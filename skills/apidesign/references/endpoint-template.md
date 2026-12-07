# endpoint 11 节强模板规范

每个 endpoint 必须按 11 节顺序、缺项明示"（无）"。本文档给出**完整模板** + **U1 完整示例**（无状态字段）+ **U5 含状态字段节选** + **U7 custom-action 节选**。

非 JSON CRUD 场景（webhook / 文件上传 / SSE / batch / async-job 等）的扩展模板见 `extended-endpoint-templates.md`。

---

## 1 11 节顺序（不可变）

```
顶部 blockquote (3-4 行)
  ↓
**Path Params       — 表 / 7 列 / 缺写"（无）"**
**Query Params      — 表 / 7 列 / 缺写"（无）"**
**Headers           — 表 / 7 列 / 仅写非全局 Header / 全局引用 conventions 1**
**Body              — 表 / 7 列 + ts type 附录 / 缺写"（无）"**
**Response 200      — 表 / 7 列 + ts type 附录**
**Response 4xx/5xx  — 表 / 4 列（HTTP / 业务码 / 描述 / 触发场景）**
  ↓
**处理流程          — 有序列表 / ≤8 步 / 多则 mermaid**
**关联 DB 表        — 表 / 4 列（表 / 操作 / 涉及字段 / 引用字典）**
**字段来源          — 表 / 4 列（API 字段 / DB 字段 / 派生规则 / 标签）**
**测试要点          — 列表 / happy / 错误 / 边界 3 条强制**
```

可选附加节（按需 / 不强制）：

```
**复杂校验          — 跨字段时序 / 多行 pattern / oneOf 联合校验等无法塞约束列的复杂规则**
```

---

## 2 顶部 blockquote 3 行规范

```
> **{Method}** `{Path}` | **operationId**: `{operationId}` | **Tags**: {分组} | **Auth**: {方案} [| **Content-Type**: {非 application/json 时显式标}]
> **Resource**: `{ResourceName}`（中文名）| **Operation**: {operation_kind} | **Idempotent**: {是/是（Idempotency-Key TTL）/否} | **Cacheable**: {是（TTL）/ 否}
> **Summary**: {一句话用途}
```

**Content-Type 默认 `application/json` 省略**。仅 multipart-upload / binary-download / SSE / 文件流等场景显式标记。

废弃时加第 4 行：

```
> **Deprecated**: true / 替代 endpoint: `{newOperationId}`
```

字段语义详见 `restful-elements.md`。

---

## 3 表头模板（可复制粘贴）

### Path / Query / Header / Body 字段表（7 列）

```markdown
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
```

### Response 200 字段表（同上 7 列）

```markdown
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
```

### Response 4xx/5xx 错误码表（4 列）

```markdown
| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
```

### 关联 DB 表（4 列）

```markdown
| 表 | 操作 | 涉及字段 | 引用字典 |
|---|---|---|---|
```

### 字段来源（4 列）

```markdown
| API 字段 | DB 字段 / 来源 | 派生规则 | 标签 |
|---|---|---|---|
```

标签取值：`DB`（直接映射） / `JSON`（JSON 字段提取） / `Derived`（派生 / 引用 conventions 10） / `Const`（常量） / `Computed`（计算）。

---

## 4 U1 完整示例（无状态字段 / 最简形态）

```markdown
### GET `/api/venues` — 场馆列表

> **GET** `/api/venues` | **operationId**: `listVenues` | **Tags**: 场馆 / 用户端 | **Auth**: 用户 Token 可选
> **Resource**: `Venue`（场馆）| **Operation**: list | **Idempotent**: 是 | **Cacheable**: 是（短 TTL / 1 min CDN）
> **Summary**: 为首页场馆筛选提供可售场馆列表

**Path Params**
（无）

**Query Params**
（无）

**Headers**
全局 Authorization 见 conventions 1.4（无 endpoint 私有 Header）。

**Body**
（无）

**Response 200**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| success | boolean | 是 | 固定 true | - | - | `true` |
| data.items | array<VenueItem> | 是 | 场馆数组 / `$ref: VenueItem` | - | - | - |
| data.items[].venueCode | string | 是 | 业务编码 / VEN- 前缀 | - | min:24, max:50, pattern:^VEN- | `"VEN-20260429T143052-A4F2"` |
| data.items[].venueName | string | 是 | 场馆全名 | - | min:1, max:200 | `"星河文化中心"` |
| data.items[].shortName | string\|null | **是** | 短名 / DisplayConfig.shortName 解析失败时 null | - | min:1, max:50 | `"星河馆"` |
| data.items[].address | string\|null | **是** | 地址 / 同上 | - | min:1, max:500 | `"示例市示例区文化大道 1 号"` |
| data.items[].phone | string\|null | **是** | 电话 / 同上 | - | pattern:^[\d-]+$ | `"010-0000-0000"` |

完整 type 附录：

```ts
type VenueListResponse = { success: true; data: { items: Array<VenueItem> } };
```

> 注：`shortName` / `address` / `phone` **总是返回**（必填:是），值可能为 null（类型 `string|null`）— 区别于 `必填:否`（条件不返回）。

> 状态隔离：用户端响应不带 `status` 字段，默认仅返回 `Status=1` 场馆（隔离在 BFF 层）；管理后台 A1 才返回 `status`。

**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | auth-021 | 用户 Token 无效 | 携带 token 但解码失败（仅 token 提供时校验）|
| 500 | internal-001 | 服务端异常 | DB 查询异常 |

**处理流程**

1. 查询 `TKT_Venue` 表
2. 过滤 `Status=1`（B7' 软删走 -100 / 下线走 2）
3. 按 `CreatedDate DESC` 排序
4. 提取 `DisplayConfig` JSON 字段（shortName / address / phone）
5. 不暴露任何 `Provider*` 字段（仅管理后台 A1 可见）

**关联 DB 表**

| 表 | 操作 | 涉及字段 | 引用字典 |
|---|---|---|---|
| TKT_Venue | SELECT | VenueCode, VenueName, DisplayConfig, Status, CreatedDate | Dict_VenueStatus |

**字段来源**

| API 字段 | DB 字段 / 来源 | 派生规则 | 标签 |
|---|---|---|---|
| data.items[].venueCode | TKT_Venue.VenueCode | 直接映射 | DB |
| data.items[].venueName | TKT_Venue.VenueName | 直接映射 | DB |
| data.items[].shortName | TKT_Venue.DisplayConfig.shortName | JSON 提取 / 解析失败 → null | JSON |
| data.items[].address | TKT_Venue.DisplayConfig.address | JSON 提取 / 同上 | JSON |
| data.items[].phone | TKT_Venue.DisplayConfig.phone | JSON 提取 / 同上 | JSON |

**测试要点**

- **happy**: 存在 `Status=1` 场馆返回 items / 不含 `provider*` / DisplayConfig 解析正确
- **错误**: DB 异常返回 `internal-001`
- **边界**: 无在售场馆返回空数组 / DisplayConfig=`{}` 时 shortName/address/phone 全 null（必出但值 null）
- **状态隔离**: `Status=2/-100` 数据不出现在用户端响应（管理后台 A1 验证）
```

---

## 5 含状态字段 endpoint 关键节示例（U5 节选）

```markdown
### 3.5 GET `/api/orders/my` — 我的订单列表

> **GET** `/api/orders/my` | **operationId**: `listMyOrders` | **Tags**: 订单 / 用户端 | **Auth**: 用户 Token 必须
> **Resource**: `Order`（订单）| **Operation**: list | **Idempotent**: 是 | **Cacheable**: 否（用户私有数据）
> **Summary**: 当前登录用户的订单列表（含派生 displayCode / refundSubStatus）

...（中略 Path/Query/Header/Body）...

**Response 200**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| success | boolean | 是 | 固定 true | - | - | `true` |
| data.items | array<OrderListItem> | 是 | 订单数组 / `$ref: OrderListItem` | - | - | - |
| data.items[].orderNo | string | 是 | 订单号 / TKT- 前缀 | - | min:27, max:50, pattern:^TKT- | `"TKT-20260429T143052456-C3D1"` |
| data.items[].status | number | 是 | DB 状态数值 | $dict: Dict_OrderStatus (6 态) | - | `20` |
| data.items[].displayCode | string | 是 | 派生展示码 / 见 conventions 10.1 | enum: [pending_pay, paid, issued, canceling, canceled, refunding, refunded, issue_failed] | - | `"paid"` |
| data.items[].refundSubStatus | string\|null | **否** | **仅退款流程订单返回** / 派生 见 conventions 10.2 | enum: [pending_approve, approved, provider_submitted, payback_confirmed, wechat_paid_back] | - | `null` |
| data.items[].totalAmount | number | 是 | 应付总金额 / 元 | - | min:0, max:99999.99, multipleOf:0.01 | `268.00` |
| data.items[].paidDate | string\|null | 是 | 支付时间（未支付订单值 null）| - | format:date-time | `"2026-04-29T14:30:52Z"` |
```

注意三种"枚举/字典"列对比：
- `status` → `$dict: Dict_OrderStatus (6 态)` — DB 字典名 + 数量提示（取值集中维护在 conventions 13.7）
- `displayCode` → `enum: [pending_pay, ...]` — API 自定义派生枚举（数组语法）
- `totalAmount` → `-` — 非枚举字段

注意 required vs nullable 对比：
- `paidDate: string|null` + `必填:是` — 总是返回 / 未支付时值 null
- `refundSubStatus: string|null` + `必填:否` — **仅退款流程订单**返回 / 非退款订单字段不存在

---

## 6 custom-action endpoint 示例（U7 / 含 Idempotency-Key）

```markdown
### 3.7 POST `/api/orders/{orderNo}/refund-apply` — 申请退款

> **POST** `/api/orders/{orderNo}/refund-apply` | **operationId**: `applyOrderRefund` | **Tags**: 订单 / 退款 / 用户端 | **Auth**: 用户 Token 必须
> **Resource**: `Order`（子动作 refund-apply）| **Operation**: custom-action | **Idempotent**: 是（Idempotency-Key 24h） | **Cacheable**: 否
> **Summary**: 用户发起整单退款申请（仅 Status=20/30 可用）

**Path Params**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| orderNo | string | 是 | 订单号 / TKT- 前缀 | - | min:27, max:50, pattern:^TKT- | `"TKT-20260429T143052456-C3D1"` |

**Query Params**
（无）

**Headers**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| Idempotency-Key | string | 是 | 幂等键 / 24h TTL / 见 conventions 4 | - | min:32, max:64 | `"550e8400-e29b-41d4-a716-446655440000"` |

**Body**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| reason | string | 是 | 退款原因 | - | min:1, max:200 | `"行程变更"` |
| reasonCode | string | 否 | 原因码 | enum: [schedule_change, quality, other] | default:other | `"schedule_change"` |

**Response 200**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| success | boolean | 是 | true | - | - | `true` |
| data.refundFlowCode | string | 是 | 退款流水号 | - | pattern:^RFD- | `"RFD-20260429T143052456-X1Y2"` |
| data.estimatedDays | number | 是 | 预计退款到账天数 | - | min:1, max:30 | `7` |

**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 400 | idempotency-001 | Idempotency-Key 缺失 | Headers 未传 Idempotency-Key |
| 409 | idempotency-002 | Idempotency-Key 冲突 | 同 key 不同 body / 服务器拒绝 |
| 200 | idempotency-003 | Replay 命中（不是错误）| 同 key 同 body / 返回原响应 / 仅 log 标记 |
| 401 | auth-021 | 用户 Token 无效 | （全局 2.2）|
| 404 | order-001 | 订单不存在 | orderNo 不存在 / 不属于当前用户 / 已软删 |
| 422 | order-002 | 订单状态不允许 | Status ∉ {20, 30} |
| 422 | refund-003 | 退款原因必填 | reason 为空 |
| 422 | validation-001 | 参数验证失败 | zod 校验失败 |
| 500 | internal-001 | 服务端异常 | DB / 外部票务接口 / 未捕获 |
```

custom-action 关键点：
- `Operation`: custom-action
- `Idempotent`: **是（Idempotency-Key 24h）** — 业务幂等通过 key 实现，不写"否"
- 路径用子动作风格 `/{resource}/{id}/{action}`
- operationId 用 `{动词}{Resource}` 格式（`applyOrderRefund` / `initOrderPayment` / `issueOrder`）
- Headers 表必含 `Idempotency-Key`
- Response 4xx/5xx 必含 `idempotency-001/002/003` 三类场景

---

## 7 复杂校验节示例（仅复杂约束时启用）

当字段表"约束"列无法表达时（跨字段 / 多行 pattern / oneOf 联合）启用 `#### 复杂校验` 可选节：

```markdown
**复杂校验**

- **跨字段时序**：`paidDate` 必须 ≤ `issuedDate`（业务时序：先支付后出票）
- **跨字段联合**：`refundType=full` → `refundAmount` 必须等于 `totalAmount`；`refundType=partial` → `refundAmount` < `totalAmount`
- **多行 pattern**：`address` 满足 `^(?=.*省)(?=.*市)(?=.*区).{10,200}$`（含"省/市/区"字样且 10-200 字）
- **oneOf**：`payment` 字段是 `WechatPayment | AliPayment | UnionPayPayment`（discriminated by `method`）
```

---

## 8 checklist：endpoint 撰写后自检

### 8.1 模板结构
- [ ] 顶部 blockquote 3 行（含 operationId / Resource / Operation / Idempotent / Cacheable / Summary）
- [ ] Content-Type 仅非默认时显式标记（默认 application/json 省略）
- [ ] 11 节顺序完整（缺项写"（无）"）
- [ ] Path / Query / Header / Body 4 节独立 / 不合并

### 8.2 字段表（7 列）
- [ ] 字段表 7 列固定（路径 / 类型 / 必填 / 描述 / 枚举字典 / 约束 / 示例值）
- [ ] 状态字段在"枚举/字典"列引用 `$dict: Dict_* (N 态)` 或 `enum: [a, b, c]`
- [ ] 约束列写法符合 field-table-spec 7 约束语法
- [ ] required vs nullable 区分：总是返回 + 可空值 → `必填:是 + T|null`；条件返回 → `必填:否 + 描述触发条件`

### 8.3 错误码 / 业务幂等
- [ ] Response 4xx/5xx 用 4 列错误码表
- [ ] POST + 业务幂等 → `Idempotent: 是（Idempotency-Key TTL）`
- [ ] 业务幂等 endpoint 必含 `idempotency-001/002/003` 三类场景

### 8.4 关联 / 来源
- [ ] 关联 DB 表节含"引用字典"列
- [ ] 字段来源标签 ∈ {DB, JSON, Derived, Const, Computed}
- [ ] 派生字段引用 `conventions 10.X`

### 8.5 嵌套 / 复用
- [ ] 嵌套结构：顶层字段表 + ts type 附录（不能仅 ts type）
- [ ] 复用 schema：用 `$ref: SchemaName` 文字引用（不重复定义）

### 8.6 测试 / 复杂校验
- [ ] 测试要点 happy / 错误 / 边界 3 条
- [ ] 复杂校验（如有）写入可选 `#### 复杂校验` 节

---

## 9 参考

- `field-table-spec.md` — 字段表 7 列详细规范（含约束列）
- `status-binding.md` — 状态字段引用规则
- `restful-elements.md` — RESTful 4 元素 + operationId + Content-Type
- `error-code-conventions.md` — 错误码命名 + idempotency- 三类
- `schemas-reuse.md` — `$ref:` 引用写法
- `extended-endpoint-templates.md` — webhook / multipart / binary / SSE / batch / async-job / long-poll 扩展模板
- `apifox-import-checklist.md` — 每节对应 apifox 哪个面板
