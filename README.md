# 🌱 CodeArts Auto

> 把每天重复点击的工作交给 GitHub。
> 配置一次，云端自动执行华为云码道每日签到，无需自建服务器，也不用一直开着电脑。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

| 功能 | 默认模式的行为 |
| --- | --- |
| 🌞 每日签到 | 查询每日活动，只在允许领取时发起请求，完成后再次确认状态 |
| 🔐 长期密钥 | 使用正式签发的 IAM AK/SK，无需 AT/RT 或自动续期 |
| 👥 多账号 | 一个 Secret 中配置多个账号，逐一运行并隔离签到异常 |
| ☁️ 云端执行 | GitHub Actions 定时运行，无需客户端持续在线 |
| 📊 结果报告 | 日志和 Actions Summary 按账号显示状态，不输出密钥 |
| 🔎 仅查询 | 手动运行时可选择仅查询状态，不产生领取操作 |

GitHub Actions 默认在北京时间每天 **07:00、12:00 和 23:30** 触发。只处理每日签到，不执行其他活动。

> ⚠️ 当前为待实测模板：已完成离线逻辑验证，但尚未用真实 IAM 账号确认领取到账。活动是否可用、账号权限及最终结果以码道服务端为准。

## ⚙️ 执行原理

<details>
<summary><strong>⚙️ 云端执行与签到原理（点击展开）</strong></summary>

```mermaid
flowchart TD
    A[GitHub Actions 定时运行] --> B[读取 Secret 中的账号]
    B --> C[AK/SK 请求签名]
    C --> D[查询每日活动]
    D --> E{领取状态}
    E -->|已确认| F[跳过]
    E -->|可领取| G[申请领取]
    E -->|已领取待确认| H[确认领取]
    G --> H
    H --> I[重新查询状态]
    I --> J[输出报告]
    F --> J
```

每轮按服务端返回的每日活动动态识别活动 ID，不写死积分数或活动编号。若鉴权被拒、状态无法识别或活动变更，则停止对应账号的请求，不绕过限制。请求签名使用华为云 SDK-HMAC-SHA256。

</details>

## 🚀 五分钟部署

<details>
<summary><strong>📖 配置教程（点击展开）</strong></summary>

### 1. 创建自己的私有仓库

点击 Use this template → Create a new repository，勾选 Include all branches，选择 Private。将新仓库的默认分支设为 codearts-auto（GitHub 定时工作流仅从默认分支运行）。

### 2. 获取长期 AK / SK

<details>
<summary><strong>🔑 华为云访问密钥获取（首次配置）</strong></summary>

Windows 与 macOS 均使用同一官方网页流程，无需下载客户端或运行提取脚本。

1. 打开 [华为云管理控制台](https://console.huaweicloud.com/)。
2. 点击右上角账号 → 我的凭证 → 访问密钥。
3. 点击新增访问密钥，完成身份验证。
4. 下载 credentials.csv，找到 Access Key ID（AK）与 Secret Access Key（SK）。

优先使用具有最小必要权限的 IAM 用户，而非主账号密钥。该 IAM 身份是否能领取个人码道福利需要首次运行验证。密钥只下载一次，切勿上传 CSV 或截图。

[官方获取 AK/SK 指引](https://support.huaweicloud.com/intl/zh-cn/devg-apisign/api-sign-provide-aksk.html)

</details>

### 3. 配置仓库 Secret

进入私有仓库：Settings → Secrets and variables → Actions → New repository secret。

| Name | Secret |
| --- | --- |
| `CODEARTS_ACCOUNTS` | 下方 JSON 数组（将占位符替换为自己的长期密钥） |

```json
[
  {"ak": "账号1的AK", "sk": "账号1的SK"},
  {"ak": "账号2的AK", "sk": "账号2的SK"}
]
```

只有一个账号时保留一个对象即可。只把完整 JSON 填入 Secret，不创建含真实密钥的仓库文件。JSON 内不需要手机号、Device ID、RT 或过期时间。

### 4. 手动运行验证

打开 Actions → CodeArts Daily → Run workflow，选择 codearts-auto。首次勾选 status_only，仅查询活动和验证授权；确认正常后取消勾选手动运行一次，检查官网积分和签到状态。之后由 CI 自动运行。

</details>

## 🔄 AK / SK 为什么不用天天换

<details>
<summary><strong>🔄 长期凭证与多账号维护（点击展开）</strong></summary>

| 凭证 | 有效期 |
| --- | --- |
| IAM 长期 AK/SK | 无固定到期时间，被删除或禁用后失效 |
| STS 临时 AK/SK | 通常约 2 小时，本项目不使用 |
| OAuth RT | 本项目不使用 |

后期新增账号或轮换密钥，只需替换 CODEARTS_ACCOUNTS Secret 中对应的 JSON 对象。长期密钥无需刷新，CI 不需要仓库写权限，也不会回写密钥。权限发生变化仍可能让请求失败。

</details>

## 📁 仓库里有什么

| 文件 | 用途 |
| --- | --- |
| `.github/workflows/daily.yml` | GitHub Actions 定时工作流 |
| `daily.py` | 多账号读取、签名、签到与结果报告 |
| `LICENSE` | 开源许可证 |

Python 3.11 标准库即可运行，无额外安装依赖。继承的 WorkBuddy 文件不参与本分支工作流。

## 🤝 欢迎贡献

欢迎通过 Issue 和 Pull Request 参与维护与改进。

- [问题反馈（Question）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=question.yml)
- [新功能建议（New Feature）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=new_feature.yml)
- [Pull Request 模板](.github/pull_request_template.md)

提交前请移除任何凭证及未脱敏日志，说明改动和验证结果。

## 🔐 请认真看这几条

- 运行仓库必须为 Private，公开模板不会执行签到任务。
- **AK/SK 只能放在 GitHub Secrets，不得提交到任何 Git 文件、README、日志或 Issue（包括私有仓库）。**
- 定期轮换密钥，并使用最小权限。若密钥泄露立即禁用或删除。
- 仅管理本人有权使用的账号，遵守服务条款；遇到拒绝认证或活动限制时停止并核对权限。
- GitHub Actions 仅授予 contents: read 权限，不需要写权限。

## ❓ 常见问题

<details>
<summary><strong>AK/SK 需要续期吗？</strong></summary>

如果是正式签发的 IAM 长期密钥，则没有固定过期时间，不需要 RT 续期；但仍应定期轮换。

</details>

<details>
<summary><strong>为什么签到未领取积分？</strong></summary>

请确认账号已开通符合条件的码道服务，IAM 权限及当日活动资格有效，并检查 Actions Summary。项目尚未完成真实账号云端验证。

</details>

<details>
<summary><strong>为什么每日积分数不是固定值？</strong></summary>

活动规则、套餐额度及活动期限可能变化，以 [华为云官方活动说明](https://support.huaweicloud.com/offers-codeartsagent/codeartsagent_offers_0004.html) 为准。

</details>

## ⭐ Star 历史趋势

[![Star History Chart](https://api.star-history.com/svg?repos=gdemoni/workbuddy-Auto&type=Date)](https://www.star-history.com/#gdemoni/workbuddy-Auto&Date)

## 📄 许可证

本项目采用 [MIT License](LICENSE)。

如果这个项目帮你省下了一点时间，欢迎点个 ⭐。
