# CasterBlog 开发日志

> Rhodes Island Terminal — 交互式叙事聊天系统

---

## v0.3.0 — 剧本引擎核心完工 (2026-07-12)

### 新增

- **StoryParser 剧本解析器**：完整的三层流水线架构（`_normalize` → `tokenize` → `build_ast`），支持 `.txt` / `.md` / `.docx` 三种格式
- **栈式 AST 构建器**：基于 `{ }` 花括号的上下文栈解析，支持嵌套块、条件分支、结局标记
- **7 种语法指令**：
  - `<< text` — 角色对话
  - `>> text` — 用户对话
  - `/t+=毫秒/` — 延迟控制
  - `->选项名` — 分支选项
  - `/(CODE)?/` — 运行时条件判断（支持 `favorability`、`response_time`、`has_achievement()`）
  - `/else/` — 条件取反分支
  - `/ACHIEVEMENT "slug"/` — 成就触发与记录
  - `/ENDING?/` — 结局标记
- **ScriptRegistry 模型**：`compiled_json` JSONField 存储编译后的 AST，`_skip_parse` 防止信号递归
- **剧本语法文档**：`SYNTAX.md` 完整语法规范，通过 `/members/docs/syntax/` 路由访问
- **前端 AST 数据规范**：`frontend_ast_spec.md` 定义完整 JSON 数据结构与引擎播放伪代码
- **条件求值接口**：`eval_story_condition` 视图，支持游客沙盒模式（Session 存储）

### 修复

- 修复 `fullwidth ？`（U+FF1F）导致 ENDING / COND 正则无法匹配的问题
- 修复 ScriptRegistry 保存时的无限递归信号问题
- 修复 admin 内联语法文档的相对路径 404 问题

### 技术细节

- 条件表达式在后端沙盒 `eval()` 中执行，`__builtins__` 设为 `None` 防止注入
- 解析警告收集系统：tokenize 阶段自动检测无法识别的语法并报告

---

## v0.2.0 — 角色与进度系统 (2026-07-11)

### 新增

- **CharacterProfile 模型**：角色档案（名称、slug、身份、头像、心情、绝密标记）
- **UserCharacterProgress 模型**：用户-角色多对多进度追踪（解锁状态、好感度、成就列表、当前脚本节点）
- **ChatMessage 模型**：聊天消息记录（发送者类型、内容、虚拟送达时间、延迟）
- **OICQ 好友列表接口**：动态区分已解锁/未解锁/绝密角色
- **角色状态更新 API**：管理员通过 POST 更新角色实时状态

---

## v0.1.0 — 项目初始化 (2026-07-10)

### 新增

- Django 6.0 项目骨架搭建
- `core` / `articles` / `members` 三应用架构
- 明日方舟风格主界面（纯 CSS 战术背景 + SVG 晶格动画）
- 神经连接加载动画（中心Canvas + 进度模拟）
