# 🌱 Daily-Auto

> 把每天重复点击的工作交给 GitHub。  
> 将签到任务部署在 **GitHub Actions 云端 CI（持续集成）** 环境中，只需配置一次账号凭证与定时工作流，即可由 GitHub 自动启动任务，实现一个仓库、多平台、多账号的每日自动签到、奖励领取与积分记录。  
> 无需自建服务器、购买云主机，也无需保持电脑开机；在 GitHub Actions 免费额度内，即可实现 **零成本的云端自动签到**。

![Python](https://img.shields.io/badge/Python-3.11-blue) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF) ![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

| 功能 | 说明 |
| --- | --- |
| 🌐 多平台签到 | 一个 GitHub 仓库，统一管理多个平台的每日自动签到 |
| 👥 多账号管理 | 每个平台可独立配置多个已授权账号 |
| ⏰ 云端定时运行 | 通过 GitHub Actions 自动执行，无需保持电脑开机 |
| 🎁 奖励领取 | 自动领取平台支持的签到积分与活动奖励 |
| 🔄 凭证维护 | 按平台授权规则自动续期，失效时提示重新配置 |
| 📊 运行记录 | 记录签到状态、领取结果及失败原因 |

## 支持的应用

| 平台 | 状态 | 支持功能 | 免费额度与活动福利 |
| --- | :---: | --- | --- |
| [WorkBuddy](https://github.com/gdemoni/workbuddy-Auto/tree/clean-template) | ✅ 已支持 | 每日自动签到、成长中心任务自动完成（旅行、盲盒、任务领奖）、奖励领取、积分统计、多账号 | 体验版每月基础 **500 积分**，另有每日签到奖励及成长中心任务奖励；具体数额以客户端为准。[额度说明](https://www.workbuddy.cn/pricing/) |
| [Qoder CN](https://github.com/gdemoni/workbuddy-Auto/tree/qoder-cn-auto) | ✅ 已支持 | 每日自动签到领取 **100 Credits**、多账号、凭证续期 | 每日 **100 通用积分（Credits）**，北京时间 10:00 刷新，奖励有效期 30 天。2026 年 11 月 19 日起免费体验版不再参与，符合资格的试用、付费或会员卡用户可领取。[活动规则](https://docs.qoder.cn/zh/events/100credits)<br>🎁 额外活动福利：**10 元超市卡、18 元外卖免费券**，按活动要求完成累计 3 天与 Qoder 对话、创建自动化任务等即可参与领取（需手动完成，暂未纳入自动化；以活动页面为准）。 |
| [TRAE CN](https://github.com/gdemoni/workbuddy-Auto/tree/trae-cn-auto) | ✅ 已支持 | 每日自动签到、多账号、凭证续期 | 据官方社区支持说明，免费用户每日 **100 积分**，付费用户 200 积分，有效期 31 个自然日；以客户端为准。[规则说明](https://forum.trae.cn/t/topic/610867) |
| [华为云码道](https://github.com/gdemoni/workbuddy-Auto/tree/codearts-auto) | ✅ 已支持 | 每日自动签到领取积分、多账号、长期 AK/SK 鉴权 | 体验/轻享版每日 **50 积分**，畅享/优享版 100 积分，尊享版 150 积分；当日有效，当前活动至 2026 年 12 月 31 日。[活动规则](https://support.huaweicloud.com/offers-codeartsagent/codeartsagent_offers_0004.html) |
|  |  |  |  |

> 规则更新于 2026-12-11，奖励与参与资格以对应平台最新活动为准。点击应用名称查看独立分支及配置教程。

## 💡 欢迎推荐更多应用

如果你希望 Daily-Auto 支持其他平台的每日签到、积分领取或奖励活动，欢迎提交 [功能需求 Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose)，提供平台名称、官方链接、签到入口及活动规则。也欢迎通过 Pull Request 贡献新的平台适配，一起丰富 Daily-Auto 的应用生态。

## 快速部署

1. 选择上表所需平台的独立分支，按照该分支 README 创建自己的 **私有** 运行仓库。
2. 按平台官方授权流程获取本人账号凭证。
3. 进入 Settings → Secrets and variables → Actions，配置该平台所需 Secret。
4. 在 Actions 中首次手动运行核验签到结果；定时触发以对应分支工作流配置为准。

## 配置教程

<details>
<summary>🌱 WorkBuddy（点击展开）</summary>

- Secret：`WORKBUDDY_REFRESH_TOKEN`
- [完整部署与多账号教程](https://github.com/gdemoni/workbuddy-Auto/tree/clean-template)

</details>

<details>
<summary>🟠 Qoder CN（点击展开）</summary>

- Secret：`QODER_REFRESH_TOKEN`
- [完整部署与多账号教程](https://github.com/gdemoni/workbuddy-Auto/tree/qoder-cn-auto)

</details>

<details>
<summary>🔵 TRAE CN（点击展开）</summary>

- Secret：`TRAE_ACCOUNTS`
- [完整部署与多账号教程](https://github.com/gdemoni/workbuddy-Auto/tree/trae-cn-auto)

</details>

<details>
<summary>☁️ 华为云码道（点击展开）</summary>

- Secret：`CODEARTS_ACCOUNTS`
- [完整部署与多账号教程](https://github.com/gdemoni/workbuddy-Auto/tree/codearts-auto)

</details>

## 运行计划

以下为建议的北京时间运行计划，实际触发以各平台工作流配置为准。

| 平台 | 建议运行时间 |
| --- | --- |
| WorkBuddy | 07:00、12:00、18:00、23:30 |
| Qoder CN | 08:05、20:05 |
| TRAE CN | 08:10、20:10 |
| 华为云码道 | 08:15、20:15 |

## 执行原理

<details>
<summary>⚙️ 云端签到流程（点击展开）</summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取对应平台的授权配置]
    B --> C{凭证有效?}
    C -->|是| D[查询当天签到状态]
    C -->|需要续期| E[按平台授权规则续期]
    E --> D
    D --> F{已签到?}
    F -->|是| H[输出结果]
    F -->|否| G[请求签到并确认结果]
    G --> H
```

WorkBuddy、Qoder CN、TRAE CN 按各自授权规则维护凭证；码道使用正式签发的长期 AK/SK。所有平台独立运行。

</details>

## 项目结构

平台目录按以下约定组织：

```text
Daily-Auto/
├── .github/workflows/
├── platforms/
│   ├── workbuddy/
│   ├── qoder-cn/
│   ├── trae-cn/
│   └── codearts/
├── README.md
└── LICENSE
```

## 常见问题

<details>
<summary>是否需要同时配置四个平台？</summary>

不需要。请根据实际需求选择平台，未来整合版将让未配置的平台安全跳过。

</details>

<details>
<summary>是否需要一直开机？</summary>

不需要。配置好 GitHub Actions 后，由云端定时执行。凭证失效或平台接口更新时可能需要重新配置。

</details>

## 欢迎贡献

欢迎通过 [Issue](https://github.com/gdemoni/workbuddy-Auto/issues/new/choose) 和 [Pull Request](https://github.com/gdemoni/workbuddy-Auto/compare) 参与维护。

- 单个平台的改动尽量集中在对应目录及工作流。
- 提交 PR 时说明问题、改动、验证结果，并关联对应 Issue。
- 不提交真实账号凭证、Token、AK/SK 或私有账号状态。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://star-history.com/#gdemoni/workbuddy-Auto&Date)

## License

[MIT License](LICENSE)
