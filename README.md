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

### 2. 本机获取 AT / RT

先在自己的 TRAE CN 或 SOLO CN 客户端正常登录一次，使设备完成官方注册。本机工具 `local_auth.py` 自动查找真实 Aha 设备号，再打开 Trae 官网，完成独立的浏览器 OAuth 授权，获取 AT、RT 和 UID。无需手工复制两个 Token，也不会读取或解密系统密钥库中的桌面客户端凭证。

> Trae 的 RT 可能轮换。直接复制桌面端 RT 给 CI，可能导致本机登录被踢出，因此这里使用独立授权会话。设备号必须是真实注册的；不同账号需要各自符合平台要求的设备。授权流程参考 [Trae-Checkin](https://github.com/zsq2018/Trae-Checkin)，本模板仍需实测。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置）</strong></summary>

安装 Git 与 Python 3.11+，打开终端，复制以下命令：

```bash
git clone --branch trae-cn-auto --single-branch https://github.com/gdemoni/workbuddy-Auto.git trae-cn-auto
cd trae-cn-auto
python3 local_auth.py
```

已下载分支的用户，仅需运行最后一行。

1. 选择客户端类型（1=TRAE CN，2=SOLO CN）。
2. 从脚本列出的本机真实设备中选择对应设备。
3. 浏览器打开 Trae 官网后，登录自己的账号并确认授权。终端本地接收回调。
4. 核对账号 UID 尾号后确认；可以继续添加其他账号。
5. 复制终端最终输出的完整 JSON 到私有仓库的 `TRAE_ACCOUNTS` Secret。

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置）</strong></summary>

安装 Git 与 Python 3.11+，打开 PowerShell：

```powershell
git clone --branch trae-cn-auto --single-branch https://github.com/gdemoni/workbuddy-Auto.git trae-cn-auto
Set-Location trae-cn-auto
py -3 local_auth.py
```

已下载分支的用户，在分支目录中直接执行最后一行。授权步骤与 macOS 一致。

</details>

<details>
<summary><strong>🔄 后续维护：生成 JSON 文件内容</strong></summary>

再次运行上述本机命令，完成新账号授权后复制输出的 JSON。已有账号续期状态存放在私有仓库的 `trae_refresh_tokens.json`，不要用初始 Secret 覆盖最新 RT。暂停 CI 后，把新增或重新授权的记录按 UID 合并到私有状态文件，再恢复运行。

如果已经通过合法方式取得 AT、RT、真实设备号，也可以使用原来的手工模式：

- macOS：`python3 daily.py --configure`
- Windows：`py -3 daily.py --configure`

</details>

<details>
<summary><strong>🛠 常见授权问题</strong></summary>

- 找不到设备号：先正常打开并登录 Trae 客户端，确认已完成设备注册；若自动检测不到，可以手动填写自己真实注册的 Aha 号。
- 本机回调端口 18080 被占用：确认是否正在进行其他 Trae 授权，结束该授权后重试。
- 浏览器授权超时：重新执行命令，五分钟内完成授权；不要将含有 Token 的回调链接或终端输出分享给他人。
- 本机配置成功不代表云端一定能够签到，首次请手动运行 Actions 验证。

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
| `local_auth.py` | macOS / Windows 本机独立 OAuth 授权获取 AT、RT 与账号配置 |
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
