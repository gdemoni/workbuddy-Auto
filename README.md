# 🌱 Trae CN Auto

> 把每日签到交给 GitHub Actions。首次配置后，云端按计划读取账号、检查 Token 有效期并尝试领取每日积分，无需常开电脑或购买服务器。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

| 功能 | 说明 |
| --- | --- |
| 🌞 每日签到 | 先查状态，再尝试签到；以服务端确认的结果为准 |
| 🔄 Token 续期 | AT 临近过期时用 RT 换取新 AT，若 RT 轮换则同步保存 |
| 👥 多账号 | 每个账号独立配置 UID、AT、RT、真实设备号、客户端类型 |
| ☁️ 云端执行 | GitHub Actions 定时运行，不需要电脑持续在线 |
| 📊 运行报告 | Actions 日志和 Summary 按账号展示结果，不输出 Token |

每天北京时间 07:00、12:00、23:30 触发。仅针对 Trae CN 的每日签到，不包含其他任务或 Trae 国际版。

> 当前为待实测模板：协议来自社区开源实现，尚未在本模板内完成真实账号云端验证。RT 有效期、设备校验及云端是否被接受均由 Trae 服务端决定。

## ⚙️ 执行原理

<details>
<summary><strong>⚙️ 云端执行与签到原理（点击展开）</strong></summary>

```mermaid
flowchart TD
    A[首次本机合法授权] --> B[GitHub Secret]
    B --> C[首次生成私有 JSON]
    C --> D[CI 读取账号]
    D --> E{AT 即将过期?}
    E -- 是 --> F[RT 换取新 AT]
    F --> G[立即保存新 AT 与 RT]
    G --> H[查询签到状态]
    E -- 否 --> H
    H --> I{今日已签到?}
    I -- 是 --> J[输出结果]
    I -- 否 --> K[请求每日签到]
    K --> L[复查结果]
    L --> J
```

AT 负责请求接口，RT 用于续期。Trae 可能同时下发新 RT，因此每次续期都要保存服务端最新凭证。续期被拒绝需要重新授权。若服务端要求设备验证或拒绝访问，脚本停止本轮，不伪造设备标识。

</details>

## 🚀 五分钟部署

<details>
<summary><strong>📖 配置教程（点击展开）</strong></summary>

### 1. 创建私有仓库

使用本仓库模板，务必勾选 Include all branches，并设置新仓库为 Private。创建后将 trae-cn-auto 设置为新仓库默认分支，因为 GitHub 的 schedule 只运行默认分支的工作流。不要在公开模板保存任何真实凭证。

### 2. 准备本机凭证

需要自己的中国区账号，使用合法授权获取 AT、RT、UID，以及客户端已注册的真实 Aha Device ID。普通 TRAE CN 对应 req_source=1，SOLO CN 对应 req_source=2。

本模板不直接从系统密钥库提取桌面客户端登录凭证：社区实现发现共享 RT 会在续期后导致桌面端登录失效。推荐在本机通过独立的 OAuth 授权会话获取凭证，可参考 [Trae-Checkin](https://github.com/zsq2018/Trae-Checkin) 中的设备号与独立授权部分；请先审查第三方脚本再运行。

<details>
<summary><strong>🍎 macOS 配置命令（首次配置）</strong></summary>

在已经下载本分支的目录中运行：

```bash
python3 daily.py --configure
```

按提示输入自己的 AT、RT 和真实设备号。UID 会尝试从 AT 的 JWT 内容解析，无法读取时手动输入。支持逐个添加账号，最后输出 JSON。

</details>

<details>
<summary><strong>🪟 Windows 配置命令（首次配置）</strong></summary>

在 PowerShell 中进入本分支目录：

```powershell
py -3 daily.py --configure
```

其余操作与 macOS 相同。如未安装 Python，请先安装 Python 3.11 或以上版本。

</details>

### 3. 配置 GitHub Secret

进入自己的私有运行仓库：

Settings → Secrets and variables → Actions → New repository secret

| Name | Secret |
| --- | --- |
| `TRAE_ACCOUNTS` | 上一步生成的完整 JSON 数组 |

示例（占位值，不可直接运行）：

```json
[
  {
    "uid": "账号UID",
    "accessToken": "自己的AT",
    "refreshToken": "自己的RT",
    "deviceId": "实际的Aha设备号",
    "req_source": 1
  }
]
```

### 4. 启用并手动验证

Settings → Actions → General，确认工作流具备 Read and write permissions。
进入 Actions → Trae CN Daily → Run workflow，选择 trae-cn-auto。

首次运行生成 `trae_refresh_tokens.json`，后续 CI 优先读取该文件。确认状态显示签到成功或今日已签到后，再依赖定时执行。

</details>

## 🔄 Token 续期与后续维护

<details>
<summary><strong>🔄 自动续期与多账号 JSON（点击展开）</strong></summary>

- 第一次运行从 Secret 初始化账号 JSON。
- 后续从私有仓库的 trae_refresh_tokens.json 读取账号。
- 新 AT 或新 RT 由服务端下发，成功续期时立即提交更新。
- 新增账号或重新授权时暂停工作流，直接编辑私有仓库的 JSON，或重复本机配置命令生成新内容；不要用旧 Secret 覆盖轮换后的 RT。
- 不同账号与客户端类型必须匹配真实授权。禁止共用同一设备号，不自动创建或伪造设备号。
- RT 到期或撤销时，需要重新完成合法授权。不能保证 60 天免登录。

</details>

## 📁 仓库文件

| 文件 | 用途 |
| --- | --- |
| `daily.py` | Trae CN 账号配置、续期及签到 |
| `.github/workflows/daily.yml` | 专属云端工作流 |
| `trae_refresh_tokens.json` | 首次运行生成的私有账号状态 |
| `LICENSE` | 开源许可证 |

继承的 WorkBuddy 文件不参与本分支工作流。

## 🔐 安全注意

- **运行仓库必须保持 Private。** 本工作流在公开仓库直接跳过。
- 私有 JSON 方案会在 Git 历史保留凭证；不要邀请不可信协作者、公开仓库、分享日志或分发仓库历史。更安全的生产环境应使用专门密钥存储。
- 不要把 Token 放进公开 Issue、README 或聊天截图。
- 若服务端拒绝认证或设备，停止请求并检查授权，不绕过访问限制。
- 请遵循 Trae 的使用条款，仅用于有权管理的账号。

## 🤝 欢迎贡献

欢迎通过 Issue 和 Pull Request 提交问题及改进，请先删除账号信息和凭证。

## ❓ 常见问题

<details>
<summary><strong>为什么不是只填 AT 和 RT？</strong></summary>

Trae 签到接口还需要真实设备身份及相匹配的客户端类型。

</details>

<details>
<summary><strong>可以保证一直在云端签到吗？</strong></summary>

不能。GitHub Actions 的网络环境、设备验证及 RT 期限需要真实账号测试。如果服务端不允许云端请求，则本项目无法保证成功。

</details>

## 📄 许可证

本项目采用 [MIT License](LICENSE)。
