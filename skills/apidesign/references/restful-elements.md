# RESTful 4 元素 + operationId 规范

每个 endpoint 顶部 blockquote 强制 4 项 RESTful vendor extension + 1 项 OpenAPI 标准 operationId。**双轨设计**：4 项私有 ext 用于 codegen，4 项 Apifox 官方 `x-apifox-*` 用于 apifox UI。

---

## 1 blockquote 3 行结构

```
> **{Method}** `{Path}` | **operationId**: `{operationId}` | **Tags**: {分组} | **Auth**: {方案} [| **Content-Type**: {非 application/json 时显式标}]
> **Resource**: `{ResourceName}`（中文名）| **Operation**: {operation_kind} | **Idempotent**: {是/是（Idempotency-Key TTL）/否} | **Cacheable**: {是（TTL）/ 否}
> **Summary**: {一句话用途}
```

字段分类：

| 字段 | 来源 | 强制 | 默认 |
|---|---|---|---|
| Method | OpenAPI 标准 | 是 | - |
| Path | OpenAPI 标准 | 是 | - |
| operationId | OpenAPI 标准（推荐 / 团队约定强制）| 是 | - |
| Tags | OpenAPI 标准 | 是 | - |
| Auth | OpenAPI 标准（security）| 是 | - |
| Content-Type | OpenAPI 标准（content）| 否 | application/json（默认省略） |
| Resource | vendor ext (`x-resource`) | 是（团队约定）| - |
| Operation | vendor ext (`x-operation`) | 是（团队约定）| - |
| Idempotent | vendor ext (`x-idempotent`) | 是（团队约定）| - |
| Cacheable | vendor ext (`x-cacheable`) | 是（团队约定）| - |
| Summary | OpenAPI 标准 | 是 | - |
| Deprecated | OpenAPI 标准 | 仅废弃时 | - |

---

## 2 operationId 命名规则

### 2.1 命名模式

| 操作类型 | 命名模式 | 示例 |
|---|---|---|
| 列表 | `list{Resource}` | `listVenues` / `listOrders` / `listMyOrders`（用户端私有列表） |
| 详情 | `get{Resource}` | `getVenue` / `getOrder` / `getProduct` |
| 创建 | `create{Resource}` | `createOrder` / `createVenue` / `createProduct` |
| 完整替换 | `replace{Resource}` | `replaceVenue` / `replaceProduct` |
| 部分更新 | `update{Resource}` / `patch{Resource}` | `updateProduct` / `patchOrder` |
| 软删除 | `softDelete{Resource}` | `softDeleteVenue` / `softDeleteProduct` |
| 状态机切换 | `{动词}{Resource}` | `publishVenue` / `unpublishVenue` / `confirmPayback` / `submitProviderRefund` |
| 自定义动作 | `{动词}{Resource}` | `applyOrderRefund` / `initOrderPayment` / `issueOrder` / `failIssueOrder` |
| 解密查询 | `get{Resource}{Field}Decrypted` | `getOrderVisitorsDecrypted` |
| webhook 接收 | `handle{Source}{Event}` | `handleWechatPayNotify` / `handleExtTicketOrderUpdate` |
| 文件上传 | `upload{Target}{Field}` | `uploadAdminAvatar` / `uploadProductImage` |
| 二进制下载 | `download{Resource}` | `downloadOrderExport` |
| SSE 订阅 | `subscribe{Resource}{Event}` | `subscribeOrderEvents` |
| batch | `batch{Verb}{Resource}` | `batchUpdateProductStatus` / `batchCreateOrders` |
| async-job 创建 | `create{Resource}` | `createOrderExport` |
| async-job 查询 | `get{Resource}Status` 或 `getJobStatus` | `getJobStatus` |

### 2.2 命名约束

- camelCase（首字母小写 / 单词驼峰）
- 全局唯一（跨端跨模块不重复）
- 动词在前 / 资源在后
- 资源用单数（`Venue` 不写 `Venues`）
- 用户端 / 管理后台同语义 endpoint 区分前缀（如管理后台 list 加 `Admin` 后缀：`listVenuesAdmin`）— 或仅在路径上区分（推荐后者，operationId 不重复时可省 Admin 后缀；路径冲突时强制 Admin 后缀）

### 2.3 operationId 用途

- **OpenAPI 转代码生成**：openapi-codegen / @hono/zod-openapi 直接用 operationId 命名 client 函数
- **apifox 导入**：apifox 用 operationId 作为接口唯一标识
- **跨文档引用**：字段表"描述"列可以写"调用 listVenues 的响应字段"

---

## 3 Tags 分组规则

`Tags` 是 OpenAPI 标准字段，用作 apifox UI 分组。

### 3.1 Tag 命名

- 业务模块名 + 端：`场馆 / 用户端` / `订单 / 用户端` / `订单 / 管理后台` / `退款 / 管理后台`
- 跨业务复用 endpoint 不强制带端：`认证`（auth 类）

### 3.2 Tag 多值

```
Tags: 订单 / 用户端
Tags: 订单 / 退款 / 用户端    （含两个业务面：订单 + 退款）
Tags: 商品 / 管理后台
```

注：本团队约定用 `/` 分隔多 tag（OpenAPI 实际是数组语法 `[订单, 用户端]`）；导出 yaml 时按 OpenAPI 标准转数组。

### 3.3 与文件目录的关系

文件目录已表达端（用户端 / 管理后台）+ 模块（m03-tickets），Tags 是冗余信息但 apifox UI 需要。如需 apifox 目录树定制，用 Apifox 官方扩展 `x-apifox-folder`（与 Tags 互补）。

---

## 4 Auth 方案表达

### 4.1 标准取值

| 取值 | 含义 |
|---|---|
| `用户 Token 必须` | JWT aud="user" 必填 |
| `用户 Token 可选` | JWT aud="user" 选填（如 U1 / U2 公开列表）|
| `管理后台 Token 必须` | JWT aud="admin" 必填 |
| `管理后台 Token 必须 + super-admin` | JWT aud="admin" + role="super-admin"（如 A14b 解密）|
| `signature` | webhook 签名校验（无 token / 仅签名）|
| `公开` | 无 token（如登录 / wx-login）|

### 4.2 与 conventions 1 的关系

详细 token 形态、middleware 行为、撤销机制在 conventions 1 定义。endpoint 的 Auth 字段是简注引用。

---

## 5 Resource 字段（vendor ext）

### 5.1 命名

- PascalCase
- **单数**：`Venue` / `Order` / `Product` / `Refund` / `Category`
- 子资源用父资源名 + 下划线 + 子动作（少用 / 大部分自定义动作走 Operation=custom-action 即可）

### 5.2 Resource 与 path 的关系

| Path | Resource |
|---|---|
| `/api/venues` | `Venue` |
| `/api/orders/{orderNo}` | `Order` |
| `/api/orders/{orderNo}/refund-apply` | `Order`（子动作 refund-apply / 不另起 Resource）|
| `/api/orders/{orderNo}/items` | `OrderItem`（独立子资源）|
| `/admin/api/refunds/{payLogId}/approve` | `Refund`（子动作 approve）|
| `/api/webhooks/wechat-pay-notify` | `WechatPayNotify`（webhook resource）|

子动作（如 refund-apply / payment-init / approve）不另起 Resource，仍归到父资源；用 `Operation: custom-action` 表达。

### 5.3 中文名

```
Resource: `Venue`（场馆）
Resource: `Order`（订单）
Resource: `Refund`（退款）
Resource: `Category`（分类）
```

---

## 6 Operation 字段（vendor ext）

### 6.1 标准 8 取值

| 取值 | 语义 | HTTP 方法 | 例 |
|---|---|---|---|
| `list` | 资源集合查询 | GET | `GET /api/venues` |
| `read` | 单资源查询 | GET | `GET /api/venues/{venueCode}` |
| `create` | 创建资源 | POST | `POST /api/venues` |
| `replace` | 完整替换 | PUT | `PUT /api/venues/{venueCode}` |
| `partial-update` | 部分更新 | PATCH | `PATCH /api/venues/{venueCode}` |
| `delete` | 删除资源（含软删 Status=-100）| DELETE | `DELETE /api/venues/{venueCode}` |
| `custom-action` | 自定义动作 | POST 居多 | `POST /api/orders/{orderNo}/refund-apply` |
| `webhook` | webhook 接收（外部系统回调）| POST | `POST /api/webhooks/wechat-pay-notify` |

### 6.2 custom-action 子类（在 description 进一步细化）

custom-action 范围广，建议 description 注明子类：

```
> **Operation**: custom-action（状态机切换）
> **Operation**: custom-action（业务发起）
> **Operation**: custom-action（解密查询）
> **Operation**: custom-action（订阅 / SSE）
```

非强制，仅作辅助。

### 6.3 软删 vs 硬删

`Operation: delete` 默认含软删（Status=-100）。硬删极少用，需在 description 显式注明 "硬删除 / 物理删除"。

### 6.4 Operation 与 HTTP 方法的关系

OpenAPI 通过 method + path 隐含 Operation，但显式标记的好处：
- POST 既可 create 也可 custom-action 还可 webhook，path 不能区分清楚
- DELETE 默认软删，硬删需显式注明

---

## 7 Idempotent 字段（vendor ext）

### 7.1 标准取值（H6 修订）

| 取值 | 含义 | 适用 |
|---|---|---|
| `是` | HTTP 方法天然幂等（重试结果一致 / 协议层）| GET / PUT / DELETE 默认 |
| `是（Idempotency-Key TTL）` | POST + Idempotency-Key 实现业务幂等（重试不重复扣款 / 应用层）| 下单 / 支付 / 退款发起等需幂等 POST |
| `否` | 真不幂等（重试可能产生新数据 / 客户端必须避免重试）| 极少 / 通常仅日志写入类 POST |

注：HTTP 方法默认幂等（GET/PUT/DELETE）和业务幂等（Idempotency-Key）是两个层。带 Idempotency-Key 的 POST 仍标"是"，机制写明 TTL（如 24h）。

**禁止**：`Idempotent: 否（需 Idempotency-Key）` — 这是矛盾表达。带 key 的 POST 业务上是幂等的，应标 `是（Idempotency-Key TTL）`。

### 7.2 与 HTTP 方法的关系

| HTTP | RFC 默认 | 团队约定标记 |
|---|---|---|
| GET | 是 | `是` |
| HEAD | 是 | `是` |
| OPTIONS | 是 | `是` |
| PUT | 是 | `是` |
| DELETE | 是 | `是` |
| POST（创建 / 自定义动作）| 否 | `否` 或 `是（Idempotency-Key TTL）` |
| PATCH | 否（约定俗成） | `否` |

### 7.3 必须 Idempotency-Key 的 endpoint

下单 / 支付 / 退款发起 / 状态机切换等"重复提交可能产生重复业务数据"的写操作。

具体 endpoint（M03 v0.1.0 范围）：
- U4 createOrder
- U7 applyOrderRefund
- U8 paymentInit
- A8 createProduct
- A15 issueOrder
- A16 failIssueOrder
- A18 approveRefund
- A19 submitProviderRefund
- A20 confirmPayback
- A21 wechatPayback
- batch endpoint（如 batchUpdateProductStatus）

详见 `conventions.md 4`。

### 7.4 Idempotency-Key 错误码三类场景

业务幂等 endpoint（POST + Idempotency-Key）必含三类场景：

| 业务码 | HTTP | 描述 | 触发场景 |
|---|---|---|---|
| `idempotency-001` | 400 | Key 缺失 | Headers 未传 Idempotency-Key |
| `idempotency-002` | 409 | Key 冲突 | 同 key 不同 body / 服务器拒绝（认为 body 漂移）|
| `idempotency-003` | 200 | Replay 命中 | 同 key 同 body / 返回原响应 / 仅 log 标记，不视为错误 |

详见 `error-code-conventions.md 4.2`。

---

## 8 Cacheable 字段（vendor ext）

### 8.1 标准取值

| 取值 | 含义 |
|---|---|
| `是（短 TTL）` | 1-5 min CDN 缓存 / 适合公开列表（场馆 / 商品列表）|
| `是（长 TTL）` | 1+ h CDN 缓存 / 适合稳定数据（分类树）|
| `否` | 不缓存（用户私有 / 写操作 / 实时数据）|

### 8.2 Cacheable 决策

| 场景 | Cacheable |
|---|---|
| 公开列表（无 token / 公共数据）| 是（短 TTL）|
| 用户私有数据（含 token）| 否 |
| 单资源详情 | 否 / 是（短 TTL）（视数据变更频率）|
| 写操作（POST / PUT / PATCH / DELETE）| 否 |
| 自定义动作（custom-action）| 否 |
| 分类 / 字典 / 配置类只读数据 | 是（长 TTL）|

### 8.3 Cacheable 实现层

- BFF 层 Cache-Control header
- CDN 层（如配 Cloudflare / 阿里云 CDN）
- 客户端 SWR / TanStack Query 缓存

---

## 9 Deprecated 字段（OpenAPI 标准）

废弃 endpoint 时加第 4 行：

```
> **Deprecated**: true / 替代 endpoint: `{newOperationId}`
```

apifox 导入后会显示废弃标记。建议不删旧 endpoint 至少 1 个版本（保留向前兼容）。

---

## 10 未来导出 OpenAPI YAML 时的双轨 vendor ext 映射

```yaml
paths:
  /api/venues:
    get:
      operationId: listVenues
      summary: 场馆列表 / 为首页场馆筛选提供可售场馆列表
      tags: [场馆, 用户端]
      security:
        - bearerAuth: []  # optional 由 BFF middleware 处理

      # OpenAPI 团队私有扩展（codegen 用 / apifox UI 不显示但保留在数据中）
      x-resource: Venue
      x-resource-cn: 场馆
      x-operation: list
      x-idempotent: true
      x-cacheable:
        enabled: true
        ttl: short

      # Apifox 官方扩展（apifox UI 显示用 / 控制分组 / 状态 / 责任人）
      x-apifox-folder: 用户端/场馆
      x-apifox-status: developing      # developing / released / deprecated
      x-apifox-name: 场馆列表
      x-apifox-maintainer: 张三

      parameters: [...]
      responses: {...}

  /api/orders/{orderNo}/refund-apply:
    post:
      operationId: applyOrderRefund
      tags: [订单, 退款, 用户端]
      x-resource: Order
      x-operation: custom-action
      x-idempotent:
        enabled: true
        mechanism: idempotency-key
        ttl: 24h
      x-cacheable: { enabled: false }
      x-apifox-folder: 用户端/订单/退款
      x-apifox-status: developing
      ...
```

**双轨说明**：
- `x-resource` / `x-operation` / `x-idempotent` / `x-cacheable` — 团队私有扩展 / openapi-codegen 用作生成 Hono middleware / 缓存策略 / client function 提示
- `x-apifox-folder` / `x-apifox-status` / `x-apifox-name` / `x-apifox-maintainer` — apifox 官方扩展 / apifox UI 直接消费

apifox 导入 OpenAPI 3.x 时保留所有 `x-*` 字段（`x-apifox-*` 显示在 UI / 团队私有 ext 显示在 raw 数据视图）。

---

## 11 checklist：blockquote 撰写自检

- [ ] 第 1 行：Method + Path + operationId + Tags + Auth + （Content-Type 仅非默认显式标）
- [ ] 第 2 行：Resource + Operation + Idempotent + Cacheable
- [ ] 第 3 行：Summary
- [ ] operationId 用 camelCase + 全局唯一
- [ ] Resource 用 PascalCase 单数
- [ ] Operation ∈ {list, read, create, replace, partial-update, delete, custom-action, webhook}
- [ ] Idempotent 取值 ∈ {是, 是（Idempotency-Key TTL）, 否}
- [ ] POST + 业务幂等 → `Idempotent: 是（Idempotency-Key 24h）`，**不写 `否（需 Idempotency-Key）`**
- [ ] 业务幂等 endpoint 在 Headers 表声明 Idempotency-Key + Response 4xx/5xx 含 idempotency-001/002/003
- [ ] Cacheable 含 TTL 提示（短 / 长 / 否）
- [ ] Content-Type 默认省略 / multipart / binary / SSE 等显式标
- [ ] 废弃时加第 4 行 Deprecated
- [ ] Auth 简注 / 详细见 conventions 1.4

---

## 12 参考

- `endpoint-template.md` — 11 节强模板（含 blockquote 在内）
- `error-code-conventions.md` — 错误码与 Auth / Idempotency 联动 / idempotency-001/002/003
- `apifox-import-checklist.md` — Apifox 官方扩展 `x-apifox-*` 录入对照
- OpenAPI 3.x Operation Object 规范
- Apifox 官方 Swagger 扩展文档
