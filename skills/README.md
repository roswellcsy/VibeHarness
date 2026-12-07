# Skills

可复用的工作流 skill，按目录存放，每个 skill 包含 `SKILL.md` 及所需的 scripts、references、fixtures。

已迁入：

- `dbdesign/` 数据库设计（PDManer / Markdown 双向同步）
- `apidesign/` API 设计（OpenAPI 3.x + Apifox；依赖 `dbdesign`）
- `mixed-model-sdd/` 可配置混合模型 SDD（任务分级、跨厂家执笔与评审；厂家池由使用者传入路由配置）

`dbdesign` 与 `apidesign` 的示例统一使用虚构的 DemoTicket 场馆门票域，不含真实客户或内部项目信息。`mixed-model-sdd` 本身没有业务域示例，路由配置需由使用者设定并传入（示例见该目录 `fixtures/routing.example.yaml`）。用法见各目录下的 `SKILL.md`。

整体怎么按步骤交付，见 [`docs/workflow.md`](../docs/workflow.md)；每块交付后怎么记录问题和理由，见 [`knowledge/README.md`](../knowledge/README.md)。
