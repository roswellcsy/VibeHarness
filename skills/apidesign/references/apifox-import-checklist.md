# md → apifox 录入对照清单

工作流（W1）：AI 写 md（主稿）→ 人手按 md 录入 apifox → apifox 改动同步回 md。本文档给出每个 md 节对应 apifox 哪个面板字段，让录入零思考。

**vendor extension 双轨设计**：4 项 OpenAPI 私有 ext（`x-resource` / `x-operation` / `x-idempotent` / `x-cacheable`）保留在接口数据中但 apifox UI 不显示；4 项 Apifox 官方扩展（`x-apifox-folder` / `x-apifox-status` / `x-apifox-name` / `x-apifox-maintainer`）才是 apifox UI 真正消费的字段。

---

## 1 整体映射

| md 元素 | apifox 面板 / 字段 | 备注 |
|---|---|---|
| frontmatter (yaml) | 项目设置 / 不直接录 | 仅作 md 元数据 |
| 文件目录（用户端 / 管理后台 / 共通）| 接口分组（folder）| 在 apifox 建对应分组 / 也可用 `x-apifox-folder` 控制 |
| `### {Method} {Path} — {中文名}` | 接口名称 + Method + URL | 中文名是显示名 / 可用 `x-apifox-name` 单独控制 |
| 顶部 blockquote 第 1 行 | Method / URL / Tags / 鉴权 / Content-Type | Method/Path/Tags/Auth/Content-Type 是 OpenAPI 标准字段 |
| 顶部 blockquote 第 1 行 operationId | 接口 operationId | 全局唯一 |
| 顶部 blockquote 第 2 行 (Resource/Operation/Idempotent/Cacheable) | **OpenAPI 私有 ext / apifox UI 不显示**（保留在数据） | 仅 codegen / Hono middleware 用 |
| 顶部 blockquote 第 3 行 Summary | 接口描述 - 顶部 summary | 短描述 |
| Path Params 表 | 请求参数 - Path 参数面板 | 7 列对应 apifox 字段 |
| Query Params 表 | 请求参数 - Query 参数面板 | 同上 |
| Headers 表 | 请求参数 - Header 参数面板 | **仅 endpoint 私有 Header 录入**；全局 Authorization 配公共参数 |
| Body 表 | 请求 Body - JSON Schema 面板 | 字段 + 嵌套 |
| Response 200 表 | 响应 - 200 OK - Schema 面板 | 字段 + 嵌套 |
| Response 4xx/5xx 表 | 响应 - 4xx/5xx + 业务错误码 | 业务码进 apifox 错误码体系 |
| 处理流程 | 接口描述 - 业务流程 markdown 区 | 文字保留 |
| 关联 DB 表 | 接口描述 - 业务说明 | 用 markdown 表 |
| 字段来源 | 接口描述 - 字段说明 | 用 markdown 表 |
| 复杂校验（可选）| 接口描述 - 业务说明 / 或 apifox 自定义脚本断言 | 文字 + 部分可转脚本 |
| 测试要点 | 测试用例 - 用例描述 | 转测试用例 |

---

## 2 字段表 7 列对应 apifox 字段（H5 修订）

apifox 参数面板字段（Path/Query/Header）：

| md 字段表列 | apifox 字段 |
|---|---|
| 字段路径（顶层名）| 参数名 |
| 类型 | 类型（string / integer / number / boolean / array / object）|
| 必填 | 是否必填 |
| 描述 | 描述 |
| 枚举/字典 | 枚举（apifox 支持 enum 列表）|
| **约束** | **校验规则**（min/max/pattern/format / apifox 高级面板）|
| 示例值 | 示例值 |

**类型映射**：

| md 类型表达 | apifox 类型 | 配合约束 |
|---|---|---|
| `string` | string | min/max/pattern/format |
| `string\|null` | string + nullable=true | 同上 |
| `string` (format:date-time) | string + format=date-time | - |
| `string` (format:email) | string + format=email | - |
| `string` (format:uri) | string + format=uri | - |
| `number` | integer 或 number（视约束）| min/max/multipleOf |
| `boolean` | boolean | - |
| `array<T>` | array | minItems/maxItems |
| `T` (schema name) | object + $ref | - |

**嵌套字段**：apifox Body / Response 用 JSON Schema 面板递归展开。md 字段表的 jsonpath（`data.items[].xxx`）在 apifox 中是嵌套层级。

**约束列对应 apifox 高级校验**：

| md 约束 | apifox 字段 |
|---|---|
| `min:1` | minLength（字符串）/ minimum（数值）|
| `max:200` | maxLength（字符串）/ maximum（数值）|
| `pattern:^TKT-` | 正则 / pattern |
| `format:date-time` | format（apifox 自动识别）|
| `default:other` | 默认值 |
| `multipleOf:0.01` | multipleOf（高级面板）|
| `minItems:1` | minItems（数组）|
| `readOnly` | readOnly |

---

## 3 Response 200 录入步骤

### 3.1 顶层结构

apifox Response 200 默认结构：

```json
{
  "success": true,
  "data": {}
}
```

按 md 字段表逐一展开：

1. `success` → boolean / 必填 / true / 描述"固定 true"
2. `data` → object / 必填 / 展开子字段

### 3.2 嵌套数组（如 `data.items`）

apifox 操作：在 `data` 对象内添加字段 `items`，类型 `array`，子项类型选 `object` 或 `$ref` 到 schema。

按 md 字段表 `data.items[].xxx` 行逐一在数组子对象内添加字段。

### 3.3 引用 schema（$ref）

如 md 写 `array<VenueItem> / $ref: VenueItem`，apifox 操作：
1. 先在数据模型面板创建 `VenueItem` schema（按 schemas.md 3.1 字段表录入）
2. Response 200 中 `data.items` 字段类型选 `array`，子项类型选 `引用模型` → `VenueItem`

---

## 4 Response 4xx/5xx + 业务码录入

apifox 支持两种错误响应：

### 4.1 HTTP 状态码响应

apifox 响应面板可以为不同 HTTP status 分别定义：

- 200 Success
- 400 Bad Request（malformed JSON / Idempotency-Key 缺失）
- 401 Unauthorized
- 409 Conflict（Idempotency-Key 冲突）
- 422 Unprocessable Entity（zod 失败 / 业务规则）
- 500 Internal Server Error

每个 status 的响应结构相同（ExtTicket envelope）：

```json
{
  "success": false,
  "errorCode": "auth-021",
  "errorMsg": "用户 Token 无效",
  "data": null
}
```

注：`idempotency-003` Replay 命中是 HTTP 200 + `success: true`（不是 4xx/5xx）+ 业务码标记 / log。

### 4.2 apifox 业务错误码（推荐）

apifox 团队版支持"全局错误码"：

1. 项目设置 → 错误码管理
2. 录入业务码（auth-001 / order-002 / refund-003 / idempotency-001/002/003 / ...）
3. endpoint 响应面板引用业务码

如未升级团队版，业务码体现在 errorMsg 字段示例 + 接口描述区。

---

## 5 Mock 规则录入

apifox 默认用"示例值"作为 mock data。md 字段表的"示例值"列直接映射。

### 5.1 高级 mock 规则

apifox 支持 `@mock` 占位符（Mock.js 规范）：

- `@id` 随机 ID
- `@cname` 随机中文名
- `@mobile` 随机手机
- `@datetime` 随机时间

如 md 示例值用 `"VEN-20260429T143052-A4F2"`，apifox 可改 mock 规则为：

```
VEN-@datetime("yyyyMMddTHHmmss")-@string("upper", 4)
```

但 md 端不写 mock 规则（保持简洁），mock 规则在 apifox 录入时按需配置。

---

## 6 公共参数录入

### 6.1 全局 Headers

如 `Authorization` 是用户端 / 管理后台公共，可在 apifox 公共参数（项目设置 → 公共参数）配置：

- 项目级：所有 endpoint 默认带
- 分组级：仅指定 folder 的 endpoint 带

md 端 `Headers` 表只列**非全局**的 endpoint 私有 header（如 `Idempotency-Key` / webhook 签名 header），全局 `Authorization` 引用 conventions 1 不在 md 列出。

### 6.2 环境变量

apifox 环境变量配置：

- `{{baseUrl}}` 不同环境（dev/test/prod）的 base URL
- `{{accessToken}}` 当前测试用户 token

md 端不维护环境变量（apifox 自有体系）。

---

## 7 接口描述区 markdown

apifox 接口描述区支持完整 markdown，可直接粘贴 md 文件中的：

- Summary
- 处理流程
- 关联 DB 表
- 字段来源
- 复杂校验（可选）
- 测试要点

录入步骤：
1. 复制 md 中除字段表 / 错误码表外的所有内容
2. 粘贴到 apifox 接口描述区
3. 字段表 / 错误码表通过 apifox 专用面板录入（不重复粘贴）

**注**：blockquote 第 2 行（OpenAPI 私有 ext / Resource/Operation/Idempotent/Cacheable）**不需要粘贴到 apifox 接口描述区** — 这些是 codegen 提示，apifox UI 不消费；如想在 apifox UI 显示对应概念，使用 8 Apifox 官方扩展。

---

## 8 apifox 数据模型（schemas.md → apifox）

### 8.1 录入步骤

1. apifox 项目 → 数据模型 → 新建模型
2. 模型名：与 schemas.md schema 名一致（如 `VenueItem` / `VenueAdminItem`）
3. 按 schemas.md schema 字段表（**7 列**）逐一添加字段
4. 嵌套引用其他模型时用 `引用模型` 选项

### 8.2 模型分组

apifox 数据模型支持分组（folder），建议：

```
数据模型/
├── 通用/
│   ├── Pagination
│   ├── CategoryNode
│   └── PayLogItem
├── M03 门票（用户端）/
│   ├── VenueItem
│   ├── SpuListItem / SpuDetail
│   ├── SkuListItem / SkuDetail
│   ├── OrderListItem / OrderDetail
│   ├── OrderItemRow
│   └── VisitorMasked
├── M03 门票（管理后台）/
│   ├── VenueAdminItem / VenueAdminDetail
│   ├── SpuAdminItem / SpuAdminDetail
│   ├── OrderAdminListItem / OrderAdminDetail
│   ├── VisitorPlain（仅 super-admin endpoint 引用）
│   └── RefundFlowRow
└── M01 商城（未来）/
```

注：`XxxItem` / `XxxAdminItem` 拆分（M6 跨端 schema 隔离）— apifox 数据模型按用户端 / 管理后台分组管理。

---

## 9 apifox 测试用例（测试要点 → 测试用例）

md `测试要点` 节的 happy / 错误 / 边界 3 条转 apifox 测试用例：

| md 测试要点 | apifox 测试用例 |
|---|---|
| happy: 存在 online 场馆返回 items | 用例名"happy_path_online_venues" / 期望 status=200 + data.items 非空 |
| 错误: DB 异常返回 internal-001 | 用例名"db_error_returns_internal_001" / 期望 errorCode="internal-001" |
| 边界: 无 online 场馆返回空数组 | 用例名"empty_when_no_online_venues" / 期望 data.items=[] |

apifox 测试用例支持断言（assert）：
- 字段存在 / 字段值等于 / 字段值匹配正则 / response time < 500ms 等

业务幂等 endpoint 额外加：
- replay 用例：同 Idempotency-Key 同 body 第二次请求 → 期望 200 + errorCode="idempotency-003"

---

## 10 双向同步流程

### 10.1 md → apifox（录入方向）

1. AI 在 md 写完 endpoint
2. 人按本 checklist 在 apifox 录入对应字段
3. 录完后 apifox 端打"已同步 md v0.X.X"标记（自定义字段或 `x-apifox-status`）

### 10.2 apifox → md（回填方向）

1. 人在 apifox 修改 endpoint（字段 / 错误码 / mock 规则）
2. 人/AI 按改动列表更新 md 文件
3. md 文件升 minor 版（v0.1.0 → v0.1.1）+ 修订记录追加

### 10.3 双向同步冲突

冲突场景：apifox 改 + md 改 同时发生 → 以 md 为优先（W1 工作流约定 md 是主稿）。

---

## 11 checklist：apifox 录入自检

- [ ] 接口分组（folder）建好（用户端 / 管理后台 / 共通）
- [ ] 数据模型（schemas.md → apifox）录入并分组（含 XxxItem / XxxAdminItem 跨端拆分）
- [ ] 公共参数（全局 Authorization）配置
- [ ] 环境变量（dev/test/prod baseUrl）配置
- [ ] 业务错误码体系录入（团队版 / 含 idempotency-001/002/003）
- [ ] 每个 endpoint 按 md 11 节对应面板录入
- [ ] 字段表 7 列 → apifox 参数 / Body / Response 字段（含约束列 → apifox 校验规则）
- [ ] 错误码表 → apifox 响应 + 业务码
- [ ] 接口描述区粘贴 md 文字段（Summary / 处理流程 / 关联 DB 表 / 字段来源 / 测试要点）
- [ ] **OpenAPI 私有 ext（Resource/Operation/Idempotent/Cacheable）不需粘贴**到 apifox UI（保留在 yaml 数据）
- [ ] **Apifox 官方扩展（13）按需配置**到对应面板
- [ ] 测试要点 → apifox 测试用例 + 断言
- [ ] 业务幂等 endpoint 含 replay 用例

---

## 12 扩展模板录入注意

非 JSON CRUD endpoint（webhook / multipart / SSE / batch / async-job 等）见 `extended-endpoint-templates.md`，apifox 录入注意：

| 类型 | apifox 配置 |
|---|---|
| webhook | Content-Type 应用 / json + signature header；Response 200 固定 SUCCESS |
| multipart-upload | Content-Type: multipart/form-data；Body 用 form-data 面板录入（不是 JSON） |
| binary-download | Response Content-Type 选 binary 或具体 MIME；不走 envelope |
| SSE | Content-Type: text/event-stream；apifox 不直接支持 SSE 测试，用 mock 规则 |
| batch | Body 数组 + Response 含 success/failed 双数组 |
| async-job | 创建 / 查询双 endpoint 配对 / statusUrl 字段 |

---

## 13 Apifox 官方扩展用法（H1 双轨 / 必读）

Apifox 官方提供以下 OpenAPI 扩展，**它们是 apifox UI 真正消费的字段**（与团队私有 `x-resource` / `x-operation` / `x-idempotent` / `x-cacheable` 不同 / apifox UI 不识别后者）：

### 13.1 标准 Apifox 扩展

| 扩展 | 用途 | 取值示例 |
|---|---|---|
| `x-apifox-folder` | apifox UI 接口分组（目录树）| `"用户端/订单"` / `"管理后台/场馆"` |
| `x-apifox-status` | 接口状态 | `"developing"` / `"released"` / `"deprecated"` |
| `x-apifox-name` | apifox UI 接口名称（中文显示）| `"场馆列表"` |
| `x-apifox-maintainer` | 责任人 | `"张三"` |

### 13.2 yaml 导出示例（双轨）

```yaml
paths:
  /api/orders/{orderNo}/refund-apply:
    post:
      operationId: applyOrderRefund
      summary: 用户发起整单退款申请
      tags: [订单, 退款, 用户端]
      security: [{ bearerAuth: [] }]

      # OpenAPI 团队私有扩展（codegen 用 / apifox UI 不显示）
      x-resource: Order
      x-operation: custom-action
      x-idempotent:
        enabled: true
        mechanism: idempotency-key
        ttl: 24h
      x-cacheable: { enabled: false }

      # Apifox 官方扩展（apifox UI 用）
      x-apifox-folder: 用户端/订单/退款
      x-apifox-status: developing
      x-apifox-name: 申请退款
      x-apifox-maintainer: 张三

      parameters: [...]
      requestBody: {...}
      responses: {...}
```

### 13.3 录入策略

- **建议**：md 端不维护 `x-apifox-*`（避免 markdown 双轨重复 / 增加 review 噪音）；导入 apifox 后人手在 apifox UI 配置 `x-apifox-folder` / `x-apifox-status` / `x-apifox-maintainer` 等；这些值不需要回写 md
- **替代**：如团队需要 yaml 导出含 `x-apifox-*`，在 md frontmatter 加 apifox 元数据节（约定字段）/ yaml 生成器读取后填入

### 13.4 与 markdown blockquote 的对应

| markdown blockquote | OpenAPI / apifox 字段 | apifox UI 显示 |
|---|---|---|
| `Tags: 订单 / 用户端` | `tags: [订单, 用户端]` | 是（接口 tags 区）|
| `Resource` | `x-resource` | 否（保留 yaml）|
| `Operation` | `x-operation` | 否（保留 yaml）|
| `Idempotent` | `x-idempotent` | 否（保留 yaml）|
| `Cacheable` | `x-cacheable` | 否（保留 yaml）|
| (无对应 / apifox UI 配置) | `x-apifox-folder` | 是（目录树） |
| (无对应 / apifox UI 配置) | `x-apifox-status` | 是（状态徽章）|
| (无对应 / apifox UI 配置) | `x-apifox-name` | 是（接口名 / 覆盖默认）|
| (无对应 / apifox UI 配置) | `x-apifox-maintainer` | 是（责任人字段）|

---

## 14 参考

- apifox 官方文档（https://apifox.com/help/）
- Apifox 官方 Swagger 扩展文档（`x-apifox-*` 完整列表）
- OpenAPI 3.x 规范（apifox 内核）
- `endpoint-template.md` — md 11 节模板
- `field-table-spec.md` — 7 列字段表（与 apifox 字段一一对应 / 含约束列）
- `error-code-conventions.md` — 错误码（HTTP + 业务码 + idempotency- 三类）
- `schemas-reuse.md` — schemas.md（→ apifox 数据模型 / 跨端拆分）
- `extended-endpoint-templates.md` — webhook / multipart / SSE / batch / async-job
- `restful-elements.md` 10 — 双轨 vendor extension yaml 导出示例
