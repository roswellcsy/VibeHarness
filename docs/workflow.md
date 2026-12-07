# 书面流程

## 目的

用「隔离工作树并行写代码的工具（如 Orca）+ 本仓库的可复用 skill + 这份书面流程」完成一次真实交付。

日常入口可以是 Grok Bot，也可以是别的 agent 或人，只要能读文件、按文件里的步骤做事就行。流程不绑定某一家模型。

## 这份文档是什么

- 下面的步骤是**固定写在仓库里的文字**。每次开工照着走，不要让模型每次现编一套流程。
- 步骤可以改，但只通过改这个文件来改，改动要有依据（见 [knowledge/README.md](../knowledge/README.md)）。
- 这份流程**不是**一个 harness 或运行时：没有脚本去调度 agent，没有程序自动执行这些步骤。执行的是读这份文档的人或 agent。

## 固定步骤

按顺序做。每一步做完在交接里留下结果或链接。

- [ ] **1. 弄清要交付什么**
  用一两句话写下：这次交付的结果是什么、怎么算完成（验收条件）、明确不做什么。不清楚就先问清楚，再往下走。

- [ ] **2. 拆块，判断哪些能并行**
  把交付拆成若干小块。互相不改同一批文件的块可以并行；会互相影响的块按先后做。

- [ ] **3. 选 skill 并按它的做法做**
  - 数据库设计 / 表结构 / PDManer 同步：用 [`skills/dbdesign`](../skills/dbdesign/SKILL.md)
  - API 设计 / OpenAPI / Apifox：用 [`skills/apidesign`](../skills/apidesign/SKILL.md)（依赖 dbdesign 的字典）
  - 派发实施、跨厂家执笔与评审、工作树隔离、收卡：用 [`skills/mixed-model-sdd`](../skills/mixed-model-sdd/SKILL.md)，路由配置由使用者自己提供
  - 这块用不到任何 skill 就跳过，不要硬套。
  各 skill 的用法见 [`skills/README.md`](../skills/README.md)。

- [ ] **4. 实现**
  并行的块各开一个隔离工作树，互不干扰；串行的块在一个工作树上接着做。按第 1 步的验收条件检查。

- [ ] **5. 评审与收口**
  按所用 skill 的评审规则做。没有用 skill 时，至少自己对照验收条件过一遍，把没做完或拿不准的地方列出来。

- [ ] **6. 写交接**
  写一份交接说明：做了什么、改了哪些文件、怎么验证的、还剩什么没做、下一步建议。

- [ ] **7. 记知识库**
  把这次交付里遇到的问题、给出的答案、这么做的理由，记到 `knowledge/entries/`。写法见 [knowledge/README.md](../knowledge/README.md)。

- [ ] **8. （可选）回头改这份流程**
  每隔一段时间翻一下 `knowledge/entries/`，如果有反复出现的问题或更好的做法，就手动修改本文件。没有程序会自动读这些记录。

## 相关

- 知识库记法：[knowledge/README.md](../knowledge/README.md)
- skill 列表与用法：[skills/README.md](../skills/README.md)
