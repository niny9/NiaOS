# Content OS 生产路线

`skills/content-os/SKILL.md` 为跨渠道入口。`skill-registry.json` 登记入库源码、历史别名和外部依赖。按账号、渠道与已有产物找对应阶段。

```sh
python3 os/content/scripts/skill_registry.py --check
python3 os/content/scripts/skill_registry.py --workflow video
python3 os/content/scripts/skill_registry.py --resolve nia-xhs-html
python3 os/content/scripts/run_fable.py --input task.md --output draft.md --receipt fable.json
```

生产任务调用 Fable 5.2，运行时核对服务返回的型号。素材工具可以使用各自的渲染、转写或音视频引擎。GitHub 入库存放通用源码与规范。外部插件、剪映核心、微信账号、真实媒体、私有音色与运行凭证由使用环境提供。视频素材库入库版初始为空，使用 `--catalog` 指向实例目录。

### 1. AI 小红书栏目（Nia | AI Product Builder 账号）

**主入口**：`nia-content-production`  
**适用场景**：Nia 的三个栏目（AI 冲浪速报、文科生拆 AI、Build in Public）的选题、研究、脚本、HTML、封面、视频制作

**调用时机**：
- 用户提供新选题、已有研究材料或历史 HTML/视频时
- 按栏目归属自动路由到相应配置（见 `series-profiles.json`）
- 承接 `nia-xhs-topic-gate` 完成的六层 Gate 和 100 分评分
- 统一调用 `nia-xhs-interactive-html`（或历史入口 `nia-xhs-html`）制作 HTML 画面
- 调用 `nia-xhs-cover` 生成封面
- 调用 `content-os-video-edit` 或 `nia-video-editing-os` 进入视频阶段

**特别说明**：
- **Editorial depth 由 Fable5.2 执行**：研究必须满足证据矩阵、反证搜索、机制分析、成立条件和可追溯映射的完整要求（见[研究与解释深度](../skills/xiaohongshu/nia-content-production/references/editorial-depth-standard.md)）
- 技术验收通过（36 项回归、八档宽度）**不等于**内容深度通过
- 未执行的访问、实测、采访标记 `status: "planned"`，不编造场景或引语
- Build in Public 主要证据是本人判断、操作、产物与反馈，无原始记录不写成完成

**品牌商单专用**：`nia-xhs-brand-collab`  
覆盖 Brief 核对、商业选题、脚本、口播、实测、品牌审核交接、成片质检和发布复盘。

---

### 2. 视频制作

**主入口**：
- `content-os-video-edit`：Content OS 视频阶段统一入口，支持口播、AI 教学、生活 Vlog
- `nia-video-editing-os`：Nia 视频素材收件箱、逐段混剪、三方案对比、本人偏好评分

**辅助能力**：
- `spiral-text-intro`：个性文字旋转开场

**Provider（需运行时安装）**：
- `video-use`：通过对话编辑任何视频（转写、剪切、调色、字幕）
- `yichen-jianying-edit`：Apple Silicon Mac 上的剪映无界面可编辑草稿生成
- `manim-video`：Manim 数学和技术动画
- `remotion-best-practices`：Remotion React 视频创建

**ChatCut 系列**（18 个 provider skills）：
- `chatcut:chatcut-plugin-basics`：安装和托管 ChatCut 编辑
- `chatcut:talking-head-guide`：口播、访谈、播客编辑指南
- `chatcut:transcription`：转写、字幕、去口癖
- `chatcut:multicam-sync`：多机位同步和跟随发言人剪辑
- `chatcut:digital-human`：数字人/角色口播/照片开口说话
- `chatcut:video-translation`：视频译制、多语言配音、口型同步
- `chatcut:video-gen`：AI 视频生成（Seedance、Kling、Gemini Omni、MiniMax H3）
- `chatcut:music`、`chatcut:voice`：音乐和 TTS/声音克隆
- `chatcut:shader-gen`：WebGL 视频效果、转场、蒙版、调色
- `chatcut:export`、`chatcut:asset-import`：导出和资产导入
- `chatcut:product-help`、`chatcut:known-errors`：产品帮助和故障排除

---

### 3. 播客（与 AI 小红书栏目分离）

**主入口**：
- `research-podcast-tts`：深度研究转为自然中文单人口播播客和 TTS 配音稿
- `the-z-prompt-solo-workflow`：The Z Prompt 单人和双人播客端到端制作

**适用场景**：播客是独立音频媒介，不属于小红书图文/视频栏目。

---

### 4. 微信公众号（与 AI 小红书栏目分离）

**主入口**：`wechat-publisher`  
**适用场景**：使用 jiji262/wechat-publisher 撰写、排版公众号文章，用户明确要求时保存到微信公众号草稿箱

**重要说明**：
- 不用于小红书栏目的自动发布
- 避免添加自动外部发布功能，需用户明确授权

---

### 5. 研究与证据

**第一方研究能力（bundled）**：
- `nia-xhs-topic-gate`：选题 Gate、评分、用户题改写和证据审查

**Provider 研究工具**：
- `market-os-decision-research`：可审计 AI 市场调研，建立需求、供给、约束量化矩阵，核验口径与反证
  - **调用前必读**：SKILL.md 和 `market-research-handoff.md` 规范
  - 输出 `research-bundle.json` 包含来源、论点、证据边界、反证与关系
  - 单条内容不机械扩展为全球市场研究
- `agent-reach`：17 平台联网搜索（小红书/抖音/微博/推特/B 站/V2EX/Reddit/LinkedIn/GitHub/YouTube/RSS 等）
- `playwright`、`browser-use`：浏览器自动化和真实网页交互

**研究交接规范**：
- 每个 source 记录 URL、发布日期、版本号、origin_group（原始数据出处），转载不计为独立来源
- 每条 claim 分类为事实陈述、推断、观点或计划，逐条关联 sourceID
- 数值包含 period、unit、definition、denominator、sample_scope
- 对核心论点独立搜索反证，counter_search 须区分 "not_searched" / "searched_none_found" / "found_conflicts"
- 分析需提出作用机制、互斥解释对比、成立条件、对读者决策的具体改变

---

### 6. 视觉设计与 HTML

**第一方 HTML 能力（bundled）**：
- `nia-xhs-interactive-html`：**规范 HTML 制作入口**，Content OS HTML 内容制作
- `nia-xhs-html`：**历史 alias**，自动转入 `nia-xhs-interactive-html`
- `nia-xhs-cover`：按栏目制作或修改封面

**Provider 视觉工具**：
- `imagegen`：AI 生成或编辑位图图像
- `frontend-design`、`hallmark`、`taste-skill`：反 AI 堆砌设计指南
- `huashu-design`：花叔 Design，用 HTML 做高保真原型、幻灯片、动画，新设计 100% 先出三个方向初稿
- `frontend-slides`、`guizang-ppt-skill`、`presentations`：PPT 和幻灯片制作
- `answer-me-with-html`：将回答转为单页可视化 HTML 解释器，主动用于流程、架构、对比、权衡
- `visualize`：直接在对话中创建可视化和交互工具
- `sites`、`sites-remix`：构建网站及托管管理
- `figma`：从 Figma 获取设计上下文和转为生产代码
- `lark-whiteboard`：飞书画板查询和编辑

---

### 7. 文字编辑与去 AI 味

**Provider 写作工具**：
- `humanizer-zh`：编辑中文文章空话、重复及模板化表达
- `humanizer`：改写 AI 语气的英文文本
- `shuorenhua`：按用户要求审稿或去 AI 味，支持中英文
- `stop-slop`：去除英文散文中的 AI 写作模式
- `lark-doc`：飞书云文档读取和编辑
- `documents`、`pdf`：Word 和 PDF 文档操作
- `template-creator`：创建可复用 artifact-template skill

---

### 8. 质量保证与验收

**Provider QA 工具**：
- `qa`：通用质量保证与验收工具
- `shuorenhua`：审稿并标注问题
- `chatcut:known-errors`、`chatcut:product-help`：ChatCut 故障排除和产品帮助
- `chatcut:visual-analysis`：验证组合编辑、比较源帧、定位视觉变化

---
