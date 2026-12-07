# VibeHarness

用混合多模型工作流完成真实项目交付：把 Claude Code、Codex、GLM、Kimi、DeepSeek 等现有工具的 CLI 调度起来，配上可复用的工作流 skill，再加一份写在仓库里的书面流程。

不做自己的 harness，只把现有 harness 用起来。

## 现在仓库里有什么

- [`docs/workflow.md`](docs/workflow.md)：书面流程。固定的步骤清单，人和任何 agent 都能照着走，不靠模型每次现编。
- [`skills/`](skills/)：可复用的工作流 skill
  - [`dbdesign`](skills/dbdesign/)：数据库设计（PDManer / Markdown 双向同步）
  - [`apidesign`](skills/apidesign/)：API 设计（OpenAPI 3.x + Apifox，依赖 dbdesign）
  - [`mixed-model-sdd`](skills/mixed-model-sdd/)：可配置混合模型 SDD（任务分级、跨厂家执笔与评审；厂家池由使用者提供路由配置）
- [`knowledge/`](knowledge/)：知识库目录约定。每完成一块交付，把问题、答案和理由记到 `knowledge/entries/`，以后手动拿来改流程。

## 怎么用

1. 先读 [`docs/workflow.md`](docs/workflow.md)，按里面的步骤走。
2. 需要某个 skill 时，按 [`skills/README.md`](skills/README.md) 和该 skill 的 `SKILL.md` 使用。`mixed-model-sdd` 的路由配置由使用者自己写 YAML 传入，仓库里的 `fixtures/routing.example.yaml` 只是样例。
3. 每块交付做完，按 [`knowledge/README.md`](knowledge/README.md) 记一条。

## 当前状态

- 三个 skill 已经在仓库里。
- 书面流程和知识库结构已经写进仓库，但只是**目录约定和记录习惯**：没有程序自动执行流程，也没有程序自动读取知识库、自动优化。
- 这不是一个开箱即用的运行时。

## 许可证

本仓库采用 [MIT License](LICENSE)。
