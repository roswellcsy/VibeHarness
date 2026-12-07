# components.schemas 复用规范

跨 endpoint 复用的数据模型抽到 `api-design/共通/schemas.md`，endpoint 内用 `$ref:` 文字引用，不重复字段定义。

---

## 1 设计目标

- DRY for API：同一资源在多个 endpoint 出现时不重复定义字段
- codex 审核单点：字段一致性 / 类型一致性 / 加密标注一致性
- apifox 友好：直接对应 OpenAPI components.schemas（apifox 数据模型面板）
- **跨端权限隔离**：用户端 / 管理后台不共用 schema（拆 `XxxItem` / `XxxAdminItem`）

---

## 2 何时抽 schema

### 2.1 抽取触发条件

满足任一即抽：

- 同一资源对象在 ≥ 2 个 endpoint 出现
- 资源对象字段数 ≥ 5（避免重复 5+ 行表）
- 资源对象有特殊字段（PII 加密 / 派生字段 / 复杂嵌套）
- 跨端权限差异（用户端 vs 管理后台字段不同 → 拆 `XxxItem` / `XxxAdminItem`）

### 2.2 不抽取场景

- 资源对象仅 1 个 endpoint 用 / 字段数 ≤ 4 → 直接 inline 在 endpoint 字段表
- 一次性请求体（如 `applyOrderRefund` 的 request body）不抽（仅 1 处用 / 易读）

---

## 3 命名约定

### 3.1 后缀约定

| 后缀 | 含义 | 例 |
|---|---|---|
| `Item` | 列表项（精简字段 / 列表 endpoint 用 / 用户端可见）| `VenueItem` / `OrderListItem` / `SpuListItem` |
| `Detail` | 详情（完整字段 / 详情 endpoint 用 / 用户端可见）| `OrderDetail` / `SpuDetail` |
| `AdminItem` | 管理后台列表项（含管理字段如 status / providerXxx）| `VenueAdminItem` / `SpuAdminItem` |
| `AdminDetail` | 管理后台详情 | `VenueAdminDetail` / `OrderAdminDetail` |
| `Plain` | 解密版（PII 明文 / 仅二次鉴权暴露） | `VisitorPlain` |
| `Masked` | 脱敏版（默认） | `VisitorMasked` |
| `Row` | 行项 / 子记录（订单行项 / 退款记录） | `OrderItemRow` / `RefundFlowRow` |
| `Node` | 树节点（含 children）| `CategoryNode` |
| 无后缀 | 通用 schema | `Pagination` / `Address` |

### 3.2 命名规则

- PascalCase
- 名词为主（资源名）/ 不带动词
- 避免泛名（如 `Data` / `Object` / `Entity`）

### 3.3 命名示例

| schema 名 | 端 | 用途 |
|---|---|---|
| `VenueItem` | 用户端 | 场馆列表项（U1）|
| `VenueAdminItem` | 管理后台 | 场馆列表项 + status / providerXxx 字段（A1）|
| `VenueAdminDetail` | 管理后台 | 场馆详情 + 完整管理字段（A3）|
| `SpuListItem` / `SpuDetail` | 用户端 | SPU 列表项 / 详情（U2 / U3）|
| `SpuAdminItem` / `SpuAdminDetail` | 管理后台 | SPU 列表项 / 详情 + 管理字段（A7 / A9）|
| `SkuListItem` / `SkuDetail` | 共用 | SKU 列表项 / 详情（嵌入 SpuDetail / SpuAdminDetail）|
| `OrderListItem` / `OrderDetail` | 用户端 | 订单列表项 / 详情（U5 / U6）|
| `OrderAdminListItem` / `OrderAdminDetail` | 管理后台 | 订单列表项 / 详情 + provider 字段（A13 / A14）|
| `OrderItemRow` | 共用 | 订单行项 / 1 行 1 SKU + 1 游客（嵌入 OrderDetail）|
| `VisitorMasked` | 共用 | 游客脱敏版（U6/A14 默认）|
| `VisitorPlain` | 管理后台 | 游客明文版（A14b 二次鉴权 / 仅 super-admin）|
| `RefundFlowRow` | 管理后台 | 退款流水行（A17/A18-A21 共用 / 派生自 SharedMall.Orders_PayLog）|
| `CategoryNode` | 共用 | 分类树节点（含 children 自引用）|
| `PayLogItem` | 共用 | 支付流水投影（SharedMall.Orders_PayLog API 形态）|
| `Pagination` | 共用 | 分页元数据（offset/limit/total / 通用）|

---

## 4 $ref 引用写法

### 4.1 endpoint 内引用（文字标记）

```markdown
| data.items | array<VenueItem> | 是 | 场馆数组 / `$ref: VenueItem` | - | minItems:0 | - |
```

约定：
- 类型列写 `array<VenueItem>` / `VenueItem`
- 描述列加 `$ref: SchemaName` 文字标注

### 4.2 schema 内嵌套引用

schemas.md 内 schema 之间可互相引用：

```markdown
### 3.4 OrderDetail

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| orderNo | string | 是 | 订单号 | - | min:27, max:50, pattern:^TKT- | `"TKT-..."` |
| items | array<OrderItemRow> | 是 | 行项数组 / `$ref: OrderItemRow` | - | minItems:1 | - |
| visitors | array<VisitorMasked> | 是 | 游客数组 / `$ref: VisitorMasked` | - | minItems:1 | - |
| pagination | Pagination | 否 | 分页 / `$ref: Pagination`（仅列表场景）| - | - | - |
```

---

## 5 schemas.md 文件结构

```markdown
---
version: v0.1.0
date: 2026-04-30
scope: DemoTicket BFF API 复用数据模型 / components.schemas
sources:
  - dbdesign/fixtures/TKT_Venue.md（示例） v0.1.0
  - db-design/00-common-{category,order}.md
  - apidesign/SKILL.md（模板规范）
owner: 用户拍板 + Claude 起草
---

# BFF API 复用数据模型

## 1 何时用本文件

1.1 schemas.md 定位（components.schemas 复用 / DRY for API）
1.2 与 endpoint 字段表的关系（抽取规则 / 引用方式）
1.3 跨端 schema 拆分原则（XxxItem / XxxAdminItem）

## 2 命名约定

（同 schemas-reuse.md 3）

## 3 复用 schema 清单

### 3.1 VenueItem（用户端）
### 3.2 VenueAdminItem / VenueAdminDetail（管理后台）
### 3.3 SpuListItem / SpuDetail（用户端）
### 3.4 SpuAdminItem / SpuAdminDetail（管理后台）
### 3.5 SkuListItem / SkuDetail（共用）
### 3.6 OrderListItem / OrderDetail（用户端）
### 3.7 OrderAdminListItem / OrderAdminDetail（管理后台）
### 3.8 OrderItemRow（共用 / 1 行 1 SKU + 1 游客）
### 3.9 VisitorMasked（共用 / 默认脱敏）
### 3.10 VisitorPlain（管理后台 / 二次鉴权 / 仅 super-admin）
### 3.11 RefundFlowRow（管理后台）
### 3.12 CategoryNode（共用 / 自引用）
### 3.13 PayLogItem（共用）
### 3.14 Pagination（共用）

每个 schema 节含：用途 / 引用 endpoint / 字段表（7 列）/ ts type 附录

## 4 schema 间引用关系

### 4.1 嵌套关系图（mermaid 或 ASCII）

```
OrderDetail
├── items: OrderItemRow[]
│   └── visitor: VisitorMasked
└── pagination: Pagination

OrderAdminDetail
├── items: OrderItemRow[]
│   └── visitor: VisitorMasked / VisitorPlain（A14b）
├── refundFlow: RefundFlowRow[]
└── pagination: Pagination
```

## 5 修订记录
```

---

## 6 schema 字段表规范（与 endpoint 一致 / 7 列）

每个 schema 用 7 列字段表定义，与 endpoint 字段表完全一致：

```markdown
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

### 3.2 VenueAdminItem（管理后台）

**用途**：场馆列表项 + 状态 / **引用 endpoint**：A1 listVenuesAdmin

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| venueCode | string | 是 | 业务编码 | - | min:24, max:50, pattern:^VEN- | `"VEN-..."` |
| venueName | string | 是 | 场馆全名 | - | min:1, max:200 | `"星河文化中心"` |
| shortName | string\|null | 是 | 短名 | - | min:1, max:50 | `"星河馆"` |
| status | number | 是 | 场馆状态 | $dict: Dict_VenueStatus (3 态) | - | `1` |
| providerType | string | 是 | 接口类型 | enum: [ExtTicket, MockProvider, MockGate] | - | `"ExtTicket"` |
| providerScenicId | string\|null | 是 | provider scenicId | - | max:50 | `"abc123"` |
| createdDate | string | 是 | 创建时间 | - | format:date-time | `"2026-04-29T14:30:52Z"` |
| updatedDate | string | 是 | 更新时间 | - | format:date-time | `"2026-04-29T14:30:52Z"` |
```

---

## 7 Plain vs Masked 双 schema 设计（PII）

### 7.1 设计原则（H4 修订）

含 **强 / 中 PII** 字段的资源（如 Visitor 的 idNo / phone）必须有 2 个 schema：
- `VisitorMasked` — 默认脱敏版（idNoMasked / phoneMasked）/ 大部分 endpoint 用
- `VisitorPlain` — 明文版（idNoPlain / phonePlain）/ 仅二次鉴权 endpoint 用（如 A14b）

**弱 PII**（如真实姓名）**不脱敏**（行业通用做法 / token aud 隔离已防越权）— `visitorName` 在两 schema 都明文。

### 7.2 Visitor 双 schema 示例

```markdown
### 3.9 VisitorMasked（共用 / 默认脱敏）

**用途**：默认游客信息 / **引用 endpoint**：U6 getOrder / A14 getOrderAdmin

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| visitorName | string | 是 | 真实姓名 / 弱 PII / 默认明文 | - | min:1, max:50 | `"张三"` |
| idType | number | 是 | 证件类型 | $dict: Dict_IdType (4 态) | - | `1` |
| idNoMasked | string | 是 | 身份证脱敏（仅末 4 位 / 强 PII）| - | pattern:^\*+\d{4}$ | `"************0000"` |
| phoneMasked | string | 是 | 手机脱敏（中 4 位 * / 中 PII）| - | pattern:^1\d{2}\*{4}\d{4}$ | `"138****0000"` |

### 3.10 VisitorPlain（管理后台 / 二次鉴权）

**用途**：游客明文 / **引用 endpoint**：A14b getOrderVisitorsDecrypted

**鉴权要求**：仅 admin token + role="super-admin"。

| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
|---|---|---|---|---|---|---|
| visitorName | string | 是 | 真实姓名 / 弱 PII / 与 Masked 一致 | - | min:1, max:50 | `"张三"` |
| idType | number | 是 | 证件类型 | $dict: Dict_IdType (4 态) | - | `1` |
| idNoPlain | string | 是 | 身份证明文（解密后 / 强 PII）| - | pattern:^\d{17}[\dX]$ | `"110000199001010000"` |
| phonePlain | string | 是 | 手机明文（解密后 / 中 PII）| - | pattern:^1\d{10}$ | `"13800000000"` |
```

注：visitorName 属**弱 PII**（行业通用做法 / token aud 已防越权）；强 / 中 PII 字段（idNo / phone）走 Plain vs Masked 双 schema 隔离。详见 SKILL 10.5 PII 三档分级。

---

## 8 跨模块共用 schema

### 8.1 OMS 通用 schema

| schema | 跨模块共用 |
|---|---|
| `OrderListItem` / `OrderDetail` | M01 商城 / M02 会员 / M03 门票 / M04 内容（用户端）|
| `OrderAdminListItem` / `OrderAdminDetail` | 同上（管理后台）|
| `OrderItemRow` | 同上 |
| `Pagination` | 全局 |
| `CategoryNode` | M01-M04 共用 |
| `PayLogItem` | 全局（SharedMall 共用）|

### 8.2 BusinessConfig JSON 字段处理

`OrderDetail.businessConfig` 在不同模块字段不同，schema 用 oneOf 或 unknown：

```markdown
| businessConfig | TicketBusinessConfig\|MallBusinessConfig\|MemberBusinessConfig\|ContentBusinessConfig | 是 | 模块特化字段 / discriminated by ModuleCode | - | - | - |
```

或者：

```markdown
| businessConfig | unknown | 是 | 模块特化字段 / 见项目 db-design 中订单共通设计（本 skill 未附完整项目仓） | - | - | - |
```

后续可以为每个模块定义子 schema：`TicketBusinessConfig` / `MallBusinessConfig` / `MemberBusinessConfig` / `ContentBusinessConfig`。

---

## 9 跨端 schema 拆分原则（M6 / 必读）

### 9.1 不要用 optional 字段隔离权限

**反模式**：

```markdown
| data.items[].status | number | 否 | 仅管理后台暴露 | $dict: Dict_VenueStatus (3 态) | - | `1` |
```

`必填:否 / 描述写"仅管理后台暴露"` 是糟糕的隔离方式：
- 用户端工程师看 schema 不知道字段会不会出现
- codegen 出来的 type 含 optional 字段（用户端 client 也有 status 类型）
- apifox UI 显示混乱

### 9.2 正确做法：拆 schema

`VenueItem`（用户端）/ `VenueAdminItem`（管理后台）两个独立 schema，字段集合按权限严格分隔。

| 字段 | VenueItem（用户端）| VenueAdminItem（管理后台）|
|---|---|---|
| venueCode | ✓ | ✓ |
| venueName | ✓ | ✓ |
| shortName | ✓ | ✓ |
| status | ✗（不暴露）| ✓ |
| providerType | ✗（不暴露）| ✓ |
| providerScenicId | ✗（不暴露）| ✓ |

### 9.3 何时拆 / 何时共用

| 场景 | 处理 |
|---|---|
| 跨端字段集合相同 / 仅状态显隐 | **拆**（XxxItem / XxxAdminItem）|
| 跨端字段集合相同 / 完全无差异 | 共用 |
| 跨端字段集合差异大（5+ 字段不同）| **拆** |
| 共通子结构（如 OrderItemRow / VisitorMasked / Pagination）| 共用 |

---

## 10 schemas.md 修订流程

### 10.1 添加新 schema

1. 在 `3 复用 schema 清单` 末尾追加新 schema
2. 写完整字段表 + ts type 附录 + 引用 endpoint 列表
3. 如有嵌套引用，更新 4 关系图
4. 在 5 修订记录追加变更项

### 10.2 修改既有 schema

1. 修改字段表
2. 同步 ts type 附录
3. **审计所有引用 endpoint**：grep `$ref: SchemaName` 检查是否需同步说明
4. 更新 5 修订记录

### 10.3 schemas.md 升版

字段集合变化（增删字段 / 改类型）→ 升 minor（如 v0.1.0 → v0.1.1）
schema 删除 / 重命名 → 升 major（如 v0.1.0 → v0.2.0）

---

## 11 checklist：schema 抽取 / 引用自检

- [ ] 跨 ≥ 2 endpoint 用的资源对象抽到 schemas.md
- [ ] 命名 PascalCase + 标准后缀（Item / Detail / AdminItem / AdminDetail / Plain / Masked / Row / Node）
- [ ] **跨端权限差异用拆 schema 实现**，不用 optional 字段（M6）
- [ ] schema 字段表与 endpoint 字段表 7 列一致（含约束列）
- [ ] schema 含 ts type 附录
- [ ] schema 标注"用途"+"引用 endpoint"列表
- [ ] schema 标注"字段来源"（DB 表）
- [ ] 强 / 中 PII 字段拆 Plain + Masked 双 schema
- [ ] 弱 PII（如真实姓名）不脱敏 / 两 schema 字段一致
- [ ] endpoint 内用 `$ref: SchemaName` 文字引用
- [ ] schema 间嵌套引用同样用 `$ref:`
- [ ] schemas.md 4 维护引用关系图

---

## 12 参考

- `field-table-spec.md` — 字段表 7 列规范（schema 复用此规范）
- `endpoint-template.md` — endpoint 内 `$ref:` 引用方式
- `status-binding.md` — 状态字段 `$dict` 引用
- `api-design/共通/schemas.md` — schema 复用主文件（实例化）
- `api-design/共通/conventions.md` 12 — 加密字段规范
- SKILL.md 10.5 — PII 三档分级
- OpenAPI 3.x components.schemas 规范
