<!--
fixture 来源说明：
本文件不是从 endpoint-template.md 提取，是按 references/schemas-reuse.md 第 6 节的 schema 字段表规范
（与 endpoint 字段表一致的 7 列）新构造的最小 components.schemas 样本，用于让 u1-u5-u7-sample.md 中
U1（`$ref: VenueItem`）与 U5（`$ref: OrderListItem`）的 $ref 引用可被 md2openapi.py 实际解析成功。
VenueItem 字段取自 references/schemas-reuse.md 3.1 示例（逐字节一致）；OrderListItem 字段取自
u1-u5-u7-sample.md 中 U5 Response 200 表的 items[] 子字段集合（保持字段定义一致以使 $ref 语义自洽）。
另附最小 `ErrorBody`，供 4xx/5xx 响应 `$ref` 使用，避免转换脚本自动占位告警。
-->

### 3.1 VenueItem（用户端）

**用途**：场馆列表项 / **引用 endpoint**：U1 listVenues

**字段来源**：来自 TKT_Venue 表（示例见同仓库 dbdesign/fixtures/TKT_Venue.md）

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| venueCode | string | 是 | 业务编码 / VEN- 前缀 | - | min:24, max:50, pattern:^VEN- | `"VEN-20260429T143052-A4F2"` |
| venueName | string | 是 | 场馆全名 | - | min:1, max:200 | `"星河文化中心"` |
| shortName | string\|null | 是 | 短名（DisplayConfig.shortName / 解析失败时 null）| - | min:1, max:50 | `"星河馆"` |
| address | string\|null | 是 | 地址（DisplayConfig.address）| - | min:1, max:500 | `"示例市示例区文化大道 1 号"` |
| phone | string\|null | 是 | 电话（DisplayConfig.phone）| - | pattern:^[\d-]+$ | `"010-0000-0000"` |

完整 type：

```ts
type VenueItem = {
  venueCode: string;
  venueName: string;
  shortName: string | null;
  address: string | null;
  phone: string | null;
};
```

> 注：`VenueItem` 是**用户端**专用 schema，不含 `status` / `providerXxx` 字段。管理后台用 `VenueAdminItem` / `VenueAdminDetail`。

---

### 3.7 OrderListItem（用户端）

**用途**：订单列表项 / **引用 endpoint**：U5 listMyOrders

**字段来源**：来自 OMS_OrderInfo 表

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| orderNo | string | 是 | 订单号 / TKT- 前缀 | - | min:27, max:50, pattern:^TKT- | `"TKT-20260429T143052456-C3D1"` |
| status | number | 是 | DB 状态数值 | $dict: Dict_OrderStatus (6 态) | - | `20` |
| displayCode | string | 是 | 派生展示码 / 见 conventions 10.1 | enum: [pending_pay, paid, issued, canceling, canceled, refunding, refunded, issue_failed] | - | `"paid"` |
| refundSubStatus | string\|null | 否 | 仅退款流程订单返回 / 派生 见 conventions 10.2 | enum: [pending_approve, approved, provider_submitted, payback_confirmed, wechat_paid_back] | - | `null` |
| totalAmount | number | 是 | 应付总金额 / 元 | - | min:0, max:99999.99, multipleOf:0.01 | `268.00` |
| paidDate | string\|null | 是 | 支付时间（未支付订单值 null）| - | format:date-time | `"2026-04-29T14:30:52Z"` |

完整 type：

```ts
type OrderListItem = {
  orderNo: string;
  status: number;
  displayCode: string;
  refundSubStatus: string | null;
  totalAmount: number;
  paidDate: string | null;
};
```

---

### ErrorBody（跨端共通）

**用途**：4xx/5xx 统一错误体 / **引用**：各 endpoint Response 4xx/5xx

**字段来源**：约定字段（非某一张业务表）；业务码取值见 `references/error-code-conventions.md`

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| success | boolean | 是 | 固定 false | - | - | `false` |
| code | string | 是 | 业务码 | - | min:1, max:64 | `"order-002"` |
| message | string | 是 | 错误描述 | - | min:1, max:200 | `"订单状态不允许"` |

完整 type：

```ts
type ErrorBody = {
  success: false;
  code: string;
  message: string;
};
```
