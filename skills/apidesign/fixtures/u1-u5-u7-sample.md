<!--
fixture 来源说明：
U1（完整）与 U7（完整）逐字节抽取自 references/endpoint-template.md 第 4 节与第 6 节代码块，未作任何修改。
U5 在源文档中是"节选"（`references/endpoint-template.md` 第 5 节仅给出顶部 blockquote + Response 200，
Path/Query/Header/Body/4xx/处理流程/关联DB表/字段来源/测试要点部分原文写"（中略）"）。
为得到可被 md2openapi.py 完整解析的 11 节 endpoint，本 fixture 在保留源文给出内容（blockquote 全部 3 行 +
Response 200 表格 + 表后两段"注意"说明）逐字不改的前提下，按 U1/U7 同款风格补全了源文省略的其余小节。
补全部分不属于源文档摘录，仅用于让自检脚本具备一个"含状态字段 + $dict + $ref"的完整可解析样本。
-->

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

---

### GET `/api/orders/my` — 我的订单列表

> **GET** `/api/orders/my` | **operationId**: `listMyOrders` | **Tags**: 订单 / 用户端 | **Auth**: 用户 Token 必须
> **Resource**: `Order`（订单）| **Operation**: list | **Idempotent**: 是 | **Cacheable**: 否（用户私有数据）
> **Summary**: 当前登录用户的订单列表（含派生 displayCode / refundSubStatus）

**Path Params**
（无）

**Query Params**

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| page | number | 否 | 页码 / 从 1 开始 | - | min:1, default:1 | `1` |
| pageSize | number | 否 | 每页条数 | - | min:1, max:100, default:20 | `20` |

**Headers**
全局 Authorization 见 conventions 1.4（无 endpoint 私有 Header）。

**Body**
（无）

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

注意三种"枚举/字典"列对比：
- `status` → `$dict: Dict_OrderStatus (6 态)` — DB 字典名 + 数量提示（取值集中维护在 conventions 13.7）
- `displayCode` → `enum: [pending_pay, ...]` — API 自定义派生枚举（数组语法）
- `totalAmount` → `-` — 非枚举字段

注意 required vs nullable 对比：
- `paidDate: string|null` + `必填:是` — 总是返回 / 未支付时值 null
- `refundSubStatus: string|null` + `必填:否` — **仅退款流程订单**返回 / 非退款订单字段不存在

**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | auth-021 | 用户 Token 无效 | 携带 token 但解码失败 |
| 500 | internal-001 | 服务端异常 | DB 查询异常 |

**处理流程**

1. 从 Token 解析当前用户 UserId
2. 查询 `OMS_OrderInfo` 表 `WHERE UserId=? AND Status<>-100`
3. 按 `CreatedDate DESC` 分页
4. 按 conventions 10.1 派生 `displayCode`
5. 按 conventions 10.2 派生 `refundSubStatus`（仅退款流程订单）

**关联 DB 表**

| 表 | 操作 | 涉及字段 | 引用字典 |
|---|---|---|---|
| OMS_OrderInfo | SELECT | OrderNo, Status, TotalAmount, PaidDate, CreatedDate | Dict_OrderStatus |

**字段来源**

| API 字段 | DB 字段 / 来源 | 派生规则 | 标签 |
|---|---|---|---|
| data.items[].orderNo | OMS_OrderInfo.OrderNo | 直接映射 | DB |
| data.items[].status | OMS_OrderInfo.Status | 直接映射 | DB |
| data.items[].displayCode | OMS_OrderInfo.Status | 派生 / 见 conventions 10.1 | Derived |
| data.items[].refundSubStatus | SharedMall.Orders_PayLog.LogContent | 派生 / 见 conventions 10.2 | Derived |
| data.items[].totalAmount | OMS_OrderInfo.TotalAmount | 直接映射 | DB |
| data.items[].paidDate | OMS_OrderInfo.PaidDate | 直接映射 | DB |

**测试要点**

- **happy**: 当前用户存在多笔订单，按 CreatedDate DESC 分页返回，displayCode/refundSubStatus 派生正确
- **错误**: DB 异常返回 `internal-001`
- **边界**: 无订单返回空数组 / 非退款订单 `refundSubStatus` 字段不出现

---

### POST `/api/orders/{orderNo}/refund-apply` — 申请退款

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

**处理流程**

1. 校验 Idempotency-Key（缺失 / 冲突 / replay 三分支）
2. 查询订单并校验归属与状态 `Status ∈ {20, 30}`
3. 写入退款流水 `OMS_RefundFlow`
4. 调用外部票务接口发起退款
5. 返回退款流水号与预计到账天数

**关联 DB 表**

| 表 | 操作 | 涉及字段 | 引用字典 |
|---|---|---|---|
| OMS_OrderInfo | SELECT/UPDATE | OrderNo, Status | Dict_OrderStatus |
| OMS_RefundFlow | INSERT | RefundFlowCode, OrderNo, Reason, ReasonCode | - |

**字段来源**

| API 字段 | DB 字段 / 来源 | 派生规则 | 标签 |
|---|---|---|---|
| data.refundFlowCode | OMS_RefundFlow.RefundFlowCode | 生成 / RFD- 前缀 | Computed |
| data.estimatedDays | Const | 固定策略值 | Const |

**测试要点**

- **happy**: Status=20/30 订单发起退款成功，返回退款流水号
- **错误**: Status 不在 {20,30} 返回 `order-002`；reason 为空返回 `refund-003`
- **边界**: Idempotency-Key 缺失 / 冲突 / replay 命中三类场景均覆盖
