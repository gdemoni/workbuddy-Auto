<div align="center">

# 🌐 Daily-Auto

**多平台云端自动签到与奖励领取工具**

配置一次，云端运行。无需自建服务器，无需保持电脑开机。

![Python](https://img.shields.io/badge/Python-3.11-blue) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF) ![License](https://img.shields.io/badge/License-MIT-green) ![Platforms](https://img.shields.io/badge/Platforms-4-brightgreen)

[支持平台](#支持平台) · [快速部署](#快速部署) · [配置教程](#配置教程) · [执行原理](#执行原理) · [欢迎贡献](#欢迎贡献)

</div>

> [!NOTE]
> 本分支为 Daily-Auto 多平台整合模板，当前已创建统一导航首页；其他平台代码尚待通过 PR 合并。现阶段请按独立分支教程部署对应平台，不要将真实凭证提交到公开仓库。

## 支持平台

| 平台 | 支持功能 | 鉴权方式 | 独立部署 |
| --- | --- | --- | --- |
| 🌱 WorkBuddy | 每日签到、成长任务、奖励领取 | AT / RT | [配置教程](https://github.com/gdemoni/workbuddy-Auto/tree/clean-template) |
| 🟠 Qoder CN | 每日领取 100 Credits | AT / RT | [配置教程](https://github.com/gdemoni/workbuddy-Auto/tree/qoder-cn-auto) |
| 🔵 TRAE CN | 每日签到、Token 续期 | AT / RT / Device ID | [配置教程](https://github.com/gdemoni/workbuddy-Auto/tree/trae-cn-auto) |
| ☁️ 华为云码道 | 每日积分签到 | 长期 AK / SK | [配置教程](https://github.com/gdemoni/workbuddy-Auto/tree/codearts-auto) |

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

建议整合版采用以下北京时间计划；当前 main 尚未合并其他平台的工作流，实际运行以独立分支 YAML 为准。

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

下面是拟合并的目标结构，待后续 PR 实现：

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
