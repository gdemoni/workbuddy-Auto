# 🌱 Qoder CN Auto

> 把每天重复点击的工作交给 GitHub。
> 配置一次，云端自动查询活动、领取支持的奖励并续期 Token，不需要服务器，也不用一直开着电脑。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

本项目面向 **Qoder CN（国内版）**，使用设备 OAuth Access Token（AT）和 Refresh Token（RT），不使用 PAT。

| 功能 | 当前实现 |
| --- | --- |
| 🌞 每日签到 | 查询活动列表，仅提交服务端标记为可领取的活动 |
| 🎁 活动领奖 | 识别领取成功、重复领取及失败结果，避免重复提交同一活动 |
| 🔄 Token 续期 | 按需刷新 AT；若返回新 RT 则同步更新，及时保存 |
| 👥 多账号 | 使用手机号区分账号，逐账号执行并隔离 API 请求异常 |
| 📊 结果记录 | 在 Actions 日志中记录活动数量、成功领取、重复领取和失败次数 |
| ☁️ 云端运行 | GitHub Actions 定时执行，运行时不需要安装 Qoder 客户端 |

GitHub Actions 默认在北京时间每天 **07:00、12:00 和 23:30** 自动运行。

> [!NOTE]
> 当前为实验版本，尚未进行真实账号签到验证。实际领取结果由服务端活动资格、认证状态及接口规则决定；仅凭 AT/RT 不保证获得积分。本项目不会伪造设备身份或绕过平台限制。

## ⚙️ 执行原理

<details>
<summary><strong>⚙️ 云端执行与任务运行原理（点击展开）</strong></summary>

### 核心执行流程

本项目采用 **GitHub Actions + Python + HTTP API** 架构。云端运行使用 Python 标准库，不需要安装或启动 Qoder 桌面端。

```mermaid
flowchart TD
    A[GitHub Actions 定时或手动触发] --> B[检查私有仓库并读取账号状态]
    B --> C[按需续期并保存最新 Token]
    C --> D[查询 Qoder CN 活动列表]
    D --> E{存在可领取活动?}
    E -->|是| F[提交领取请求并记录服务端结果]
    E -->|否| G[记录无可领取活动]
    F --> H[输出运行日志]
    G --> H
```

### 模块与职责

| 模块 | 实现原理 |
| --- | --- |
| 定时调度 | `.github/workflows/qoder-cn.yml` 在 Ubuntu Runner 上定时或手动运行 |
| 账号管理 | `qoder_daily.py` 首次从 Secret 初始化，之后优先读取私有仓库中的 JSON |
| Token 续期 | AT 距记录的过期时间不足约 7 小时，或活动查询遇到符合续期条件的 HTTP 401 时刷新 |
| 活动领取 | 查询最新活动，仅处理 `CLAIMABLE` 状态，并根据服务端响应判断是否领取成功 |
| 状态保存 | 初始化和续期时通过原子文件替换及 Git 提交保存状态，推送至当前运行分支 |
| 结果报告 | 逐账号输出领取、重复领取、失败和活动列表数量 |

### 设计特点与运行边界

- **云端执行**：本机只用于首次获取凭证及必要的账号维护。
- **状态持久化**：续期后及时保存；未返回新 RT 时保留原 RT。
- **多账号隔离**：单个账号的 API 异常不影响其他账号；凭证文件或仓库写入失败则停止运行。
- **按状态执行**：只处理服务端允许领取的活动，不重复提交同一活动；收到认证、权限或限流错误时停止该账号本轮领取。
- **结果边界**：目前未实现积分余额统计、PushPlus 通知、桌面任务等功能；无可领取活动不代表签到成功。

</details>

## 🚀 五分钟部署

<details>
<summary><strong>📖 配置教程（点击展开）</strong></summary>

### 1. 用模板创建自己的仓库

点击页面右上角：

```text
Use this template
→ Create a new repository
```

- 仓库名称可以随意填写
- 可见性选择 `Private`
- 勾选 `Include all branches`
- 点击 `Create repository`

进入新仓库的 `Settings` → `General`，将默认分支（Default branch）切换为 `qoder-cn-auto`。

> [!IMPORTANT]
> 使用中的仓库必须保持私有。

### 2. 获取 Token

在电脑上安装并登录 Qoder CN，按自己的系统选择下面一段命令，完整复制到终端运行。

按提示输入当前账号的手机号，然后选择：

- `1`：首次配置
- `2`：后续添加或更新账号

首次使用请选择 `1`，复制终端输出的完整一行。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置 / 后续维护）</strong></summary>

打开「终端（Terminal）」，确认已安装 Python 3。复制下面整段命令运行；若弹出钥匙串授权提示，确认来自刚运行的命令后允许。

```bash
python3 - <<'PY'
import hashlib
import json
import re
import subprocess
from pathlib import Path

with open("/dev/tty", "r") as tty, open("/dev/tty", "w") as out:
    print("请输入当前账号手机号：", end="", file=out, flush=True)
    phone = tty.readline().strip()
    print("输出格式（1=首次配置，2=JSON）：", end="", file=out, flush=True)
    mode = tty.readline().strip()

if not re.fullmatch(r"\+?[0-9]{5,20}", phone) or mode not in ("1", "2"):
    raise SystemExit("手机号或输出格式不正确")

root = Path.home() / "Library" / "Application Support"
paths = [root / name / "auth.v1.dat" for name in
         ("com.qodercn.app.stable", "com.qoder.cn.app.stable")]
path = next((p for p in paths if p.is_file()), None)
if path is None:
    raise SystemExit("未找到新版 Qoder CN 登录态，请先登录客户端")

blob = path.read_bytes()
if not blob.startswith(b"v10"):
    raise SystemExit("不支持当前客户端凭证格式")

try:
    password = subprocess.check_output(
        ["security", "find-generic-password", "-s", "Qoder CN App Safe Storage",
         "-a", "Qoder CN App Key", "-w"], timeout=60).rstrip(b"\r\n")
    key = hashlib.pbkdf2_hmac("sha1", password, b"saltysalt", 1003, 16)
    plain = subprocess.check_output(
        ["openssl", "enc", "-d", "-aes-128-cbc", "-K", key.hex(),
         "-iv", "20" * 16], input=blob[3:], stderr=subprocess.DEVNULL)
    auth = json.loads(plain)
    at, rt = auth["token"], auth["refreshToken"]
except (subprocess.SubprocessError, ValueError, KeyError):
    raise SystemExit("无法读取登录态，请确认客户端版本和钥匙串授权") from None

if not isinstance(at, str) or not isinstance(rt, str) or not at.startswith("dt-") or not rt.startswith("drt-"):
    raise SystemExit("未找到有效的设备 OAuth AT/RT")
if mode == "1":
    print(f"{phone}:{at}:{rt}")
else:
    print(json.dumps({phone: {"access_token": at, "refresh_token": rt}},
                     ensure_ascii=False, indent=2))
PY
```

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置 / 后续维护）</strong></summary>

打开 PowerShell 7.4 或以上版本（不是 CMD），完整复制下面代码运行。

```powershell
$ErrorActionPreference = "Stop"
$phone = (Read-Host "请输入当前账号手机号").Trim()
$mode = (Read-Host "输出格式（1=首次配置，2=JSON）").Trim()
if ($phone -notmatch '^\+?[0-9]{5,20}$' -or $mode -notin @("1","2")) {
    throw "手机号或输出格式不正确"
}
$root = @("com.qodercn.app.stable", "com.qoder.cn.app.stable") |
    ForEach-Object { Join-Path $env:APPDATA $_ } |
    Where-Object { Test-Path (Join-Path $_ "auth.v1.dat") } |
    Select-Object -First 1
if (-not $root) { throw "未找到新版 Qoder CN 登录态，请先登录客户端" }

Add-Type -AssemblyName System.Security.Cryptography.ProtectedData
$localState = Get-Content -Raw (Join-Path $root "Local State") | ConvertFrom-Json
$wrapped = [Convert]::FromBase64String($localState.os_crypt.encrypted_key)
if ([Text.Encoding]::ASCII.GetString($wrapped,0,5) -ne "DPAPI") {
    throw "不支持当前客户端的密钥格式"
}
$key = [Security.Cryptography.ProtectedData]::Unprotect(
    [byte[]]$wrapped[5..($wrapped.Length-1)],
    $null, [Security.Cryptography.DataProtectionScope]::CurrentUser)
$blob = [IO.File]::ReadAllBytes((Join-Path $root "auth.v1.dat"))
if ($blob.Length -le 31 -or [Text.Encoding]::ASCII.GetString($blob,0,3) -ne "v10") {
    throw "不支持当前客户端凭证格式"
}
$nonce = [byte[]]$blob[3..14]
$cipher = [byte[]]$blob[15..($blob.Length-17)]
$tag = [byte[]]$blob[($blob.Length-16)..($blob.Length-1)]
$plain = [byte[]]::new($cipher.Length)
$aes = [Security.Cryptography.AesGcm]::new($key,16)
try { $aes.Decrypt($nonce,$cipher,$tag,$plain) } finally { $aes.Dispose() }
$auth = [Text.Encoding]::UTF8.GetString($plain) | ConvertFrom-Json
$at = $auth.token
$rt = $auth.refreshToken
if ($at -notlike "dt-*" -or $rt -notlike "drt-*") {
    throw "未找到有效的设备 OAuth AT/RT"
}
if ($mode -eq "1") {
    Write-Output ("${phone}:${at}:${rt}")
} else {
    @{ $phone = @{ access_token = $at; refresh_token = $rt } } |
        ConvertTo-Json -Depth 4
}
```

</details>

> 如果提示找不到登录态，请先登录 Qoder CN 后重试。不要分享终端输出的 Token。

### 3. 把 Token 放进 GitHub Secret

进入自己刚创建的私有仓库：

```text
Settings
→ Secrets and variables
→ Actions
→ New repository secret
```

填写：

```text
Name: QODER_REFRESH_TOKEN
Secret: 第 2 步生成的完整一行
```

首次配置只需要填写一个账号，例如：

```text
13800138000:dt-example-at:drt-example-rt
```

使用自己的实际输出，点击 `Add secret`。

以后新增账号或更换 Token，按照第 6 步修改 JSON 文件即可，不需要再修改 Secret。

### 4. 允许 Actions 保存新 Token

依次进入：

```text
Settings
→ Actions
→ General
→ Workflow permissions
```

选择 `Read and write permissions`，然后点击 `Save`。

### 5. 点一下，让它跑起来

打开仓库的 `Actions` 页面，若有启用工作流的提示，先点击启用。

```text
Qoder CN Daily
→ Run workflow
→ 选择 qoder-cn-auto
→ Run workflow
```

出现绿色对勾后，查看运行日志确认账号数量和领奖结果。

首次运行后，仓库会生成 `qoder_refresh_tokens.json`。之后每天自动运行，不需要保持电脑开机。

如果只使用 Qoder，可以在 Actions 页面选择 `Daily` → 右上角 `…` → `Disable workflow`，关闭 WorkBuddy 工作流。

### 6. 后续添加多个账号或更换 Token

首次运行生成 `qoder_refresh_tokens.json` 后，以后只需要修改这个文件，不需要再修改 `QODER_REFRESH_TOKEN`。

1. 登录需要添加或更换 Token 的 Qoder CN 账号。
2. 运行第 2 步的命令，选择 `2`，复制生成的 JSON。
3. 打开自己的私有仓库，切换到 `qoder-cn-auto` 分支，点击 `qoder_refresh_tokens.json` → 右上角铅笔图标。

#### 添加多个账号

假设原来只有一个账号：

```json
{
  "13800138000": {
    "access_token": "dt-example-at-1",
    "refresh_token": "drt-example-rt-1"
  }
}
```

将第二个账号添加到同一个 JSON 文件中：

```json
{
  "13800138000": {
    "access_token": "dt-example-at-1",
    "refresh_token": "drt-example-rt-1"
  },
  "13900139000": {
    "access_token": "dt-example-at-2",
    "refresh_token": "drt-example-rt-2"
  }
}
```

有更多账号就继续按相同格式添加。每个账号之间用英文逗号分隔，保留原有账号。

#### 更换已有账号的 Token

找到需要更换的手机号，把该账号下的 `access_token`（AT）和 `refresh_token`（RT）替换为新值。如果有旧的 `expires` 字段，也请删除，其他账号保持不变。

例如，只更换第一个账号的 Token：

```json
{
  "13800138000": {
    "access_token": "dt-new-at",
    "refresh_token": "drt-new-rt"
  },
  "13900139000": {
    "access_token": "dt-example-at-2",
    "refresh_token": "drt-example-rt-2"
  }
}
```

修改完成后，点击 `Commit changes` 保存，再手动运行一次 `Qoder CN Daily` 即可。

</details>

## 🔄 Token 为什么不用天天换

<details>
<summary><strong>🔄 Token 自动续期与多账号维护（点击展开）</strong></summary>

第一次运行时，工作流从 `QODER_REFRESH_TOKEN` 读取账号信息，生成 `qoder_refresh_tokens.json`。

之后自动续期并保存最新 Token，下次继续使用。正常情况下只需要配置一次 Secret。

需要新增账号、更新账号或重新登录时，请按照上方配置教程第 6 步操作。

</details>

## 📁 仓库里有什么

```text
.github/workflows/qoder-cn.yml  Qoder CN GitHub Actions 工作流
qoder_daily.py                  Qoder CN 活动领取与续期入口
qoder_refresh_tokens.json       私有仓库运行时生成（不要公开）
README.md                       配置与使用说明
LICENSE                         开源许可证
```

本分支还保留 WorkBuddy 的 `daily.py`、`requirements.txt`、`wb_refresh_tokens.example.jsonc` 和 `.github/workflows/daily.yml`；它们不是 Qoder 工作流的依赖。

## 🔐 请认真看这几条

- 从本分支创建的运行仓库必须保持 `Private`。
- 不要公开手机号、AT、RT、认证文件或未脱敏日志。
- 初次凭证只能放在指定 Secret 中，续期后的明文状态仅保存于私有仓库。
- 所有有仓库读取权限的人都可能访问当前和历史凭证；如发生泄露，请尽快撤销凭证并重新登录，不能仅删除文件。
- 不建议让多个仓库同时运行同一账号，避免凭证轮换冲突；更换仓库前先停用旧工作流。

## ❓ 常见问题

<details>
<summary><strong>云端运行需要安装 Qoder 客户端吗？</strong></summary>

不需要。当前配置教程使用本机客户端获取初始登录凭证，后续 GitHub Actions 通过 HTTP API 查询活动、领取奖励和续期。

</details>

<details>
<summary><strong>为什么提示找不到认证文件或不支持凭证格式？</strong></summary>

请先登录 Qoder CN 桌面端，确认当前系统用户、客户端版本及权限。现有命令仅支持文中指定的新版存储布局，并未在真实 macOS / Windows 客户端验证。

</details>

<details>
<summary><strong>为什么工作流成功但没有领取到奖励？</strong></summary>

可能是当天已经领取、没有可领取活动、账号不符合活动资格，或者服务端规则发生变化。请查看日志中的领取结果，不能仅凭工作流绿色对勾判断签到或积分到账。

</details>

<details>
<summary><strong>以后还需要重新添加 Token 吗？</strong></summary>

正常情况下会自动续期并保存最新状态。如果 RT 已失效或账号登录状态发生变化，则需要重新登录并按后续维护步骤更新凭证。

</details>

<details>
<summary><strong>为什么定时任务没有执行？</strong></summary>

请确认 Qoder 分支内容位于运行仓库的默认分支、工作流已经启用、仓库保持私有且有写权限。GitHub Actions 的定时任务可能延迟。

</details>

## 📄 许可证

本项目采用 [MIT License](LICENSE)。

本项目参考 [TraeWorkAssistant](https://github.com/smart-open/TraeWorkAssistant) 和 [Qoder 平台研究文档](https://github.com/NextAgentX/qoder-trae-workbuddy-switch/blob/main/docs/specs/QODER-PLATFORM.md)，不属于 Qoder 官方项目。

如果这个项目帮你省下了一点时间，欢迎点个 ⭐。

## 🤝 欢迎贡献

欢迎通过 Issue 和 Pull Request 参与项目维护与改进。

- [问题反馈（Question）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=question.yml)：报告异常、兼容性问题或使用疑问。
- [新功能建议（New Feature）](https://github.com/gdemoni/workbuddy-Auto/issues/new?template=new_feature.yml)：提出功能需求或优化建议。
- [Pull Request 模板](https://github.com/gdemoni/workbuddy-Auto/blob/clean-template/.github/pull_request_template.md)：提交代码时请说明问题、改动及验证结果，并关联对应 Issue。

### 贡献流程

1. Fork 本项目到自己的 GitHub 账号。
2. 基于 `qoder-cn-auto` 创建功能分支：`git checkout -b feature/your-feature qoder-cn-auto`。
3. 提交修改：`git add .`，然后执行 `git commit -m "feat: describe your change"`。
4. 推送分支：`git push origin feature/your-feature`。
5. 提交 Pull Request，目标分支选择 `qoder-cn-auto`，并填写关联 Issue（如 `Closes #15`）。

### 提交前请注意

- 每个 PR 尽量聚焦一个主题；大型重构、依赖更新及工作流变更建议拆分提交。
- 若修改默认行为、配置格式或兼容性，请说明影响范围、迁移步骤及回滚方案。
- 新功能与缺陷修复应提供相应测试；涉及用户可见变化时同步更新文档。
- 请勿提交真实账号、Token、Cookie、密码、认证文件或未脱敏的日志。
- 安全相关问题请通过 GitHub 私密渠道或联系维护者反馈，不要在公开 Issue 中披露敏感细节。

贡献前请先查看 [现有 Issues](https://github.com/gdemoni/workbuddy-Auto/issues) 和 [Pull Requests](https://github.com/gdemoni/workbuddy-Auto/pulls)，避免重复工作。
