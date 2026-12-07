# TKT_Venue -- 场馆

> [<- 返回汇总](index.md) | 模块：TKT | 主键：VenueCode（业务主键）

场馆基础信息表 + 多 provider 接口对接边界。VenueCode 是 DemoTicket 自有业务编码，Provider ID 仅作外部系统映射。DisplayConfig JSON 装非搜索用展示字段，ProviderConfig JSON 装 provider 名称快照。

## 字段定义

| # | 字段代码 | 显示名称 | 数据域 | 说明 | 不空 | 默认值 | 主键 | 自增 | 数据类型 | 长度 | 小数位 | 数据字典 | UI建议 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | VenueCode | 场馆编码 | domains_Code | 业务主键 / VEN-{ts}-{hex} | Y | - | Y | N | varchar | 50 | - | - | - |
| 2 | VenueName | 场馆全名 | domains_Title | 场馆展示全名 | N | "" | N | N | varchar | 200 | - | - | Input_TextBox |
| 3 | ProviderType | 接口类型 | domains_Code | ExtTicket / MockProvider / MockGate | Y | "ExtTicket" | N | N | varchar | 50 | - | - | Input_Select |
| 4 | ProviderVenueId | 接口场馆ID | domains_Code | provider 侧场馆主键 | N | "" | N | N | varchar | 50 | - | - | - |
| 5 | ProviderOrgId | 接口组织ID | domains_Code | provider orgId | N | "" | N | N | varchar | 50 | - | - | - |
| 6 | ProviderCompanyId | 接口公司ID | domains_Code | provider companyId | N | "" | N | N | varchar | 50 | - | - | - |
| 7 | ProviderSaleOrgId | 接口销售组织ID | domains_Code | provider saleOrgId / 下单必传 | N | "" | N | N | varchar | 50 | - | - | - |
| 8 | DisplayConfig | 展示配置 | domains_JsonData | JSON: shortName / address / phone | N | "{}" | N | N | longtext | - | - | - | Input_JsonSetting |
| 9 | ProviderConfig | 接口配置 | domains_JsonData | JSON: providerOrgName 快照 | N | "{}" | N | N | longtext | - | - | - | Input_JsonSetting |
| 10 | Status | 状态 | domains_Status | 1=在线 2=下架 3=归档 | Y | 1 | N | N | smallint | - | - | Dict_VenueStatus | - |
| 11 | CreatedBy | 创建人 | domains_Code | | N | "" | N | N | varchar | 50 | - | - | - |
| 12 | CreatedDate | 创建时间 | domains_DateTime | | Y | getdate() | N | N | datetime | - | - | - | - |
| 13 | UpdatedBy | 更新人 | domains_Code | | N | "" | N | N | varchar | 50 | - | - | - |
| 14 | UpdatedDate | 更新时间 | domains_DateTime | | Y | getdate() | N | N | datetime | - | - | - | - |

## 索引

| 索引名 | 类型 | 唯一 | 字段 | 排序 | 条件 | 说明 |
|---|---|---|---|---|---|---|
| PK | PRIMARY KEY | Y | VenueCode | ASC | - | |
| UQ_Provider_Venue | INDEX | Y | ProviderType, ProviderVenueId | ASC | WHERE ProviderVenueId <> '' | 同 provider 同场馆唯一 |
| IX_Provider_Org | INDEX | N | ProviderType, ProviderOrgId | ASC | WHERE ProviderOrgId <> '' | |
| IX_Provider_Company | INDEX | N | ProviderType, ProviderCompanyId | ASC | WHERE ProviderCompanyId <> '' | |
| IX_Provider_SaleOrg | INDEX | N | ProviderType, ProviderSaleOrgId | ASC | WHERE ProviderSaleOrgId <> '' | |
| IX_Status | INDEX | N | Status | ASC | - | |
| IX_VenueName | INDEX | N | VenueName | ASC | - | 模糊搜索 |

## 逻辑实体

### LogicEntity: DisplayConfig

| 字段代码 | 显示名称 | 数据域 | 说明 |
|---|---|---|---|
| ShortName | 简称 | domains_ShortTitle | 列表筛选用 |
| Address | 地址 | domains_LongTitle | 场馆地址 |
| Phone | 电话 | domains_Code | 联系电话 |

### LogicEntity: ProviderConfig

| 字段代码 | 显示名称 | 数据域 | 说明 |
|---|---|---|---|
| ProviderOrgName | 组织名称 | domains_Title | provider 同步快照 |
| ProviderCompanyName | 公司名称 | domains_Title | provider 同步快照 |
| ProviderSaleOrgName | 销售组织名称 | domains_Title | provider 同步快照 |
