# NiaOS - Nia Operating System

个人 AI 驱动的操作系统，包含投资、内容、产品等多个子系统。

## 项目结构

```
NiaOS/
├── os/
│   ├── invest/           # 投资操作系统
│   │   ├── engines/      # 5大对账分析引擎
│   │   ├── data/         # 数据存储
│   │   └── *.md          # 文档和报告
│   ├── content/          # 内容策略、Skills 与制作工作流
│   └── product/          # 产品与副业监控工作流
└── README.md
```

## Content OS · AI 账号的小红书渠道

[nia-xhs-topic-gate](os/content/skills/xiaohongshu/nia-xhs-topic-gate/README.md)
以 **Nia | AI Product Builder** 定位校正选题、标题、封面、正文、口播和 HTML。
包含六层 Gate、100 分评分、真实 Build / Eval / Case 证据规则，以及每周最多 1 篇、每月 1 个主 Case 的产能约束。

触发语：`用 NIA 选题 Gate 判断这个题`、`按 NIA Content OS 判断/生成`、
`按我的账号定位做 HTML`。完整模板见 [SKILL.md](os/content/skills/xiaohongshu/nia-xhs-topic-gate/SKILL.md)，
与 `nia-xhs-interactive-html`（原称 `nia-xhs-html`）的协同见
[接入工作流](os/content/workflows/nia-xhs-content-gate.md)。

当前三栏目能力归属于 [AI 小红书账号 → 小红书渠道](os/content/accounts/nia-ai/channels/xiaohongshu/README.md)。最新 HTML 为简洁结构验版，用户已指出内容逻辑浅，深度未通过；工程范围与待补内容见 [NIA Content OS 实现说明](os/content/README.md)。

## Product OS - 产品与副业监控

[NEXIS 统一进度监控](os/product/README.md)将周月目标、任务证据、周会、权益结算和失败恢复放在同一个入口，保留六个既有触发时间。源码、配置示例和22项本地测试位于 [nexis-ops](os/product/skills/nexis-ops/SKILL.md)。

本仓库保存可复用公开版本；实际飞书标识、成员信息、授权政策、运行回执与凭证保留在本地。上传代码不自动启动调度或执行结算。

## Invest OS - 投资对账系统

AI 驱动的投资研究"对账"系统，帮助投资者对抗确认偏误，提高决策质量。

### 核心功能

1. **管理层承诺追踪** - 追踪管理层承诺，检测"承诺漂移"
2. **财报异常定位** - AI 粗筛财报变化点，评估收入质量
3. **反向验证引擎** - 主动寻找反面证据，对抗确认偏误
4. **同行交叉验证** - 对比同行表述，识别异常值
5. **企业文化分析** - 分析长期行为模式，评估管理层信用

### 技术栈

- **Python 3.12+**
- **数据库**: SQLite
- **数据源**: AKShare, Mootdx, a-stock-data (54端点/19数据源)
- **量化**: Backtrader, Vectorbt
- **知识库**: Obsidian (Markdown)

### 快速开始

```bash
# 1. 安装依赖
pip install akshare backtrader vectorbt mootdx baostock stockstats

# 2. 运行完整对账分析
python3 ~/.agents/skills/investment-workflow/runner.py full \
  --symbol 600519 \
  --name 贵州茅台 \
  --quarter 2024Q3 \
  --data financial_data.json

# 3. 查看报告
# Obsidian: ~/Library/Mobile Documents/.../Invest OS/reconciliation/
```

### 使用文档

- [架构设计](os/invest/RECONCILIATION_ARCHITECTURE.md)
- [系统集成报告](os/invest/SYSTEM_INTEGRATION_REPORT.md)
- [测试报告](os/invest/RECONCILIATION_TEST_REPORT.md)
- [数据源测试](os/invest/DATA_SOURCE_TEST_REPORT.md)

### 实盘案例

- [永鼎股份深度对账](os/invest/永鼎股份_深度对账报告_20260820.md)

## 系统完成度

- **Invest OS**: 95% ✅
  - 对账分析层: 100%
  - 数据获取层: 100%
  - 量化回测层: 100%
  - 自动化层: 待完善（Rockflow MCP、Telegram Bot）

- **Content OS**: 可运行迁移版；正式稳定版、三栏完整真人视频和发布效果仍待验收。
- **Product OS**: 已接入 NEXIS 统一进度监控；真实调度与经营效果继续验收

## 开发理念

> **AI 负责整理和查找，人负责最后的判断。**

所有 AI 生成的结论都需要人工确认，重大决策必须人工批准。

## License

MIT License

## 作者

Nia OS Team

---

**版本**: 1.1.0  
**更新**: 2026-08-23

## Wealth OS — 每日投资与财富目标

统一入口 [invest-os](os/invest/skills/invest-os/SKILL.md) 将既有量化闭环、五类对账、中金财富六个取数 Skills 与七个 Wealth 模块接成可核验的 Agent 工作流。v1.8 新增机会发现、个人纪律、AI/成交双日志、策略评测和同花顺交接，扩展为 14 阶段。八项需求通过三个升级模块和五个新模块实现，见 [路径与状态](os/invest/skills/invest-os/references/v1.8-integration.md)。仓库入口为 `os/invest/runners/invest_os.py`；[跨环境说明](os/invest/skills/invest-os/references/invocation.md) 区分本地安装、云端实际加载和同花顺人工交接，不新增任何调度或交易连接。

复用已存在的每日任务；真实持仓与个人目标金额留在私有数据根。Skills 安装不代表行情、账户或云端调度已接通；实际交易由人执行。

