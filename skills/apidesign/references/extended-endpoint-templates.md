# 扩展 endpoint 模板（非 JSON CRUD）

11 节强模板（`endpoint-template.md`）覆盖 80%+ 的 JSON CRUD / list / read / custom-action endpoint。本文档列出剩余 7 类扩展场景的模板分支，按需引用。

---

## 1 扩展模板清单

| 类型 | endpoint-kind | 何时用 | 关键差异 |
|---|---|---|---|
| webhook | webhook | 接收外部系统回调（微信支付通知 / ExtTicket 推送）| signature 校验 / 重试幂等 / 固定返回 |
| 文件上传 | multipart-upload | 头像 / 凭证图片 / Excel 导入 | Content-Type: multipart/form-data |
| 二进制下载 | binary-download | PDF / Excel / 图片 | Response Content-Type 非 JSON |
| SSE | sse | 订单状态实时推送 / 事件流 | Content-Type: text/event-stream / 心跳 |
| batch | batch | 批量创建 / 更新 / partial success | Body 数组 + Response 含 success/failed 数组 |
| async-job | async-job | 长耗时任务（导出 / 同步）| 创建返 jobId + 轮询查询配对 |
| long-poll | long-poll | 等待事件（优先 SSE / 防火墙降级）| timeout + serverTime |

11 节模板的共通节（blockquote / 处理流程 / 关联 DB 表 / 字段来源 / 测试要点）保留；本文档仅列**差异部分骨架**。

---

## 2 各类型模板骨架

### 2.1 webhook / callback

**blockquote**:
```
> **POST** `/api/webhooks/wechat-pay-notify` | **operationId**: `handleWechatPayNotify` | **Tags**: webhook / 微信支付 | **Auth**: signature | **Content-Type**: application/json
> **Resource**: `WechatPayNotify` | **Operation**: webhook | **Idempotent**: 是（业务幂等 / 同 transactionId）| **Cacheable**: 否
> **Summary**: 接收微信支付状态通知
```

**特征**:
- Headers 含签名字段：`Wechatpay-Signature` / `Wechatpay-Serial` / `Wechatpay-Timestamp` / `Wechatpay-Nonce`
- Body 微信定义（加密 / 见 conventions 1.5）
- Response 200 必须返回固定 SUCCESS（否则微信重试）：`{ code: "SUCCESS", message: "成功" }`
- Response 4xx/5xx 业务码：`webhook-001`（签名失败）/ `webhook-002`（业务校验失败）
- 处理流程必含：(1) 校验 signature → (2) 解密 → (3) 业务幂等校验（同 transactionId 已处理则直接返回 SUCCESS）→ (4) 处理 → (5) 返回 SUCCESS
- 测试要点：合法签名 / 签名失败 / 重复 transactionId 幂等

### 2.2 文件上传（multipart-upload）

**blockquote**:
```
> **POST** `/admin/api/uploads/avatar` | **operationId**: `uploadAdminAvatar` | **Tags**: 文件 / 管理后台 | **Auth**: 管理后台 Token 必须 | **Content-Type**: multipart/form-data
> **Resource**: `Avatar` | **Operation**: create | **Idempotent**: 否 | **Cacheable**: 否
> **Summary**: 上传管理员头像
```

**Body 字段表（multipart 字段）**:
```
| 字段路径 | 类型 | 必填 | 描述 | 枚举/字典 | 约束 | 示例值 |
| file | binary | 是 | 头像图片 | - | maxSize:2MB, contentType:image/jpeg \| image/png | binary |
| altText | string | 否 | 替代文本 | - | max:200 | `"头像"` |
```

**Response 200 主字段**:
- `data.fileUrl`（string / format:uri / OSS URL）
- `data.fileSize`（number / 字节）
- `data.contentType`（string / MIME）

**业务码**: `upload-001`（文件过大）/ `upload-002`（MIME 不允许）/ `upload-003`（OSS 上传失败）

### 2.3 二进制下载（binary-download）

**blockquote**:
```
> **GET** `/admin/api/exports/orders/{exportId}` | **operationId**: `downloadOrderExport` | **Tags**: 导出 / 管理后台 | **Auth**: 管理后台 Token 必须 | **Content-Type**: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
> **Resource**: `OrderExport` | **Operation**: read | **Idempotent**: 是 | **Cacheable**: 否
> **Summary**: 下载订单导出 Excel
```

**Response 200**:
- Body: binary（Excel / 非 JSON envelope）
- Headers: `Content-Type` / `Content-Disposition: attachment; filename="..."` / `Content-Length`
- 错误时仍 envelope JSON（Content-Type: application/json）

### 2.4 SSE（Server-Sent Events）

**blockquote**:
```
> **GET** `/api/orders/{orderNo}/events` | **operationId**: `subscribeOrderEvents` | **Tags**: 订单 / 用户端 | **Auth**: 用户 Token 必须 | **Content-Type**: text/event-stream
> **Resource**: `Order` | **Operation**: custom-action | **Idempotent**: 是（重连续传）| **Cacheable**: 否
> **Summary**: 订阅订单状态变化实时事件流
```

**Response Body 格式**:
- 标准 SSE: `event: <type>\ndata: <json>\n\n`
- 事件类型：`status-change` / `ping`（心跳 30s）/ `close`
- 客户端 EventSource API 订阅
- 服务端必发心跳防代理超时（30s 一次 `event: ping`）

### 2.5 batch / partial success

**blockquote**:
```
> **POST** `/admin/api/products/batch-update-status` | **operationId**: `batchUpdateProductStatus` | **Tags**: 商品 / 管理后台 | **Auth**: 管理后台 Token 必须
> **Resource**: `Product` | **Operation**: custom-action | **Idempotent**: 是（Idempotency-Key 24h）| **Cacheable**: 否
> **Summary**: 批量更新产品状态（部分成功支持）
```

**Body 字段表**:
```
| spuCodes | array<string> | 是 | SPU 编码列表 | - | minItems:1, maxItems:100 | `["SPU-..."]` |
| targetStatus | number | 是 | 目标状态 | $dict: Dict_SpuStatus (3 态) | - | `1` |
```

**Response 200 主字段**:
- `data.successList`: array<{spuCode}> 成功项
- `data.failedList`: array<{spuCode, errorCode, errorMsg}> 失败项
- `data.totalCount` / `data.successCount` / `data.failedCount`
- HTTP 仍 200（即使部分失败 / 不是 207 Multi-Status / 与 D3=A ExtTicket envelope 一致）

### 2.6 异步任务（async-job）

两个 endpoint 配对：

**A 创建任务**:
```
> **POST** `/admin/api/exports/orders` | **operationId**: `createOrderExport` | **Operation**: create | **Idempotent**: 是（Idempotency-Key 24h）
```
Response 202:
- `data.jobId` (string / pattern:^JOB-)
- `data.statusUrl` (string / format:uri / `/admin/api/jobs/JOB-...`)
- `data.estimatedSeconds` (number / 可选)

**B 查询状态**:
```
> **GET** `/admin/api/jobs/{jobId}` | **operationId**: `getJobStatus` | **Operation**: read | **Idempotent**: 是
```
Response 200:
- `data.jobId` (string)
- `data.status` (string / `enum: [pending, running, completed, failed]`)
- `data.progress` (number / min:0, max:100)
- `data.resultUrl` (string / format:uri / completed 才有)
- `data.errorCode` (string / failed 才有)

### 2.7 长轮询（long-poll）

**blockquote**:
```
> **GET** `/api/notifications/poll` | **operationId**: `pollNotifications` | **Tags**: 通知 / 用户端 | **Auth**: 用户 Token 必须 | **Content-Type**: application/json
> **Resource**: `Notification` | **Operation**: custom-action | **Idempotent**: 是 | **Cacheable**: 否
> **Summary**: 长轮询获取新通知（超时返空 / 客户端立即重连）
```

**Query Params**:
- `since` (string / format:date-time / 必填 / 上次时间戳)
- `timeoutSeconds` (number / min:1, max:60, default:30)

**Response 200**:
- `data.notifications`: array<NotificationItem>（可空）
- `data.serverTime` (string / format:date-time)

**注**：优先 SSE / 长轮询是降级方案（防火墙不支持 SSE 时）。

---

## 3 checklist：扩展模板使用自检

- [ ] 选对扩展类型（参考 1 清单）
- [ ] 11 节共通节（blockquote / 处理流程 / 关联 DB / 字段来源 / 测试要点）保留
- [ ] 差异节按 2.X 对应模板填写
- [ ] webhook：signature 校验 + 重试幂等 + 必返 SUCCESS / FAILED
- [ ] multipart：Content-Type 正确 + 文件大小 / MIME 约束写约束列
- [ ] binary：Response Content-Type 非 JSON / 错误仍 envelope
- [ ] SSE：心跳防代理超时（≤ 30s）
- [ ] batch：success/failed 双数组 + count 三计数
- [ ] async-job：创建 + 查询 endpoint 配对 + statusUrl + jobId 命名
- [ ] long-poll：timeout + serverTime + 优先 SSE 降级方案

---

## 4 参考

- `endpoint-template.md` — 11 节强模板（共通节）
- `field-table-spec.md` — 字段表 7 列规范（含约束列）
- `error-code-conventions.md` — webhook-* / upload-* / batch-* / job-*
- `restful-elements.md` — Operation 字段含 webhook
