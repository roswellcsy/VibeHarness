# 状态字段 ↔ DB Dict 联动规范

API 状态字段必须与 DB Dict_* 字典一一对应。机审钩子是字段表"枚举/字典"列的 `$dict: Dict_X (N 态)` 引用，**取值集合集中维护在 conventions 13**。

---

## 1 设计目标

1. **单点修改源**：DB 字典变更 → conventions 13 同步 → 所有 endpoint 字段表自动生效（仅引用字典名 + 数量）
2. **机审一致性**：codex 通过 `$dict:` 引用直接 grep DB 字典定义校验
3. **派生字段透明**：API 自定义枚举（`enum: [...]`）必须在 conventions 10 注册派生规则

---

## 2 状态字段三种暴露形态

### 2.1 直传 DB 数值

DB Status 字段 → API 同名/同值字段。

```markdown
| data.items[].status | number | 是 | 订单状态 | $dict: Dict_OrderStatus (6 态) | - | 20 |
```

适用：状态语义稳定 / 前端能直接用数值判断 / 不需要字面量。

### 2.2 直传 DB 字符串

DB 字符串字段（如 `ProductType`）直接暴露。

```markdown
| data.items[].productType | string | 是 | 产品大类 | $dict: Dict_ProductType (2 态) | - | "Ticket" |
```

### 2.3 派生字面量

DB 数值 → API 字面量（在 BFF 派生）。

```markdown
| data.items[].displayCode | string | 是 | 派生展示码 / 见 conventions 10.1 | enum: [pending_pay, paid, issued, canceling, canceled, refunding, refunded, issue_failed] | - | "paid" |
```

适用：前端需要字面量直接用 / 状态映射含业务规则（如 `Status=20 + Issued=null → "paid"` / `Status=20 + Issued!=null → "issued"`）/ 派生规则在 conventions 10 注册。

---

## 3 conventions 13 集中映射格式

每字典格式：

```markdown
### 13.X Dict_XXX (N 态)

| DB 取值 | DB 中文名 | API 暴露 | API 字面量 | 用法 | 引用 endpoint |
|---|---|---|---|---|---|
| {value} | {name} | {是/仅管理后台/否} | {字面量 或 (不暴露)} | {request 过滤 / response 展示 / 状态机切换} | {endpoint 列表} |

派生字段映射（如有 / 见 conventions 10.X）：
- DB Status → API displayCode 字面量
```

### 3.1 示例 13.7 Dict_OrderStatus (6 态)

```markdown
### 13.7 Dict_OrderStatus (6 态)

| DB 取值 | DB 中文名 | API 暴露 | API 字面量 | 用法 | 引用 endpoint |
|---|---|---|---|---|---|
| 10 | 待支付 | 是（数值）| `10` | response status 字段 | U5/U6/A13/A14 |
| 20 | 已支付 | 是（数值）| `20` | response status 字段 | 同上 |
| 30 | 已出票 | 是（数值）| `30` | response status 字段 | 同上 |
| 40 | 取消中 | 是（数值）| `40` | response status 字段 | 同上 |
| 50 | 已取消 | 是（数值）| `50` | response status 字段 | 同上 |
| 60 | 已退款 | 是（数值）| `60` | response status 字段 | 同上 |

派生字段映射（见 conventions 10.1 displayCode）：

| DB Status | 派生条件 | displayCode 字面量 |
|---|---|---|
| 10 | - | `pending_pay` |
| 20 | IssuedDate IS NULL | `paid` |
| 20 | IssuedDate IS NOT NULL | `issued` |
| 30 | - | `issued` |
| 40 | - | `canceling` |
| 50 | RefundedDate IS NULL | `canceled` |
| 50 | RefundedDate IS NOT NULL | `refunding` |
| 60 | - | `refunded` |
| - | issue_failed PayLog 存在 | `issue_failed` |
```

endpoint 字段表只引用字典名 + 数量：

```markdown
| status | number | 是 | 订单状态 | $dict: Dict_OrderStatus (6 态) | - | 20 |
| displayCode | string | 是 | 派生展示码 / 见 conventions 10.1 | enum: [pending_pay, paid, issued, canceling, canceled, refunding, refunded, issue_failed] | - | "paid" |
```

---

## 4 9 字典清单（M03 v0.1.0 范围）

| # | 字典 | 来源 DB 文件 | 取值数 | 涉及 API 字段 |
|---|---|---|---|---|
| 13.1 | Dict_VenueStatus | db-design/m03-tickets.md 3.1.附 | 3（1/2/-100）| U1 / A1-A6 status |
| 13.2 | Dict_ProductType | db-design/m03-tickets.md 3.2.附 | 2（Ticket/Card）| U2/U3/A7-A12 productType |
| 13.3 | Dict_ProviderShelfStatus | db-design/m03-tickets.md 3.2.附 | 待清点 | A7-A12 providerShelfStatus（管理后台） |
| 13.4 | Dict_SpuStatus | db-design/m03-tickets.md 3.2.附 | 待清点 | A7-A12 spu status |
| 13.5 | Dict_SeasonTier | db-design/m03-tickets.md 3.3.附 | 5+（待 ExtTicket 调研）| U3/A9 seasonTier |
| 13.6 | Dict_SkuStatus | db-design/m03-tickets.md 3.3.附 | 待清点 | U3/A9 sku status |
| 13.7 | Dict_OrderStatus | db-design/00-common-order.md 2.附 | 6（10/20/30/40/50/60）| U4-U7 / A13-A21 status + 派生 displayCode |
| 13.8 | Dict_OrderItemStatus | db-design/00-common-order.md 3.附 | 待清点 | U6/A14 行项 status |
| 13.9 | Dict_IdType | db-design/00-common-order.md 3.附 | 4（1/2/3/4）| U6/A14/A14b idType |

数量提示注意：
- "待清点" 表示 DB 字典定义已存在但本 plan 尚未对齐数量 / Step 4 实施时确定
- 数量在 endpoint 字段表中的写法：`$dict: Dict_OrderStatus (6 态)` / 数量变更时同步更新

---

## 5 状态字段命名约定

| 字段名 | 含义 | 类型 | 用法 |
|---|---|---|---|
| `status` | DB 数值直传 | `number` | 通用状态字段 |
| `displayCode` | 字面量派生 | `string` | 用户端展示（含业务规则的状态映射）|
| `refundSubStatus` | 字面量派生 | `string\|null` | 退订流程子状态（仅退订相关 endpoint）/ **必填:否**（仅退款流程返回）|
| `productType` | DB 字符串直传 | `string` | 产品大类（Ticket/Card）|
| `idType` | DB 数值直传 | `number` | 证件类型 |
| `providerShelfStatus` | DB 数值直传 | `number` | 接口货架态（管理后台可见）|
| `seasonTier` | DB 数值直传 | `number` | 价格档 |

不要混用：
- `status` 与 `displayCode` 不互相替代（都暴露 / 但语义层不同）
- 同一个 endpoint 不同时定义 `orderStatus` 和 `status`（用 `status` 一个名）

---

## 6 状态字段联动校验（codex 用法）

### 6.1 字典存在性校验（严谨 grep / L3 修订）

不能用宽泛 grep（会误命中注释 / 引用 / 旧版本）。用标题锚或字典定义锚：

```bash
# 查 API 字段表中所有 $dict 引用
grep -RhoE '\$dict:[[:space:]]*Dict_[A-Za-z0-9_]+' api-design/ \
  | sed -E 's/.*(Dict_[A-Za-z0-9_]+).*/\1/' \
  | sort -u
# 输出：Dict_OrderStatus / Dict_VenueStatus / Dict_IdType / ...

# 验证每个字典存在于 conventions 13 或 DB 文件
for d in $(grep -RhoE '\$dict:[[:space:]]*Dict_[A-Za-z0-9_]+' api-design/ \
            | sed -E 's/.*(Dict_[A-Za-z0-9_]+).*/\1/' | sort -u); do
  grep -RqnE "(^### .*${d}[[:space:]]*\(|^### .*${d}\$|defKey.*${d})" \
    api-design/共通/conventions.md db-design/ \
    || echo "MISSING $d"
done
```

锚点解释：
- `^### .*${d}\s*\(` — 匹配 conventions 13 标题 `### 13.7 Dict_OrderStatus (6 态)`
- `^### .*${d}\$` — 匹配 DB 文件附录标题 `### Dict_OrderStatus 字典`
- `defKey.*${d}` — 匹配 PDManer JSON 风格 `"defKey": "OrderStatus"`

### 6.2 数量提示一致性校验

```bash
# 提取 API 字段表的数量提示
# $dict: Dict_OrderStatus (6 态) → {Dict_OrderStatus: 6}
grep -RhoE '\$dict:[[:space:]]*Dict_[A-Za-z0-9_]+[[:space:]]*\([0-9]+[[:space:]]*态\)' api-design/ \
  | sort -u

# 与 conventions 13 的字典定义行数比对
# 每个 13.X 表格的有效数据行数应等于"N 态"
# 完整脚本：略 / 视团队工程化决定是否实现
```

### 6.3 派生字段映射完备性校验

派生字段（如 `displayCode`）的 `enum: [...]` 取值必须在 conventions 10 注册映射规则。

```bash
# 提取 enum: [a, b, c] 的取值
grep -RhoE 'enum:[[:space:]]*\[[^\]]+\]' api-design/ \
  | sed -E 's/enum:[[:space:]]*\[([^\]]+)\]/\1/' \
  | tr ',' '\n' | tr -d ' ' | sort -u

# 验证每个 enum 值都有对应 DB → API 派生条件
grep -A 30 "10.1 displayCode" api-design/共通/conventions.md
```

---

## 7 状态字段 endpoint 清单（M03 v0.1.0 范围）

### 7.1 含 `status`（DB 数值直传）的 endpoint

- U5 listMyOrders（status / Dict_OrderStatus）
- U6 getOrder（status + 行项 itemStatus / Dict_OrderStatus + Dict_OrderItemStatus）
- A1 listVenuesAdmin（status / Dict_VenueStatus）
- A3 getVenueAdmin（status / Dict_VenueStatus）
- A7 listProductsAdmin（status / Dict_SpuStatus）
- A9 getProductAdmin（status + skuList[].status / Dict_SpuStatus + Dict_SkuStatus）
- A13 listOrdersAdmin（status / Dict_OrderStatus）
- A14 getOrderAdmin（status + items[].itemStatus / Dict_OrderStatus + Dict_OrderItemStatus）

### 7.2 含 `displayCode`（派生字面量）的 endpoint

- U5 listMyOrders
- U6 getOrder
- A13 listOrdersAdmin（管理后台也用 displayCode）
- A14 getOrderAdmin

### 7.3 含 `refundSubStatus`（派生字面量 / 条件返回）的 endpoint

- U5 listMyOrders（refundSubStatus / `必填:否` / 仅退款流程订单返回）
- U6 getOrder（同上）
- A17 listRefunds
- A18-A21 退订状态机 endpoint 输入/输出含 refundSubStatus

### 7.4 含 `productType`（DB 字符串直传）的 endpoint

- U2 listProducts / U3 getProduct
- A7-A12 产品 CRUD

### 7.5 含 `idType`（DB 数值直传）的 endpoint

- U4 createOrder（visitors[].idType）
- U6 getOrder（visitors[].idType）
- A14 getOrderAdmin（visitors[].idType）
- A14b getOrderVisitorsDecrypted（visitors[].idType）

---

## 8 checklist：状态字段撰写自检

- [ ] 字段表"枚举/字典"列引用 `$dict: Dict_X (N 态)` 或 `enum: [a, b, c]`
- [ ] `$dict` 仅引用字典名 + 数量提示，**不硬编码取值列表**（取值集中维护在 13）
- [ ] `enum` 用数组语法 `[a, b, c]`（不用 `a/b/c`）
- [ ] `$dict` 引用的字典在 conventions 13 有定义
- [ ] `$dict` 数量与 13 字典表行数一致
- [ ] `enum` 派生字段在 conventions 10 注册映射规则
- [ ] 字段名遵循 5 命名约定（status / displayCode / refundSubStatus / ...）
- [ ] 同 endpoint 不混用 status 与同义字段（不写 orderStatus + status）
- [ ] 用户端不暴露管理后台专属状态（如 ProviderShelfStatus）
- [ ] 条件返回的状态字段（如 `refundSubStatus`）标 `必填:否` + 描述列写触发条件

---

## 9 参考

- `field-table-spec.md` — 字段表 7 列规范
- `error-code-conventions.md` — 错误码命名（与状态字段独立 / 错误码不属于状态）
- `api-design/共通/conventions.md` 13 — DB Dict ↔ API 字段映射集中段
- `api-design/共通/conventions.md` 10 — 派生字段规则
- `db-design/m03-tickets.md` / `00-common-order.md` — 字典定义源
- `dbdesign/SKILL.md` §5 — 数据字典规范
