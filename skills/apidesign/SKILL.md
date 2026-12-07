---
name: apidesign
description: 全局 API 设计规范（VibeHarness 公开版）- 基于 OpenAPI 3.x + Apifox 工作流。含 endpoint 11 节强模板（+ 可选复杂校验节）、字段表 7 列规范（含约束列）、RESTful 4 元素 + operationId（OpenAPI 私有 ext + Apifox 官方 x-apifox-* 双轨）、状态字段 ↔ DB Dict 联动（数量提示模式 / 取值集中 conventions 13）、HTTP + 业务码双层错误体系（含 idempotency-001/002/003 三类）、PII 三档分级、components.schemas 复用、apifox 录入对照、扩展模板（webhook / multipart / SSE / batch / async-job）。当需要进行 API 设计、撰写项目 API 设计目录下的 endpoint 文档、生成 Apifox 可导入的 OpenAPI 文件、审核 API 字段一致性时使用此 skill。依赖 dbdesign skill（字典定义源）。
---

# ApiDesign 规范 v0.2.1

基于 OpenAPI 3.x + Apifox 工作流的 RESTful API 设计标准。

---

## 1 何时使用

### 1.1 触发条件

- 新建项目 API 设计目录（默认约定 `api-design/`，项目可自定，冲突登记该目录 index.md）下的 endpoint `.md` 文件时
- 修改既有 endpoint 字段 / 响应 / 错误码时
- 团队从 markdown 同步到 apifox 时
- codex 审核 API 字段一致性时

### 1.2 三个对齐目标

1. **markdown preview 视觉接近 apifox 接口面板**（人 review 友好 / Path/Query/Header/Body 4 分组 + 响应按 status 分组）
2. **字段名/结构对齐 OpenAPI 3.x**（未来导入 apifox / openapi-codegen 转代码零摩擦）
3. **状态字段 ↔ DB Dict 一致性可机审**（codex 通过"枚举/字典"列引用直接 grep DB 字典定义校验）

### 1.3 与 dbdesign skill 的关系

ApiDesign 引用全局 `dbdesign` skill 的：
- 数据域 → API 类型映射规则（如 `domains_Money` → API `decimal(12,2)` → ts `number` + 约束 `multipleOf:0.01`）
- `Dict_*` 字典定义 → API 字段"枚举/字典"列引用源（如 `$dict: Dict_OrderStatus (6 态)` / 取值集中维护在 conventions 13）
- 业务编码前缀（`VEN-` / `SPU-` / `SKU-` / `CAT-` / `TKT-` / `MAL-` / ...，**示例前缀，业务前缀以项目定稿为准**）→ API path / body 业务编码

API 不引用 DB 的物理细节（type / length / 索引）— API 关心暴露规则与 OpenAPI 校验关键字。

---

## 2 Skill 文件结构

```
skills/apidesign/
├── SKILL.md                                主文档（本文件）
├── SKILL.json                              元数据
├── scripts/
│   ├── md2openapi.py                       endpoint md → OpenAPI 3.0 JSON（Apifox 可导入）
│   └── selftest_md2openapi.py              转换脚本自检（纯标准库）
├── fixtures/
│   ├── u1-u5-u7-sample.md                  U1/U5/U7 完整示例（供自检用）
│   └── schemas-sample.md                   复用 schema 样本（VenueItem / OrderListItem）
└── references/
    ├── endpoint-template.md                endpoint 11 节强模板（含 U1/U5/U7 完整示例）
    ├── field-table-spec.md                 字段表 7 列规范（含约束列详解）
    ├── status-binding.md                   状态字段 ↔ DB Dict 联动（含 9 字典示例）
    ├── restful-elements.md                 RESTful 4 元素 + operationId（vendor extension 双轨设计）
    ├── error-code-conventions.md           错误码（HTTP + 业务码 / idempotency- 三类场景）
    ├── schemas-reuse.md                    components.schemas 复用规范
    ├── apifox-import-checklist.md          md → apifox 录入对照（含 Apifox 官方扩展用法，备选路径）
    └── extended-endpoint-templates.md      扩展模板（webhook / multipart / binary / SSE / batch / async-job / long-poll）
```

---

## 3 文档组织（项目 API 设计目录布局）

```
api-design/                                 # 目录名按项目约定，示例用 api-design/
├── readme.md                               工作流约定（AI 写 md → md2openapi.py 导出 → 导入 apifox）
├── 共通/
│   ├── conventions.md                      跨端共通约定（鉴权 1 / 错误 2 / 分页 3 / 幂等 4 / 时区 5 / 软删除 6 / OpenAPI 7 / 派生字段 10 / 业务编码 11 / 加密 12 / DB Dict 映射 13）
│   ├── schemas.md                          复用数据模型（components.schemas）
│   └── 00-{共通模块}.md                    跨模块共通 endpoint（如 00-common-category）
├── {端别A}/                                按项目端别自定的示例目录，示例为"用户端/"
│   └── {模块}.md                           端别A模块 endpoint（如 m03-tickets.md）
└── {端别B}/                                示例为"管理后台/"
    └── {模块}.md                           端别B模块 endpoint
```

---

## 4 endpoint 单元强模板（11 节固定 + 1 可选）

每个 endpoint 必须按以下顺序、缺项明示"（无）"：

```
顶部 blockquote (3-4 行)
  ↓
**Path Params       表 / 7 列 / 缺写"（无）"**
**Query Params      表 / 7 列 / 缺写"（无）"**
**Headers           表 / 7 列 / 仅写非全局 Header / 全局引用 conventions 1**
**Body              表 / 7 列 + ts type 附录 / 缺写"（无）"**
**Response 200      表 / 7 列 + ts type 附录**
**Response 4xx/5xx  表 / 4 列（HTTP / 业务码 / 描述 / 触发场景）**
  ↓
**处理流程          有序列表 / ≤8 步 / 多则 mermaid**
**关联 DB 表        表 / 4 列（表 / 操作 / 涉及字段 / 引用字典）**
**字段来源          表 / 4 列（API 字段 / DB 字段 / 派生规则 / 标签）**
**测试要点          列表 / happy / 错误 / 边界 3 条强制**
```

可选附加节：

```
**复杂校验          可选 / 跨字段时序 / 多行 pattern / oneOf 联合校验等无法塞约束列的复杂规则**
```

非 JSON CRUD 场景（webhook / 文件上传 / SSE / batch / async-job 等）见 `references/extended-endpoint-templates.md`。

详见 `references/endpoint-template.md`

### 4.1 顶部 blockquote 3 行规范

```
> **{Method}** `{Path}` | **operationId**: `{operationId}` | **Tags**: {分组} | **Auth**: {方案} [| **Content-Type**: {非 application/json 时显式标}]
> **Resource**: `{ResourceName}`（中文名）| **Operation**: {list/create/read/replace/partial-update/delete/custom-action} | **Idempotent**: {是/是（Idempotency-Key TTL）/否} | **Cacheable**: {是（TTL）/ 否}
> **Summary**: {一句话用途}
```

废弃时加第 4 行：

```
> **Deprecated**: true / 替代 endpoint: `{newOperationId}`
```

**Content-Type** 默认 `application/json` 省略。multipart-upload / binary-download / SSE / 文件流等场景显式标记。

字段语义（**双轨设计**）：

- `Method/Path/operationId/Tags/Auth/Content-Type/Summary/Deprecated` 是 **OpenAPI 3.x 标准字段**
- `Resource/Operation/Idempotent/Cacheable` 是 **OpenAPI 团队私有扩展**，用途：
  - markdown 阶段：blockquote 给协作者直观看 RESTful 语义
  - yaml/json 导出阶段：openapi-codegen / md2openapi.py 用作代码生成提示（如 `idempotent` 转 Hono middleware，落地为 `x-idempotent` 扩展字段）
  - apifox 阶段：保留在接口数据中，但 **apifox UI 不显示**（apifox 仅识别 `x-apifox-*`）

如需 apifox UI 显示分组 / 状态 / 责任人 / 接口名称，使用 **Apifox 官方扩展**：

| Apifox 官方扩展 | 用途 |
|---|---|
| `x-apifox-folder` | 分组（与 Tags 互补 / 控制 apifox 目录树）|
| `x-apifox-status` | 接口状态（developing / released / deprecated）|
| `x-apifox-name` | 接口名称（中文显示名）|
| `x-apifox-maintainer` | 责任人 |

详见 `references/restful-elements.md` + `references/apifox-import-checklist.md`

### 4.2 operationId 命名约定

| 操作类型 | 命名模式 | 示例 |
|---|---|---|
| 列表 | `list{Resource}` | `listVenues` / `listOrders` / `listMyOrders`（用户端私有列表）|
| 详情 | `get{Resource}` | `getVenue` / `getOrder` / `getProduct` |
| 创建 | `create{Resource}` | `createOrder` / `createVenue` / `createProduct` |
| 完整替换 | `replace{Resource}` | `replaceVenue` / `replaceProduct` |
| 部分更新 | `update{Resource}` / `patch{Resource}` | `updateProduct` / `patchOrder` |
| 软删除 | `softDelete{Resource}` | `softDeleteVenue` / `softDeleteProduct` |
| 状态机切换 | `{动词}{Resource}` | `publishVenue` / `unpublishVenue` / `confirmPayback` / `submitProviderRefund` |
| 自定义动作 | `{动词}{Resource}` | `applyOrderRefund` / `initOrderPayment` / `issueOrder` / `failIssueOrder` |
| 解密查询 | `get{Resource}{Field}Decrypted` | `getOrderVisitorsDecrypted` |

camelCase / 全局唯一（跨端跨模块）/ 动词在前资源在后 / 资源用单数。

---

## 5 字段表 7 列规范

请求参数（Path/Query/Header/Body）和响应（Response 200）字段统一用 7 列表：

```
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
```

| 列 | 含义 | 例子 |
|---|---|---|
| 字段路径 | jsonpath 风格 | `data.items[].venueCode` / `visitors[].idNo` |
| 类型 | TypeScript 类型 | `string` / `number` / `string\|null` / `array<VenueItem>` |
| 必填 | OpenAPI required（"出现性" 非"非空性"） | `是` / `否` |
| 描述 | 中文 + 派生规则简注 | `订单状态 / 派生见 conventions 10.1` |
| 枚举/字典 | 三种取值（见下表）| - |
| 约束 | OpenAPI 校验关键字 | `min:1, max:200, pattern:^TKT-` |
| 示例值 | apifox mock 用 / 字符串带反引号 | `"VEN-20260429T143052-A4F2"` |

**枚举/字典列三种取值**：

| 取值形式 | 含义 | 例子 |
|---|---|---|
| `$dict: Dict_XXX (N 态)` | DB 字典名 + 数量提示（取值在 conventions 13）| `$dict: Dict_OrderStatus (6 态)` |
| `enum: [a, b, c]` | API 自定义枚举（数组语法 / 派生字段常用）| `enum: [pending_pay, paid, issued, canceled]` |
| `-` | 非枚举字段 | `-` |

**约束列示例**：
- 字符串：`min:1, max:200, pattern:^[\w-]+$, format:date-time`
- 数值：`min:0, max:99999.99, multipleOf:0.01`
- 数组：`minItems:1, maxItems:10, uniqueItems`
- 修饰：`readOnly` / `writeOnly` / `default:0`

**机审用法**：codex 看到 `$dict: Dict_OrderStatus` 即可 grep DB 文件验证字典存在；约束列让 zod / openapi-codegen / apifox 直接消费校验规则；`scripts/md2openapi.py` 直接消费本节全部记号生成 OpenAPI JSON Schema。

详见 `references/field-table-spec.md`

---

## 6 状态字段联动 DB Dict

每个状态字段必须在"枚举/字典"列引用 DB `Dict_*` + 数量提示（如 `(6 态)`）。**取值集合不在 endpoint 字段表硬编码**，仅在 `conventions.md 13` 维护。

13 列出每个字典的：
- DB 取值 + 中文名
- API 暴露形态（数值直传 / 字面量映射 / 不暴露）
- 用法（请求过滤 / 响应展示 / 状态机切换）
- 引用 endpoint 列表

**字典变更时，13 是单点修改源**：DB 字典变更 → 13 同步 → endpoint 字段表自动生效（仅引用字典名 + 数量）。

详见 `references/status-binding.md`

---

## 7 错误码规范

双层错误码体系：

| 层 | 语义 | 例子 |
|---|---|---|
| HTTP status | 传输层 | 200 / 400 / 401 / 403 / 404 / 422 / 500 |
| 业务码 | 应用层 | `auth-001` / `order-002` / `refund-003` / `validation-001` / `idempotency-001/002/003` |

每个 endpoint 的 `Response 4xx/5xx` 节用 4 列表：

```
| HTTP | 业务码 | 描述 | 触发场景 |
```

业务幂等 endpoint（POST + Idempotency-Key）必含三类场景：
- `idempotency-001` (HTTP 400) — Key 缺失
- `idempotency-002` (HTTP 409) — Key 冲突（同 key 不同 body）
- `idempotency-003` (HTTP 200) — Replay 命中（同 key 同 body / 不是错误）

400 vs 422 规则：
- 400 — malformed JSON / unsupported content-type（请求格式无法解析）
- 422 — zod 校验失败 / 业务规则不允许（请求合法但业务拒绝）

全局业务码注册表见 `conventions.md 2.2`（4 列表）。模块业务码命名前缀 `auth-` / `order-` / `product-` / `refund-` / `validation-` / `internal-` 等。

详见 `references/error-code-conventions.md`

---

## 8 schemas 复用

跨 endpoint 复用的数据模型（如 `VenueItem` / `OrderListItem` / `VisitorMasked`）抽到项目 API 设计目录 `共通/schemas.md`，endpoint 内用 `$ref: VenueItem` 文字引用，不重复字段定义。

命名约定：
- `{Resource}Item` — 列表项（精简字段）
- `{Resource}Detail` — 详情（完整字段）
- `{Resource}Plain` — 解密版（PII 明文 / 仅二次鉴权暴露）
- `{Resource}Masked` — 脱敏版（默认）
- `{Resource}AdminItem` / `{Resource}AdminDetail` — 管理后台专属（**含管理字段如 status / providerXxx**）

**用户端 / 管理后台 schema 拆分**：用户端 endpoint 不应见到管理后台字段（如 `status` / `providerType` / `providerScenicId`）— 不通过 optional 字段隔离权限，而是**拆 schema**。例：
- `VenueItem`（用户端 / 不含 status / providerXxx）
- `VenueAdminItem`（管理后台 / 含 status / providerXxx）

详见 `references/schemas-reuse.md`

---

## 9 Apifox 集成

主路径（**升级路径，2026-08 起）：

```
AI 写 md (主稿) → python3 scripts/md2openapi.py <md文件或目录>... -o openapi.json → Apifox 导入 openapi.json → apifox 改动同步回 md
```

`md2openapi.py` 直接消费 §4/§5 定义的文法（顶部 blockquote / 7 列字段表 / 4 列错误码表 / `$ref` 引用）生成标准 OpenAPI 3.0 JSON，Apifox 支持 JSON 格式直接导入。脚本兼作**格式机审**：不符合 11 节模板或 7 列文法即报错定位（文件名 + 行号），不静默跳过。

备选路径（W1，人工录入，源 skill 遗留）：

```
AI 写 md (主稿) → 人手按 md 录入 apifox → apifox 改动同步回 md
```

**双轨 vendor extension**：
- 4 项 OpenAPI 私有 ext（`x-resource` / `x-operation` / `x-idempotent` / `x-cacheable`）保留在接口数据中（apifox UI 不显示）
- 4 项 Apifox 官方扩展（`x-apifox-folder` / `x-apifox-status` / `x-apifox-name` / `x-apifox-maintainer`）控制 apifox UI 分组 / 状态 / 名称 / 责任人

人工录入对照清单（备选路径用）：每个 md 节对应 apifox 哪个面板字段，详见 `references/apifox-import-checklist.md`。

---

## 10 最佳实践

### 10.1 路径设计（RESTful）

- 资源用复数：`/api/venues` / `/api/orders` / `/api/products`
- 单资源用 path param：`/api/orders/{orderNo}` / `/api/products/{spuCode}`
- 嵌套资源不超过 2 级：`/api/orders/{orderNo}/items`（OK） / `/api/orders/{orderNo}/items/{id}/logs`（避免）
- 自定义动作（custom-action）走子路径：`/api/orders/{orderNo}/refund-apply` / `/api/orders/{orderNo}/payment-init`
- 用户端用 `/api/*`，管理后台用 `/admin/api/*`（**示例路径前缀，实际以项目定稿为准**）

### 10.2 HTTP 方法语义

| 方法 | RFC 语义 | Idempotent 默认 | 缓存 | 用途 |
|---|---|---|---|---|
| GET | safe + idempotent | `是` | 是 | 查询（list/read）|
| POST | non-idempotent | `否` 或 `是（Idempotency-Key TTL）` | 否 | 创建 / 自定义动作 |
| PUT | idempotent | `是` | 否 | 完整替换 |
| PATCH | non-idempotent | `否` | 否 | 部分更新 |
| DELETE | idempotent | `是` | 否 | 删除（软删走 Status=-100）|

POST 业务上需要幂等的（如下单 / 支付 / 退款发起 / 状态机切换）必须支持 `Idempotency-Key` header，标记为 `Idempotent: 是（Idempotency-Key 24h）`，详见 `conventions.md 4` 和 `references/restful-elements.md 7`。

**HTTP 幂等 vs 业务幂等**：
- HTTP 幂等 = 协议层重试不出错（GET/PUT/DELETE 天然）
- 业务幂等 = 应用层重复提交不重复扣款（POST 通过 Idempotency-Key 实现）
- 标记 `Idempotent: 是（Idempotency-Key TTL）` 表达"业务幂等由 key 保证"

### 10.3 字段命名（API 暴露面）

- camelCase（与 DB PascalCase 形成转换映射，**命名风格以项目定稿 API 约定为准**）
- 业务编码字段保留原编码：`venueCode` / `spuCode` / `skuCode` / `categoryCode` / `orderNo`
- 状态字段统一用 `status`（数值）或 `displayCode`（字面量派生）
- 时间字段用 `string` + 约束 `format:date-time` / 不用 ts `Date`：`createdDate` / `paidDate`（与 DB 一致）
- 加密字段用 `Plain` / `Masked` 后缀：`idNoPlain` / `idNoMasked` / `phonePlain` / `phoneMasked`

### 10.4 派生字段

派生字段（API 计算得出 / 不存 DB）必须在 `conventions.md 10` 注册派生规则，endpoint 字段表"描述"列简注 "派生见 10.X"。

例：
- `displayCode`（订单展示码 / 派生自 `OMS_OrderInfo.Status` / 见 10.1）
- `refundSubStatus`（退订子状态 / 派生自 `SharedMall.Orders_PayLog.LogContent` JSON / 见 10.2）

### 10.5 加密字段（PII）三档分级

| 档 | 字段示例 | 默认 schema | Plain schema | DB 加密 |
|---|---|---|---|---|
| **强 PII** | 身份证号 / 银行卡号 / 微信 sessionkey | Masked（末 4 位）| Plain（二次鉴权暴露）| 字段级 AES |
| **中 PII** | 手机号 / 银行密码 / 户籍详细地址 | Masked（中段 *）| Plain（二次鉴权暴露）| 字段级 AES |
| **弱 PII** | 真实姓名 / 邮箱前缀 / 微信昵称 | 明文（默认）| 同 | 不加密 / 仅 token aud 隔离 |

强 / 中 PII 走 `Plain` vs `Masked` 双 schema 隔离；弱 PII 不脱敏（行业通用做法 / token aud 已防越权）。

详见 `conventions.md 12` 加密字段规范 + `references/schemas-reuse.md`

---

## 11 常见错误

| 错误 | 错误示例 | 正确示例 |
|---|---|---|
| 状态字段无字典 | `status: number` | `status: number / $dict: Dict_OrderStatus (6 态)` |
| 字典硬编码取值 | `$dict: Dict_OrderStatus (10/20/30/40/50/60)` | `$dict: Dict_OrderStatus (6 态)` |
| operationId 用 snake_case | `list_venues` | `listVenues` |
| Resource 用复数 | `Resource: Venues` | `Resource: Venue` |
| Body 用 ts type 块独占 | 仅 ts type 无表 | 表 + ts type 附录 |
| 错误码混 HTTP 和业务 | `401: 未授权` | `HTTP 401 / auth-021 / 用户 Token 无效 / 触发场景` |
| 缺项未写"（无）" | 直接跳过节 | `#### Body \n（无）` |
| 派生字段无 10 引用 | `displayCode: string` | `displayCode: string / 派生见 conventions 10.1` |
| Cacheable 含义模糊 | `Cacheable: 是` | `Cacheable: 是（短 TTL / 1 min CDN）` |
| 嵌套对象用纯 ts type | 仅 ts type 无字段表 | 顶层字段表 + 嵌套 ts type 附录 / 或抽 schemas |
| `必填:否` 表达可空 | `string\|null + 必填:否` 表"总是返回但可能 null" | `string\|null + 必填:是` |
| 时间字段用 Date 类型 | `Date` | `string + format:date-time` |
| Idempotent POST 写否 | `Idempotent: 否（需 Idempotency-Key）` | `Idempotent: 是（Idempotency-Key 24h）` |
| 跨端 schema 不拆 | `VenueItem` 含 optional `status` | 拆 `VenueItem` / `VenueAdminItem` |
| enum 用斜杠分隔 | `enum: a/b/c` | `enum: [a, b, c]` |

---

## 12 关键注意事项

1. **11 节顺序固定**：缺项写"（无）"，不允许缺节；可选节 `#### 复杂校验` 仅复杂时启用
2. **字段表 7 列固定**：列顺序与列名不可改；约束列承载 OpenAPI 校验关键字
3. **顶部 blockquote 3 行**：标准 + vendor ext 明确分行；Content-Type 仅非默认显式标
4. **operationId 全局唯一**：跨端跨模块不重复 / camelCase
5. **状态字段必引用字典 + 数量提示**：`$dict: Dict_X (N 态)` / 取值不硬编码
6. **DB 字段名转 API 命名**：PascalCase → camelCase 映射稳定
7. **schemas 复用 ≥ 2 处即抽取**：跨端权限隔离用拆 schema，不用 optional 字段
8. **业务码前缀注册**：在 conventions.md 2.2 注册后才能使用
9. **md 主稿工作流**：md 是主稿 / 不要先录入 apifox 再补 md；主路径经 `md2openapi.py` 导出，W1 人工录入降为备选
10. **改 DB Dict 优先改 13**：单点修改源 / endpoint 字段表只引用字典名
11. **required vs nullable 区分**：响应总是返回 + 可空值 → `必填:是 + T|null`；条件返回 → `必填:否 + 描述触发条件`
12. **业务幂等 POST 标记**：`Idempotent: 是（Idempotency-Key TTL）` / Headers 必含 + 错误码三类场景
13. **PII 三档分级**：强 / 中 PII 走 Plain vs Masked 双 schema；弱 PII 不脱敏
14. **vendor extension 双轨**：4 项 OpenAPI 私有 ext（codegen 用）+ 4 项 Apifox 官方 `x-apifox-*`（UI 用）

---

## 13 参考文档

### 内部参考

- `references/endpoint-template.md` — endpoint 11 节强模板（详细 + 完整示例 U1/U5/U7）
- `references/field-table-spec.md` — 字段表 7 列规范（含约束列详解 / required vs nullable / `$dict` / `enum`）
- `references/status-binding.md` — 状态字段 ↔ DB Dict 联动（数量提示模式 / 9 字典示例 / codex grep 校验）
- `references/restful-elements.md` — RESTful 4 元素 + operationId（vendor extension 双轨 / Apifox 官方 ext）
- `references/error-code-conventions.md` — 错误码（HTTP + 业务码 / idempotency- 三类 / 命名规则 / 注册表）
- `references/schemas-reuse.md` — schemas 复用（$ref / 命名 / Plain vs Masked / 跨端拆分）
- `references/apifox-import-checklist.md` — md → apifox 录入对照（含 Apifox 官方扩展用法，备选路径）
- `references/extended-endpoint-templates.md` — 扩展模板（webhook / multipart / binary / SSE / batch / async-job / long-poll）
- `scripts/md2openapi.py` — endpoint md → OpenAPI 3.0 JSON 转换脚本（主路径 / Apifox 可导入）
- `scripts/selftest_md2openapi.py` — 转换脚本自检

### 配套参考（项目落地时自建，本 skill 不附带完整项目仓）

- 项目 `api-design/共通/conventions.md` — 共通约定（鉴权 / 错误 / 分页 / 幂等 / DB Dict 映射等，按本 skill 规范实例化）
- 项目 `api-design/共通/schemas.md` — 复用数据模型
- 项目 `api-design/readme.md` — 工作流约定（md → md2openapi → Apifox）
- 同仓库 `dbdesign` skill — 字典定义源与表设计规范
- 项目 `db-design/` 下的表文件与字典（示例域为 DemoTicket 场馆门票；本 skill fixtures 仅含最小样本）

### 标准与工具参考

- OpenAPI 3.x 规范（参考 / 不直接引用）
- Apifox 官方 Swagger 扩展（`x-apifox-folder` / `x-apifox-status` / `x-apifox-name` / `x-apifox-maintainer`）

---

## 14 公开版说明（VibeHarness）

1. **公开范围**：本目录是 VibeHarness 仓库中的 `apidesign` skill。规范主体（§4-§12）与 `references/` 方法说明保持原设计；示例业务域统一改为虚构的 **DemoTicket 场馆门票**（Venue / Order），不含真实客户或内部项目名。
2. **项目级适配原则**：本 skill 定义**格式与工具链**（endpoint 11 节模板、字段表 7 列规范、RESTful 4 元素 + operationId 双轨 vendor ext、md → OpenAPI 导出、Apifox 导入）；命名风格（camelCase / snake_case）、错误体形态、鉴权方案、业务码体系等**内容口径以项目定稿 API 约定为准**（项目规范优先于本 skill），冲突时在项目 API 设计目录 `index.md` 头部登记适配决定。
3. **Apifox 集成主路径**：md 权威源 → `scripts/md2openapi.py` 生成 OpenAPI 3.0 JSON → Apifox 导入。人工录入是备选路径，`apifox-import-checklist.md` 仍可用于对照。
4. **转换脚本兼作格式机审**：`md2openapi.py` 严格按 §4/§5 文法解析，不符合 11 节模板结构或 7 列字段表文法即报错并给出文件名 + 行号定位，不静默跳过、不猜测容错。
5. **依赖**：需要同仓库的 `dbdesign` skill 作为字典与数据域参照；本 skill 不实现运行时 harness。
