# 错误码规范（HTTP + 业务码双层）

错误响应采用双层体系：HTTP status（传输层）+ 业务码（应用层）。每个 endpoint 用 4 列表合并展示。

---

## 1 双层体系

| 层 | 语义 | 例子 | 来源 |
|---|---|---|---|
| HTTP status | 传输层 | 200 / 400 / 401 / 403 / 404 / 422 / 500 | RFC 7231 / 9110 |
| 业务码 | 应用层 | `auth-001` / `order-002` / `refund-003` | 团队自定义 |

设计目标：
- HTTP status 让网关 / 监控 / 客户端拦截器统一处理
- 业务码让前端做精细化业务提示（如"订单已退款无法重复退款" vs "订单不存在"）

---

## 2 Response 4xx/5xx 表格规范

每个 endpoint 的 `Response 4xx/5xx` 节用 4 列表：

```markdown
| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | auth-021 | 用户 Token 无效 | 携带 token 但解码失败 |
| 422 | validation-001 | 参数验证失败 | zod 校验失败 |
| 404 | order-001 | 订单不存在 | orderNo 在 OMS_OrderInfo 不存在 / 已软删 |
| 422 | order-002 | 订单状态不允许 | Status 不在 {20, 30}（仅已支付 / 已出票可退）|
| 500 | internal-001 | 服务端异常 | DB 异常 / ExtTicket 调用异常 / 未捕获错误 |
```

---

## 3 HTTP status 标准映射

| HTTP | 语义 | 用途 | 业务码前缀 |
|---|---|---|---|
| 200 | OK | 成功响应（含 idempotency-003 replay 命中）| n/a（成功 envelope `{success: true}`）|
| 201 | Created | 创建成功（POST 创建场景，但本项目仍用 200 + envelope）| 不用 |
| 202 | Accepted | 异步任务受理 | async-job 创建场景 |
| 204 | No Content | 无返回体（不用 / 用 200 + envelope）| 不用 |
| 400 | Bad Request | **请求格式错误 / malformed JSON / unsupported content-type** | `validation-` / `idempotency-` |
| 401 | Unauthorized | 鉴权失败 / token 无效 | `auth-` |
| 403 | Forbidden | 权限不足（已鉴权但无权限）| `forbidden-` |
| 404 | Not Found | 资源不存在 | `{resource}-001`（如 `order-001`）|
| 409 | Conflict | 资源冲突 / 幂等键冲突 | `idempotency-002` / `conflict-` |
| 422 | Unprocessable Entity | **zod 校验失败 / 业务规则不允许（资源存在但状态不允许）**| `validation-` / `{resource}-002+` |
| 429 | Too Many Requests | 限流 | `rate-limit-` |
| 500 | Internal Server Error | 服务端异常 | `internal-` |
| 502 | Bad Gateway | 上游服务异常（如 ExtTicket 不可达）| `upstream-` |
| 503 | Service Unavailable | 服务暂不可用 | `service-` |

### 3.1 200 vs 201

本项目统一用 200 + envelope `{success: true, data}`，不用 201（与 ExtTicket 风格 D3=A 决策一致）。

### 3.2 401 vs 403

| 401 | 403 |
|---|---|
| 未鉴权 / token 缺失 / token 无效 / token 过期 | 已鉴权但无权限 |
| 客户端补 token 后可再试 | 客户端账号权限不够，再试无用 |

例：
- A14b 解密 endpoint 普通管理员账号 → **403** `forbidden-001`（已登录但 role 不够）
- A14b 解密 endpoint token 缺失 → 401 `auth-021`（未登录）

### 3.3 400 vs 422（M5 修订 / 团队规则唯一化）

**团队规则**（D3=A ExtTicket 风格 / 强制单一）：

| 状态码 | 用途 | 业务码 |
|---|---|---|
| **400** | malformed JSON / unsupported content-type / Idempotency-Key 缺失 等"请求层格式" | `validation-001`（仅 JSON 解析失败）/ `idempotency-001` |
| **422** | zod 校验失败 / 业务规则不允许 / 资源存在但状态不允许 等"应用层语义" | `validation-002`（zod 失败）/ `{resource}-002+` |

**实际应用**：
- 字段类型错（如 `quantity` 应是 number 但传 string）→ 400 `validation-001`（JSON 不能解析为业务类型）
- 字段缺失（必填没传）→ **422** `validation-002`（zod 校验业务规则失败）
- 字段格式不合法（如 `email` 不符合 format）→ **422** `validation-002`
- 业务状态不允许（如订单 Status=10 不能退款）→ **422** `{resource}-002`
- Idempotency-Key 缺失 → 400 `idempotency-001`
- Idempotency-Key 冲突 → **409** `idempotency-002`
- 受不支持的 Content-Type → 400 `validation-003`

简化记忆：**400 = 服务器看不懂请求；422 = 服务器看懂了但拒绝**。

---

## 4 业务码命名规则

### 4.1 命名模式

```
{module}-{nnn}
```

- `module`：业务模块或全局类别 / kebab-case
- `nnn`：3 位数字 / 全局唯一 within module / 从 001 开始递增

### 4.2 标准 module 前缀

| 前缀 | 业务范围 | 示例 |
|---|---|---|
| `auth-` | 认证 / token / 登录 | `auth-001` / `auth-021` / `auth-030` |
| `validation-` | 参数验证 | `validation-001`（JSON 解析失败 → 400）/ `validation-002`（zod 失败 → 422）|
| `internal-` | 服务端异常 | `internal-001` / `internal-002` |
| `forbidden-` | 权限拒绝 | `forbidden-001` / `forbidden-002` |
| `idempotency-` | 幂等键问题 | `idempotency-001` / `idempotency-002` / `idempotency-003`（详见 4.3）|
| `rate-limit-` | 限流 | `rate-limit-001` |
| `upstream-` | 上游服务 | `upstream-extticket-001` / `upstream-wechat-001` |
| `not-found-` | 通用资源不存在 | `not-found-001` |
| `webhook-` | webhook 回调专用 | `webhook-001`（签名失败）/ `webhook-002`（业务校验失败）|
| `upload-` | 文件上传 | `upload-001`（过大）/ `upload-002`（MIME）/ `upload-003`（OSS 失败）|
| `batch-` | 批量操作 | `batch-001`（部分失败）|
| `job-` | 异步任务 | `job-001`（任务不存在）/ `job-002`（任务失败）|

### 4.3 idempotency- 三类场景（H6 必读）

业务幂等 endpoint（POST + Idempotency-Key）必须覆盖三类场景：

| 业务码 | HTTP | 描述 | 触发场景 | 客户端处理 |
|---|---|---|---|---|
| `idempotency-001` | 400 | Key 缺失 | 业务幂等 POST 未传 Idempotency-Key header | 客户端生成 UUID 重试 |
| `idempotency-002` | 409 | Key 冲突 | 同 key 不同 body / 服务器认为 body 漂移 | 客户端检查 body 一致性 / 用新 key 重试 |
| `idempotency-003` | 200 | Replay 命中 | 同 key 同 body / 返回原响应 / 仅 log 标记 | **不视为错误**（业务码作用是让客户端识别"这是 replay 不是新创建"）|

**TTL 约定**：Idempotency-Key 24h 失效（详见 conventions.md 4）。客户端应在 24h 内对同 key 用同 body 重试。

### 4.4 模块业务码前缀

| 前缀 | 模块 | 示例 |
|---|---|---|
| `venue-` | 场馆 | `venue-001` / `venue-002` |
| `product-` | 产品 SPU/SKU | `product-001` / `product-002` |
| `order-` | 订单 | `order-001` / `order-002` / `order-003` |
| `refund-` | 退订 | `refund-001` / `refund-003` / `refund-004` |
| `category-` | 分类 | `category-001` |
| `payment-` | 支付 | `payment-001` |

### 4.5 命名约束

- kebab-case（连字符）
- 数字 3 位（001 / 002 / ... / 999）
- 全局唯一在 module 内（不同 module 可同号 / 不允许同 module 同号）
- 注册到 conventions 2.2 后才可用

---

## 5 conventions 2.2 全局业务码注册表（4 列）

```markdown
### 2.2 全局业务码注册表

| 业务码 | HTTP status | 描述 | 触发场景 |
|---|---|---|---|
| auth-001 | 401 | wx.login code 无效 | code 已用 / code 过期 |
| auth-002 | 502 | 微信 API 调用失败 | 上游微信服务异常 |
| auth-021 | 401 | 用户 Token 无效 | 携带 token 但 JWT 解码失败 |
| auth-022 | 401 | 用户 Token 过期 | exp 已过 / 客户端应换 refresh token |
| auth-030 | 401 | 端不匹配 | 用户 token 调管理后台 endpoint |
| validation-001 | 400 | JSON 解析失败 | malformed JSON / 字段类型不可解析 |
| validation-002 | 422 | zod 校验失败 | 字段缺失 / 格式不合法 / 业务规则违反 |
| validation-003 | 400 | Content-Type 不支持 | 不支持的 Content-Type |
| idempotency-001 | 400 | Idempotency-Key 缺失 | 业务幂等 POST 未传 |
| idempotency-002 | 409 | Idempotency-Key 冲突 | 同 key 不同 body |
| idempotency-003 | 200 | Replay 命中 | 同 key 同 body / 返回原响应（不视为错误）|
| internal-001 | 500 | 服务端异常 | DB 异常 / 未捕获错误 |
| forbidden-001 | 403 | 权限不足 | role 不够（如非 super-admin 调 A14b）|
| order-001 | 404 | 订单不存在 | orderNo 在 OMS_OrderInfo 不存在 / 已软删 |
| order-002 | 422 | 订单状态不允许 | Status 不在允许集合 |
| order-003 | 403 | 订单不属于当前用户 | OrderInfo.UserCode ≠ token UserCode（用户端）|
| refund-001 | 422 | 当前订单状态不允许退款 | Status 不在 {20, 30} |
| refund-003 | 422 | 退款原因必填 | reason 为空 / 长度 0 |
| refund-004 | 404 | 未找到成功付款流水 | Orders_PayLog PayType=1 缺失 |
| ...（继续注册）| | | |
```

---

## 6 错误响应 envelope（D3=A ExtTicket 风格）

```json
{
  "success": false,
  "errorCode": "auth-021",
  "errorMsg": "用户 Token 无效",
  "data": null
}
```

详见 `conventions.md 2.1`。

---

## 7 错误码 endpoint 私有 vs 全局

### 7.1 全局码（conventions 2.2）

跨 endpoint 复用 / 至少 2 处用到 / 注册表中。

例：`auth-*` / `validation-001/002/003` / `idempotency-001/002/003` / `internal-001`

endpoint Response 4xx/5xx 表中可以引用：

```markdown
| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | auth-021 | 用户 Token 无效 | （引用 conventions 2.2）|
```

### 7.2 endpoint 私有码

仅本 endpoint 用 / 不在 2.2 注册。

写法：直接在 endpoint Response 4xx/5xx 表中定义，不写"引用 conventions 2.2"。

如：

```markdown
| 422 | order-issue-001 | 出票失败：ExtTicket 拒单 | ExtTicket F.1 createOrder 返回业务错误 |
```

### 7.3 何时升级私有码 → 全局码

私有码在 2+ endpoint 用到时，迁移到 2.2 注册表。

---

## 8 错误码 endpoint 撰写示例

### 8.1 普通 endpoint（U6 getOrder）

```markdown
**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | auth-021 | 用户 Token 无效 | （全局 2.2）|
| 401 | auth-022 | 用户 Token 过期 | （全局 2.2）|
| 404 | order-001 | 订单不存在 | orderNo 不存在 / 不属于当前用户 / 已软删 |
| 500 | internal-001 | 服务端异常 | DB / 未捕获错误 |
```

### 8.2 业务幂等 endpoint（U7 applyOrderRefund）

```markdown
**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 400 | idempotency-001 | Idempotency-Key 缺失 | Headers 未传 Idempotency-Key |
| 409 | idempotency-002 | Idempotency-Key 冲突 | 同 key 不同 body / 服务器拒绝 |
| 200 | idempotency-003 | Replay 命中（不是错误）| 同 key 同 body / 返回原响应 |
| 401 | auth-021 | 用户 Token 无效 | （全局 2.2）|
| 404 | order-001 | 订单不存在 | orderNo 不存在 / 不属于当前用户 / 已软删 |
| 422 | order-002 | 订单状态不允许 | Status ∉ {20, 30} |
| 422 | refund-001 | 当前订单状态不允许退款 | 同 order-002 但语义聚焦退款 |
| 422 | refund-003 | 退款原因必填 | reason 为空 |
| 422 | validation-002 | 参数验证失败 | zod 校验失败 |
| 500 | internal-001 | 服务端异常 | DB / 外部票务接口 / 未捕获错误 |
```

### 8.3 webhook endpoint（handleWechatPayNotify）

```markdown
**Response 4xx/5xx**

| HTTP | 业务码 | 描述 | 触发场景 |
|---|---|---|---|
| 401 | webhook-001 | 签名校验失败 | Wechatpay-Signature 不匹配 / 时间戳过期 |
| 422 | webhook-002 | 业务字段校验失败 | 解密后字段不合法 |
| 500 | internal-001 | 服务端异常 | DB / 未捕获错误（微信会重试）|
```

注：webhook 的 `Response 200` 必须返回固定 SUCCESS（即使业务处理失败 / 否则微信重试）。错误时 webhook 内部 log + 后续补偿 / 不通过 HTTP 错误码通知微信。

---

## 9 checklist：错误码撰写自检

### 9.1 表格 / 状态码
- [ ] Response 4xx/5xx 用 4 列表（HTTP / 业务码 / 描述 / 触发场景）
- [ ] HTTP status 选择符合 3 标准映射
- [ ] **400 = malformed / 422 = zod 失败 / 业务拒绝**（团队规则唯一化）
- [ ] 鉴权失败用 401（不用 403）/ 已鉴权权限不足用 403
- [ ] 资源不存在用 404 / 业务规则不允许用 422
- [ ] 上游异常用 502（区别于 500）
- [ ] 限流用 429

### 9.2 业务码
- [ ] 业务码命名 kebab-case + 3 位数字
- [ ] 业务码前缀 ∈ 4.2 标准前缀 或 4.4 模块前缀
- [ ] 全局码引用 conventions 2.2（无需重复定义）
- [ ] 私有码描述详细 + 触发场景具体

### 9.3 业务幂等（H6）
- [ ] 业务幂等 POST endpoint 必含 idempotency-001/002/003 三类场景
- [ ] idempotency-003 标 HTTP 200（不是错误 / 但作业务码标记）
- [ ] Idempotency-Key TTL 与 conventions 4 一致（24h）

### 9.4 webhook
- [ ] webhook endpoint Response 200 固定 SUCCESS
- [ ] webhook-001 签名失败 / webhook-002 业务校验失败

---

## 10 参考

- conventions.md 2 错误响应规范
- conventions.md 2.1 envelope 格式
- conventions.md 2.2 全局业务码注册表
- conventions.md 4 幂等性
- restful-elements.md 7 Idempotent 字段
- RFC 7231 / 9110 HTTP semantics
- ExtTicket 错误风格（D3=A 决策）
