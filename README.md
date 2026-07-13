[README.md](https://github.com/user-attachments/files/29974279/README.md)
# PRTS-Cyainos

> **A Personal Tactical Terminal After Catastrophe**
>
> 罗德岛微型数字终端 · [nya.我爱你](https://nya.我爱你)

---

## 项目定位

PRTS-Cyainos 不是传统博客。

它是一个融合 **技术博客 / 游戏平台 / 叙事系统 / 社区养成 / 虚拟经济 / 实体奖励** 于一体的数字终端。用户进入网站后，不是在"浏览网页"，而是在**操作一台属于罗德岛世界观下的个人战术终端**。

```
传统博客：首页 → 文章列表 → 分类 → 标签

PRTS：    终端大厅
          ├── 作战档案（文章）
          ├── 战术模拟（游戏）
          ├── 基建中控（社区）
          ├── 人事档案（干员）
          └── 物资采购（商店）
```

### 核心设计目标

1. **让博客像游戏** — 每一个操作都是终端交互，每一篇文章都是作战任务
2. **形成行为闭环** — 阅读 → 获得资源 → 抽取干员 → 提升收益 → 兑换奖励 → 回流社区
3. **构建长期成长** — 用户账号 + 角色养成 + 成就系统 + 虚拟经济 + 实体奖励

---

## 总体架构

```
PRTS-Cyainos
├── Core Foundation      # 全局状态机 / 事件总线 / 权限 / 云端数据
├── Visual Framework     # 主题引擎 / Token 系统 / 战术 UI 组件库 / 动态转场
├── Blog System          # 作战档案（文章管理 / 关卡树 / 阅读奖励 / 成就）
├── Game System          # 作战模拟（塔防 / FPS / Air Guitar / Galgame）
├── Community System     # 基建中控（邮件 / 干员档案 / 寻访 / 宿舍 / 友情链接）
└── Shop System          # 物资采购（虚拟商品 / 实体兑换 / 订单系统）
```

全站基于 **Global Context Store + Event Bus** 架构：
```
Event → EventBus → StateStore → UI
```

---

## 技术栈

| 层 | 当前 | 远期 |
|---|---|---|
| 后端 | Django 6.0 + SQLite | Supabase / Appwrite |
| 前端 | 原生 HTML + CSS + JS | Vue/React + Zustand/Pinia |
| 剧本解析 | 自研三层流水线 Parser | 同，扩展可视化编辑器 |
| 游戏 | — | Three.js / MediaPipe / Web Audio API |
| 认证 | — | GitHub OAuth / Gitee OAuth |

---

## 开发阶段

### Phase 1 — 核心终端外观（进行中）

- [x] 明日方舟战术终端首页（CSS 战术背景 + SVG 晶格动画）
- [x] 视频背景视差系统（横竖屏自适应）
- [x] Matrix 雨 Canvas 加载动画
- [x] 动态主题 Token（CSS 变量体系）
- [ ] CRT 扫描线 UI 组件（TacticalButton / TerminalCard / DialogTerminal）
- [ ] 故障转场 / 页面滑切动画
- [ ] 3D 工业塔 + 沙尘粒子（Three.js）

### Phase 2 — 大厅与博客（进行中）

- [x] CharacterProfile 角色档案模型
- [x] UserCharacterProgress 进度追踪
- [x] ChatMessage OICQ 聊天消息模型
- [x] **StoryParser 剧本解析引擎**（normalize → tokenize → AST）
  - [x] 7 种指令语法（对话/延迟/分支/条件/else/成就/结局）
  - [x] 栈式 AST 构建器（花括号上下文栈）
  - [x] 沙盒条件求值（`eval()` + `__builtins__=None`）
  - [x] 语法文档在线路由 `/members/docs/syntax/`
  - [x] 前端 AST 数据规范 `frontend_ast_spec.md`
- [x] 更新日志系统（Matrix 雨 + Logo 遮罩 + 扫描线 + 淡入覆盖层）
- [ ] AST 播放引擎（消费 `compiled_json` 驱动聊天界面）
- [ ] OICQ 风格前端聊天 UI（气泡 + 分支按钮 + 送达延迟）
- [ ] 文章关卡树（SVG + Canvas 动态连线）
- [ ] 阅读奖励系统

### Phase 3 — 状态机与经济系统

- [ ] EventBus 事件总线
- [ ] 全局状态机（理智值 / 合成玉 / 成就 / 干员数据）
- [ ] 奖励服务（阅读事件 → 资源发放）
- [ ] 成就系统（AchievementUnlock 模型 + 通知弹窗）
- [ ] 用户注册/登录（GitHub OAuth）

### Phase 4 — 社区系统

- [ ] 系统邮件（奖励发放 / 活动通知）
- [ ] 干员寻访（抽卡，消耗合成玉）
- [ ] 宿舍编辑器（Grid Layout 家具摆放）
- [ ] 友情链接干员化

### Phase 5 — 小游戏矩阵

- [ ] 塔防核心（Arknights-Web-Core：地图 / 部署 / 路径 / 战斗 / 波次）
- [ ] FPS 实验场
- [ ] Air Guitar（手势识别 + Web Audio API）
- [ ] Galgame 引擎（对话树 + 分支剧情 + CG 解锁）

### Phase 6 — 商店与实体奖励

- [ ] 虚拟商品（主题 / 立绘 / 特殊剧情）
- [ ] 实体商品兑换（手工礼物 / 纪念品 / 八音盒）
- [ ] 订单系统 + 安全地址收集
- [ ] 云端数据迁移（Supabase）

---

## 项目结构

```
CasterBlog/
├── CasterBlog/          # Django 配置（settings, urls, wsgi）
├── core/                # 主站（首页 / 静态资源 / 视频背景）
│   └── static/
│       └── logs/        #   CHANGELOG.md（系统更新日志）
├── articles/            # 文章模块（Phase 2 作战档案）
├── members/             # 核心业务模块
│   ├── parser/          #   剧本解析引擎
│   │   ├── parser.py         # 内核（normalize / tokenize / build_ast）
│   │   ├── md_renderer.py    # Markdown → HTML 渲染器
│   │   └── SYNTAX.md         # 剧本语法规范文档
│   ├── services/        #   业务服务
│   │   └── script_service.py # 剧本编译服务
│   ├── models.py        #   数据模型
│   ├── views.py         #   视图（语法帮助 / 条件求值）
│   ├── signals.py       #   信号（剧本保存自动编译）
│   └── admin.py         #   管理后台
├── templates/           # 全局模板
├── media/               # 用户上传文件
└── manage.py
```

---

## 本地启动

```bash
git clone <repo-url>
cd CasterBlog
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install django
python manage.py migrate
python manage.py runserver
```

---

*Rhodes Island Terminal — 神经连接已建立。*
