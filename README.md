# 🌱 WorkBuddy Auto

> 把每天重复点击的工作交给 GitHub。  
> 配置一次，云端自动签到、做任务、领奖励，不需要服务器，也不用一直开着电脑。

![Python](https://img.shields.io/badge/Python-3.11-blue)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 它能做什么

配置好之后，`daily.py` 会按账号续期 Token、查询积分 / 用量 / 成长，再做下面列出的任务，最后把已完成任务的奖励领掉。重复运行只补还没做完的部分。

任务清单与当前 `daily.py` 对齐，更新日期 **2026-12-08**。服务端若改了任务码，以运行日志里的「未覆盖新任务」为准。

| 能力 | 今天实际会做的事 |
| --- | --- |
| 🔐 Token 续期 | 用刷新令牌滚动续期，并把新状态写回 `wb_refresh_tokens.json` |
| 👥 多账号 | 一个 JSON 里放多个账号，按账号串行执行 |
| 💰 状态查询 | 积分套餐、用量统计、成长数据（等级 / 连签 / 能量） |
| ☁️ 云端成长任务 | 14 项，走接口，Linux / GitHub Actions 上也会跑 |
| 🎓 指定专家体验 | 6 个点名专家；对不上专家的同类新任务会跳过 |
| 🖥️ 桌面任务 | 2 项，需要 Windows 桌面端；GitHub Actions 上跳过 |
| 🎮 互动玩法 | 抽奖、盲盒、Buddy、旅行、连签兑换、补签、礼包等 |
| 🎁 自动领奖 | 全部步骤之后，领取状态为已完成的任务奖励 |
| 📣 消息通知 | 可选 `PUSHPLUS_TOKEN`，把结果推到微信 |

GitHub Actions 默认在北京时间每天 **07:00、12:00 和 23:30** 自动运行。工作流使用 Linux，并固定传入 `--no-desktop`。

### 当前支持的任务清单

单账号顺序：仍未完成的桌面任务（仅 Windows）→ 登记尚未接受的任务 → 云端成长任务与指定专家体验 → 互动玩法 → 工作台搭建师（任务出现时）→ 未知任务提示 → 统一领奖。下表按类型分组，任务码与脚本里的判断一致。已完成或已领奖的项会跳过。

#### 云端成长任务

| 任务 | 任务码 | 说明 |
| --- | --- | --- |
| 每日签到 | 签到接口 | 调用每日签到并记录积分与连签天数 |
| 设计创意模式 | `create_canvas` | 上报设计画布任务事件 |
| 探索优秀灵感 | `playbook_prompt` | 上报官方灵感发送事件 |
| 设置自动化任务 | `automation_1` | 上报自动化任务的创建与执行事件 |
| 召唤 3 次专家团 | `Expert_team_use_3` | 真实团队对话，最多补到 3 次 |
| 发现应用 | `Buddy_App` | 上报应用发现与进入事件 |
| 企鹅教师助手 | `Buddy_App_QQ` | 与「发现应用」同一次流程 |
| 和平精英主题 | `Hp_Appearance` | 切换内置主题 |
| 体验资料库 | `Library_read` | 上报资料库文档点击 |
| 召唤 5 次专家 | `expert_5` | 普通专家使用事件，最多补到 5 次 |
| 使用 5 个模板 | `template_5` | 五个内置模板场景，最多补到 5 个 |
| GLM-5.2 模型对话 | `Model_chat_GLM5.2` | 用 GLM-5.2 发起 1 次对话 |
| 和 AI 聊天 5 次 | `chat_5` | 连续补到 5 次短对话 |
| 夜猫子活动 | `black_cat` | 只在运行环境本地时间 23:00 至次日 08:00 前发对话，见下方边界 |

#### 指定专家体验

这六项写在 `EXPERT_EXPERIENCE_TASKS` 里。脚本先接受任务，再发起一次真实对话；只有拿到完整回复和服务端消息 ID 才上报完成事件。服务端若还没把任务标成完成，日志会说明，不会再补发对话。

| 任务码 | 专家 |
| --- | --- |
| `Expert_lighthouse` | 腾讯轻量云专家 |
| `WorkBuddy_Valorant` | 无畏契约拼豆专家 |
| `expert_use_maidehao` | 卖得好 |
| `expert_use_douyinyin` | 斗音音 |
| `expert_use_shangjia_xuanchuan` | 商家宣传设计师 |
| `expert_use_bowangwang` | 播旺旺 |

任务列表里其他 `expert_use_` 开头的任务，只有从官方链接或专家市场能唯一对上专家时才会尝试。对不上就跳过，留给人工处理。未解锁、未到开放时间、活动已结束，或活动时间认不出来时，也不会发对话。

#### 桌面任务

需要本机已安装的 **Windows** WorkBuddy。GitHub Actions 跑在 `ubuntu-latest` 上，工作流固定加上 `--no-desktop`，这两项在云端不会执行。非 Windows 环境即使不加该参数，脚本也会自动跳过。

| 任务 | 任务码 | 说明 |
| --- | --- | --- |
| 桌面端对话 1 次 | `RichMeow_Chat` | 通过桌面端发一条对话 |
| 尝鲜热门技能 | `skill_1` | 安装并调用内置技能 |

未完成才会做，完成后不再重复。

#### 工作台搭建师

成长中心出现 `workstation_expert` 且尚未完成时，脚本会尝试用 Windows 桌面端和「工作台搭建师」对话。任务不存在或已经完成则直接返回。当前实现只走桌面端对话，也不看 `--no-desktop`。Linux / GitHub Actions 上没有客户端；这项若仍未完成，该账号本轮会在这一步失败，后面的未知任务提示和领奖也不会执行。多数账号没有这项未完成任务时不受影响。

#### 互动玩法

| 玩法 | 行为 |
| --- | --- |
| 抽奖 | 有剩余次数就抽完 |
| 盲盒 | 能量足够就开，每次 10 能量，单轮最多 5 次 |
| Buddy 信息 | 查询当前 Buddy |
| 派猫猫旅行 | 到达则领礼物，空闲则出发，旅行中只等待 |
| 连签兑换 | 连签达到 7 / 14 / 28 天时兑换入门 / 进阶 / 巅峰档，已兑过会跳过 |
| 补签卡 | 昨天漏签且卡还有余量时自动补签 |
| 礼包 / 补偿 | 尝试领取新手礼包；补偿活动开启时一并领取 |
| 徽章 | 查询已获得数量 |
| 第一只 Buddy | 新账号的 `first_buddy` 未完成时领取 |

#### 运行边界

**桌面任务。** GitHub Actions 是 Linux，工作流传入 `--no-desktop`。`RichMeow_Chat` 和 `skill_1` 只在 Windows 桌面端执行。

**夜猫子。** `black_cat` 看的是进程本地时钟，本地小时落在 23 点到次日 8 点前才发对话，否则只记录并跳过。青龙若使用北京时间，23:30 的定时落在这个窗口里。GitHub Actions 的 Runner 默认是 UTC，本仓库工作流没有设置 `TZ`：

| 定时（北京时间） | Runner 本地时间（默认 UTC） | 夜猫子 |
| --- | --- | --- |
| 07:00 | 23:00 | 会尝试 |
| 12:00 | 04:00 | 会尝试（此时北京时间是中午） |
| 23:30 | 15:30 | 跳过 |

是否被服务端记入 `black_cat`，以当次日志里的进度为准。

**未知任务。** `t_unknown_tasks` 只把脚本还不认识、且未完成的任务打进日志，不会自己编一种做法。需要微信扫码关注公众号，或涉及真实捐款 / 公益的，会单独标成需手动。已经写在排除名单里、但没有自动做法的任务（例如 `Expert_Philanthropy`）不会被完成，也不会再报成新任务。

<details>
<summary><strong>⚙️ WorkBuddy 技术原理（点击展开）</strong></summary>

### 核心执行流程

本项目采用 **GitHub Actions + Python + HTTP API** 的架构，不需要在云端安装或启动 WorkBuddy 桌面客户端。

```mermaid
flowchart TD
    A[GitHub Actions 定时触发] --> B[读取账号认证状态]
    B --> C{Token 是否需要续期}
    C -->|是| D[刷新 Token]
    C -->|否| E[查询状态并签到]
    D --> E
    E --> F[执行成长任务与领取奖励]
    F --> G[保存最新状态]
    G --> H[汇总结果与可选消息通知]
```

### 模块与职责

| 模块 | 实现原理 |
| --- | --- |
| 定时调度 | GitHub Actions 在 Linux Runner 上定时或手动执行 `daily.py` |
| 账号管理 | 首次通过 GitHub Actions Secret 初始化账号，后续读取私有仓库中的账号状态 |
| Token 续期 | 检查 Access Token 有效期及上次续期时间，按需刷新并保存更新后的认证状态 |
| 每日签到 | 调用 WorkBuddy 服务端签到接口，处理签到结果 |
| 成长任务 | 查询任务进度，执行支持云端运行的任务并领取已完成任务的奖励 |
| 互动玩法 | 根据活动状态执行支持的互动操作 |
| 结果通知 | 汇总账号执行结果，可选通过 PushPlus 发送通知 |

### 设计特点与运行边界

- **云端执行**：签到与支持的成长任务通过 HTTP 请求完成，本地电脑无需持续开机。
- **状态持久化**：每次工作流结束后保存更新的认证状态，供下一轮运行使用。
- **多账号隔离**：逐账号执行，尽量避免单个账号异常影响其他账号。
- **按状态执行**：根据任务完成情况执行待办，减少重复请求。
- **平台限制**：Windows 桌面任务在 Linux Runner 中跳过；夜猫子按 Runner 本地时钟判断窗口；脚本不认识的新任务只提示。完整清单和边界见上方「当前支持的任务清单」。服务端活动规则、账号资格及接口变更可能影响执行。

### 安全与维护

- 运行仓库必须为私有仓库，避免将真实凭据、账号状态文件或日志公开。
- Token 自动续期不等于永久有效，认证失效时仍需重新登录授权。
- 工作流成功不一定代表所有奖励均已到账，应结合服务端状态及执行日志核对。
- 后续维护应优先启用 HTTPS 证书校验、减少凭据在 Git 历史中的留存，并完善业务响应与奖励到账校验。

</details>

## 🚀 五分钟部署

### 1. 用模板创建自己的仓库

点击页面右上角：

```text
Use this template
→ Create a new repository
```

+ 仓库名称可以随意填写
+ 可见性必须选择 `Private`
+ 最后点击 `Create repository`

> [!IMPORTANT]
> 使用中的仓库必须保持私有。任务运行后会保存用于自动续期的 Token，不要把自己的运行仓库公开。

### 2. 获取 Token

先在电脑上安装并登录 WorkBuddy，进入主界面后再运行对应命令。按提示填写**当前登录账号的手机号**。

以下四段命令均可**独立运行**，自行读取并处理本机凭据，不依赖其他命令或剪贴板已有内容。支持明文及受支持的 `$wbEncrypted / suite 1` 加密字段；其他客户端版本可能需要进一步适配。

命令只读取认证文件，不修改客户端登录状态、不发送网络请求。加密字段通过本机 WorkBuddy 客户端运行时处理。提取成功不代表已通过服务端有效性验证。

#### 首次配置：获取 手机号:AT:RT

仅在首次配置 GitHub Secret 时，按系统选择下面一段命令。输出格式为 `手机号:AT:RT`，复制完整一行到第 3 步的 `WORKBUDDY_REFRESH_TOKEN`。

<details>
<summary><strong>🍎 macOS 获取命令（首次配置）</strong></summary>

打开 Terminal，确认有 Python 3。完整复制代码块，包含第一行 `python3 - <<'PY'` 和最后一行 `PY`。

```bash
python3 - <<'PY'
import json
import os
import plistlib
import re
import subprocess
import sys
from pathlib import Path

def fail(msg):
    sys.exit("提取失败：" + msg)

try:
    with open("/dev/tty", "w") as tty:
        tty.write("请输入当前 WorkBuddy 账号的手机号：")
        tty.flush()
    with open("/dev/tty", "r") as tty:
        phone = tty.readline().strip()
except OSError:
    fail("无法读取手机号，请在 Mac 终端运行。")
if not re.fullmatch(r"\+?[0-9]{5,20}", phone):
    fail("手机号为空或格式不正确。")

path = Path.home() / "Library/Application Support/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info"
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    fail("无法读取认证文件，请先登录 WorkBuddy。")
auth = data.get("auth") or {}
values = {}
for field in ("accessToken", "refreshToken"):
    top = data.get(field)
    values[field] = top if isinstance(top, str) and top else auth.get(field)
    if values[field] is None:
        fail("认证文件缺少 " + field)

js = r"""
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
"""

if any(not isinstance(v, str) for v in values.values()):
    executables = []
    override = os.environ.get("WORKBUDDY_EXE")
    if override:
        executables.append(Path(override).expanduser())
    else:
        for root in (Path("/Applications"), Path.home() / "Applications"):
            for bundle in root.glob("*.app"):
                if "workbuddy" not in bundle.name.lower():
                    continue
                try:
                    with (bundle / "Contents/Info.plist").open("rb") as f:
                        name = plistlib.load(f)["CFBundleExecutable"]
                    if Path(name).name == name:
                        executables.append(bundle / "Contents/MacOS" / name)
                except Exception:
                    pass
    executables = [p for p in executables if p.is_file()]
    if not executables:
        fail("未找到 WorkBuddy 客户端。")
    env = os.environ.copy()
    env["ELECTRON_RUN_AS_NODE"] = "1"
    errors = []
    for exe in executables:
        try:
            proc = subprocess.run(
                [str(exe), "-e", js], input=json.dumps(values),
                text=True, capture_output=True, env=env, timeout=20
            )
            result = json.loads(proc.stdout)
            if result.get("ok"):
                values = result["result"]
                break
            errors.append(result.get("error", "UNKNOWN"))
        except subprocess.TimeoutExpired:
            errors.append("TIMEOUT")
        except Exception:
            errors.append("RUNTIME_UNAVAILABLE")
    else:
        fail("解密未成功：" + ", ".join(errors))

def normalize(v):
    if not isinstance(v, str):
        return ""
    v = v.strip()
    for _ in range(2):
        try:
            decoded = json.loads(v)
        except (ValueError, TypeError):
            break
        if not isinstance(decoded, str):
            break
        v = decoded.strip()
    return v

at = normalize(values["accessToken"])
rt = normalize(values["refreshToken"])
for name, value in (("AT", at), ("RT", rt)):
    if not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", value):
        fail(name + " 为空或格式异常，未输出凭据。")

print(f"{phone}:{at}:{rt}")
PY
```

</details>

<details>
<summary><strong>🪟 Windows 获取命令（首次配置）</strong></summary>

打开 **PowerShell（不是 CMD）**，完整复制代码块运行。不需要另装 Python 或 Node.js。成功后显示完整一行并尝试复制到剪贴板。

```powershell
& {
    $ErrorActionPreference = "Stop"
    try {
        $phone = (Read-Host "请输入当前 WorkBuddy 账号的手机号").Trim()
        if ($phone -notmatch '^\+?[0-9]{5,20}$') {
            throw "手机号格式不正确"
        }
        $path = Join-Path $env:LOCALAPPDATA "CodeBuddyExtension\Data\Public\auth\workbuddy-desktop.info"
        if (-not (Test-Path -LiteralPath $path)) {
            throw "找不到认证文件，请先登录 WorkBuddy"
        }
        $data = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
        $tokens = @{}
        foreach ($name in @("accessToken", "refreshToken")) {
            if ($data.$name -is [string] -and $data.$name) {
                $tokens[$name] = $data.$name
            } else {
                $tokens[$name] = $data.auth.$name
            }
            if ($null -eq $tokens[$name]) { throw "认证文件缺少 $name" }
        }

        $js = @'
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
'@

        $encrypted = @($tokens.Values | Where-Object { $_ -isnot [string] }).Count -gt 0
        if ($encrypted) {
            $paths = @()
            if ($env:WORKBUDDY_EXE) {
                $paths += $env:WORKBUDDY_EXE
            } else {
                $paths += @(
                    "$env:LOCALAPPDATA\Programs\WorkBuddy\WorkBuddy.exe"
                    "$env:LOCALAPPDATA\WorkBuddy\WorkBuddy.exe"
                    "$env:ProgramFiles\WorkBuddy\WorkBuddy.exe"
                    "${env:ProgramFiles(x86)}\WorkBuddy\WorkBuddy.exe"
                )
                foreach ($root in @(
                    "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
                    "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
                    "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*"
                )) {
                    foreach ($app in (Get-ItemProperty $root -ErrorAction SilentlyContinue)) {
                        if ($app.DisplayName -notlike "*WorkBuddy*") { continue }
                        if ($app.InstallLocation) {
                            $paths += Join-Path $app.InstallLocation "WorkBuddy.exe"
                        }
                        if ($app.DisplayIcon) {
                            $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*$', '').Trim().Trim('"')
                            if ([IO.Path]::GetFileName($icon) -ieq "WorkBuddy.exe") {
                                $paths += $icon
                            }
                        }
                    }
                }
            }
            $paths = @($paths | Where-Object {
                Test-Path -LiteralPath $_ -PathType Leaf
            } | Select-Object -Unique)
            if ($paths.Count -eq 0) {
                throw '找不到客户端。先运行 $env:WORKBUDDY_EXE="D:\实际路径\WorkBuddy.exe"，再重新运行整段代码'
            }
            $encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($js))
            $payload = $tokens | ConvertTo-Json -Depth 10 -Compress
            $success = $false
            $errors = @()
            foreach ($exe in $paths) {
                $process = New-Object System.Diagnostics.Process
                try {
                    $info = New-Object System.Diagnostics.ProcessStartInfo
                    $info.FileName = $exe
                    $info.Arguments = '-e "eval(Buffer.from(''' + $encoded + ''',''base64'').toString(''utf8''))"'
                    $info.UseShellExecute = $false
                    $info.CreateNoWindow = $true
                    $info.RedirectStandardInput = $true
                    $info.RedirectStandardOutput = $true
                    $info.RedirectStandardError = $true
                    $info.EnvironmentVariables["ELECTRON_RUN_AS_NODE"] = "1"
                    $process.StartInfo = $info
                    [void]$process.Start()
                    $outTask = $process.StandardOutput.ReadToEndAsync()
                    $errTask = $process.StandardError.ReadToEndAsync()
                    $process.StandardInput.Write($payload)
                    $process.StandardInput.Close()
                    if (-not $process.WaitForExit(20000)) {
                        $process.Kill()
                        $errors += "TIMEOUT"
                        continue
                    }
                    $reply = $outTask.GetAwaiter().GetResult() | ConvertFrom-Json
                    [void]$errTask.GetAwaiter().GetResult()
                    if ($reply.ok) {
                        $tokens = @{
                            accessToken = $reply.result.accessToken
                            refreshToken = $reply.result.refreshToken
                        }
                        $success = $true
                        break
                    }
                    $errors += [string]$reply.error
                } catch {
                    $errors += "RUNTIME_UNAVAILABLE"
                } finally {
                    $process.Dispose()
                }
            }
            if (-not $success) { throw ("解密失败：" + ($errors -join ", ")) }
        }

        foreach ($name in @("accessToken", "refreshToken")) {
            $v = $tokens[$name]
            if ($v -isnot [string]) { throw "$name 类型异常" }
            $v = $v.Trim()
            for ($i = 0; $i -lt 2; $i++) {
                try {
                    $decoded = ConvertFrom-Json -InputObject $v -ErrorAction Stop
                    if ($decoded -isnot [string]) { break }
                    $v = $decoded.Trim()
                } catch { break }
            }
            if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*$') {
                throw "$name 为空或格式异常"
            }
            $tokens[$name] = $v
        }

        $text = "{0}:{1}:{2}" -f $phone, $tokens["accessToken"], $tokens["refreshToken"]
        Write-Output $text
        try {
            Set-Clipboard -Value $text -ErrorAction Stop
            Write-Host "已复制到剪贴板，可以直接粘贴到 GitHub Secret。" -ForegroundColor Green
        } catch {
            Write-Host "自动复制失败，请手动复制上面的输出。" -ForegroundColor Yellow
        }
    } catch {
        Write-Host ("提取失败：" + $_.Exception.Message) -ForegroundColor Red
    }
}
```

</details>

#### 后续维护：生成 JSON 文件内容

添加或更新账号时，再按系统选择下面一段命令。输出为完整 JSON，用于编辑私有仓库中的 `wb_refresh_tokens.json`，不要填入首次配置的 Secret。

<details>
<summary><strong>🍎 macOS 生成 JSON 命令（后续维护）</strong></summary>

打开 Terminal，完整复制代码块运行。这段命令可独立执行，不需要先运行首次配置命令。

```bash
python3 - <<'PY'
import json
import os
import plistlib
import re
import subprocess
import sys
from pathlib import Path

def fail(msg):
    sys.exit("提取失败：" + msg)

try:
    with open("/dev/tty", "w") as tty:
        tty.write("请输入当前 WorkBuddy 账号的手机号：")
        tty.flush()
    with open("/dev/tty", "r") as tty:
        phone = tty.readline().strip()
except OSError:
    fail("无法读取手机号，请在 Mac 终端运行。")
if not re.fullmatch(r"\+?[0-9]{5,20}", phone):
    fail("手机号为空或格式不正确。")

path = Path.home() / "Library/Application Support/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info"
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    fail("无法读取认证文件，请先登录 WorkBuddy。")
auth = data.get("auth") or {}
values = {}
for field in ("accessToken", "refreshToken"):
    top = data.get(field)
    values[field] = top if isinstance(top, str) and top else auth.get(field)
    if values[field] is None:
        fail("认证文件缺少 " + field)

js = r"""
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
"""

if any(not isinstance(v, str) for v in values.values()):
    executables = []
    override = os.environ.get("WORKBUDDY_EXE")
    if override:
        executables.append(Path(override).expanduser())
    else:
        for root in (Path("/Applications"), Path.home() / "Applications"):
            for bundle in root.glob("*.app"):
                if "workbuddy" not in bundle.name.lower():
                    continue
                try:
                    with (bundle / "Contents/Info.plist").open("rb") as f:
                        name = plistlib.load(f)["CFBundleExecutable"]
                    if Path(name).name == name:
                        executables.append(bundle / "Contents/MacOS" / name)
                except Exception:
                    pass
    executables = [p for p in executables if p.is_file()]
    if not executables:
        fail("未找到 WorkBuddy 客户端。")
    env = os.environ.copy()
    env["ELECTRON_RUN_AS_NODE"] = "1"
    errors = []
    for exe in executables:
        try:
            proc = subprocess.run(
                [str(exe), "-e", js], input=json.dumps(values),
                text=True, capture_output=True, env=env, timeout=20
            )
            result = json.loads(proc.stdout)
            if result.get("ok"):
                values = result["result"]
                break
            errors.append(result.get("error", "UNKNOWN"))
        except subprocess.TimeoutExpired:
            errors.append("TIMEOUT")
        except Exception:
            errors.append("RUNTIME_UNAVAILABLE")
    else:
        fail("解密未成功：" + ", ".join(errors))

def normalize(v):
    if not isinstance(v, str):
        return ""
    v = v.strip()
    for _ in range(2):
        try:
            decoded = json.loads(v)
        except (ValueError, TypeError):
            break
        if not isinstance(decoded, str):
            break
        v = decoded.strip()
    return v

at = normalize(values["accessToken"])
rt = normalize(values["refreshToken"])
for name, value in (("AT", at), ("RT", rt)):
    if not re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", value):
        fail(name + " 为空或格式异常，未输出凭据。")

result = {
    phone: {
        "refresh_token": rt,
        "access_token": at
    }
}
print(json.dumps(result, ensure_ascii=False, indent=2))
PY
```

</details>

<details>
<summary><strong>🪟 Windows 生成 JSON 命令（后续维护）</strong></summary>

打开 PowerShell，完整复制代码块运行。这段命令可独立执行，不读取剪贴板；成功后显示 JSON 并尝试复制到剪贴板。

```powershell
& {
    $ErrorActionPreference = "Stop"
    try {
        $phone = (Read-Host "请输入当前 WorkBuddy 账号的手机号").Trim()
        if ($phone -notmatch '^\+?[0-9]{5,20}$') {
            throw "手机号格式不正确"
        }
        $path = Join-Path $env:LOCALAPPDATA "CodeBuddyExtension\Data\Public\auth\workbuddy-desktop.info"
        if (-not (Test-Path -LiteralPath $path)) {
            throw "找不到认证文件，请先登录 WorkBuddy"
        }
        $data = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
        $tokens = @{}
        foreach ($name in @("accessToken", "refreshToken")) {
            if ($data.$name -is [string] -and $data.$name) {
                $tokens[$name] = $data.$name
            } else {
                $tokens[$name] = $data.auth.$name
            }
            if ($null -eq $tokens[$name]) { throw "认证文件缺少 $name" }
        }

        $js = @'
const crypto = require('crypto');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', s => input += s);
process.stdin.on('end', () => {
  let key;
  try {
    function decrypt(v) {
      if (typeof v === 'string') return v;
      if (!v || v.$wbEncrypted !== 1) throw Error('UNSUPPORTED_FORMAT');
      const e = JSON.parse(Buffer.from(v.envelope,'base64').toString('utf8'));
      if (e.suite !== 1) throw Error('UNSUPPORTED_SUITE');
      if (!key) {
        const p = JSON.parse(process._linkedBinding('electron_browser_workbuddy_storage').loggerGet());
        if (p.version !== 1 || typeof p.atRestSecretKey !== 'string')
          throw Error('RUNTIME_UNAVAILABLE');
        key = crypto.createHash('sha256').update(p.atRestSecretKey,'utf8').digest();
      }
      if (crypto.createHash('sha256').update(key).digest('hex').slice(0,16) !== e.keyId)
        throw Error('KEY_MISMATCH');
      function lp(s) {
        const b = Buffer.from(s,'utf8'), n = Buffer.alloc(4);
        n.writeUInt32BE(b.length);
        return Buffer.concat([n,b]);
      }
      const aad = Buffer.concat([
        Buffer.from('WB-AAD\0','ascii'), Buffer.from([1]),
        lp('WBEV1'), lp('sym-v1'), Buffer.from([0,0,0,1]),
        lp(e.keyId), Buffer.from([2,0,0])
      ]);
      const c = crypto.createDecipheriv('aes-256-gcm',key,Buffer.from(e.nonce,'base64'),{authTagLength:16});
      c.setAAD(aad);
      c.setAuthTag(Buffer.from(e.authTag,'base64'));
      const plain = Buffer.concat([c.update(Buffer.from(e.ciphertext,'base64')),c.final()]);
      try { return plain.toString('utf8'); }
      finally { plain.fill(0); }
    }
    const result = {};
    for (const [k,v] of Object.entries(JSON.parse(input))) result[k] = decrypt(v);
    process.stdout.write(JSON.stringify({ok:true,result}));
  } catch (e) {
    const allowed = ['UNSUPPORTED_FORMAT','UNSUPPORTED_SUITE','RUNTIME_UNAVAILABLE','KEY_MISMATCH'];
    process.stdout.write(JSON.stringify({
      ok:false,error:allowed.includes(e.message) ? e.message : 'DECRYPT_FAILED'
    }));
  } finally {
    if (key) key.fill(0);
  }
});
'@

        $encrypted = @($tokens.Values | Where-Object { $_ -isnot [string] }).Count -gt 0
        if ($encrypted) {
            $paths = @()
            if ($env:WORKBUDDY_EXE) {
                $paths += $env:WORKBUDDY_EXE
            } else {
                $paths += @(
                    "$env:LOCALAPPDATA\Programs\WorkBuddy\WorkBuddy.exe"
                    "$env:LOCALAPPDATA\WorkBuddy\WorkBuddy.exe"
                    "$env:ProgramFiles\WorkBuddy\WorkBuddy.exe"
                    "${env:ProgramFiles(x86)}\WorkBuddy\WorkBuddy.exe"
                )
                foreach ($root in @(
                    "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
                    "HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*"
                    "HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*"
                )) {
                    foreach ($app in (Get-ItemProperty $root -ErrorAction SilentlyContinue)) {
                        if ($app.DisplayName -notlike "*WorkBuddy*") { continue }
                        if ($app.InstallLocation) {
                            $paths += Join-Path $app.InstallLocation "WorkBuddy.exe"
                        }
                        if ($app.DisplayIcon) {
                            $icon = ([string]$app.DisplayIcon -replace ',\s*-?\d+\s*$', '').Trim().Trim('"')
                            if ([IO.Path]::GetFileName($icon) -ieq "WorkBuddy.exe") {
                                $paths += $icon
                            }
                        }
                    }
                }
            }
            $paths = @($paths | Where-Object {
                Test-Path -LiteralPath $_ -PathType Leaf
            } | Select-Object -Unique)
            if ($paths.Count -eq 0) {
                throw '找不到客户端。先运行 $env:WORKBUDDY_EXE="D:\实际路径\WorkBuddy.exe"，再重新运行整段代码'
            }
            $encoded = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($js))
            $payload = $tokens | ConvertTo-Json -Depth 10 -Compress
            $success = $false
            $errors = @()
            foreach ($exe in $paths) {
                $process = New-Object System.Diagnostics.Process
                try {
                    $info = New-Object System.Diagnostics.ProcessStartInfo
                    $info.FileName = $exe
                    $info.Arguments = '-e "eval(Buffer.from(''' + $encoded + ''',''base64'').toString(''utf8''))"'
                    $info.UseShellExecute = $false
                    $info.CreateNoWindow = $true
                    $info.RedirectStandardInput = $true
                    $info.RedirectStandardOutput = $true
                    $info.RedirectStandardError = $true
                    $info.EnvironmentVariables["ELECTRON_RUN_AS_NODE"] = "1"
                    $process.StartInfo = $info
                    [void]$process.Start()
                    $outTask = $process.StandardOutput.ReadToEndAsync()
                    $errTask = $process.StandardError.ReadToEndAsync()
                    $process.StandardInput.Write($payload)
                    $process.StandardInput.Close()
                    if (-not $process.WaitForExit(20000)) {
                        $process.Kill()
                        $errors += "TIMEOUT"
                        continue
                    }
                    $reply = $outTask.GetAwaiter().GetResult() | ConvertFrom-Json
                    [void]$errTask.GetAwaiter().GetResult()
                    if ($reply.ok) {
                        $tokens = @{
                            accessToken = $reply.result.accessToken
                            refreshToken = $reply.result.refreshToken
                        }
                        $success = $true
                        break
                    }
                    $errors += [string]$reply.error
                } catch {
                    $errors += "RUNTIME_UNAVAILABLE"
                } finally {
                    $process.Dispose()
                }
            }
            if (-not $success) { throw ("解密失败：" + ($errors -join ", ")) }
        }

        foreach ($name in @("accessToken", "refreshToken")) {
            $v = $tokens[$name]
            if ($v -isnot [string]) { throw "$name 类型异常" }
            $v = $v.Trim()
            for ($i = 0; $i -lt 2; $i++) {
                try {
                    $decoded = ConvertFrom-Json -InputObject $v -ErrorAction Stop
                    if ($decoded -isnot [string]) { break }
                    $v = $decoded.Trim()
                } catch { break }
            }
            if (-not $v -or $v -cnotmatch '^[A-Za-z0-9._~+/-]+=*$') {
                throw "$name 为空或格式异常"
            }
            $tokens[$name] = $v
        }

        $result = [ordered]@{}
        $result[$phone] = [ordered]@{
            refresh_token = $tokens["refreshToken"]
            access_token = $tokens["accessToken"]
        }
        $text = $result | ConvertTo-Json -Depth 5
        Write-Output $text
        try {
            Set-Clipboard -Value $text -ErrorAction Stop
            Write-Host "JSON 已复制到剪贴板，可以直接粘贴。" -ForegroundColor Green
        } catch {
            Write-Host "自动复制失败，请手动复制上面的输出。" -ForegroundColor Yellow
        }
    } catch {
        Write-Host ("提取失败：" + $_.Exception.Message) -ForegroundColor Red
    }
}
```

</details>

JSON 输出示例：

```json
{
  "你的手机号": {
    "refresh_token": "你的 RT",
    "access_token": "你的 AT"
  }
}
```

> 编辑多账号文件时，只添加或替换对应手机号节点，保留其他账号。`updated` 由签到脚本刷新成功后维护。
>
> 找不到认证文件时，请先确认桌面端已登录。`KEY_MISMATCH` 表示客户端与凭据不匹配；`RUNTIME_UNAVAILABLE` 或 `DECRYPT_FAILED` 时需检查客户端路径、版本及格式支持。反馈错误时不要公开真实 Token。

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
Name: WORKBUDDY_REFRESH_TOKEN
Secret: 手机号:AT:RT
```

运行第 2 步“首次配置”中的 macOS 或 Windows 命令，复制输出的完整一行；多个账号每行一个：

```text
手机号1:AT1:RT1
手机号2:AT2:RT2
```

第 2 步“后续维护”输出的 JSON 用于编辑 `wb_refresh_tokens.json`，与首次配置命令相互独立，不需要改动 `daily.py`。

需要微信通知时，可以再添加一个可选 Secret：

```text
Name: PUSHPLUS_TOKEN
Secret: 你的 PushPlus Token
```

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

打开仓库的 `Actions` 页面：

```text
Daily
→ Run workflow
→ Run workflow
```

看到绿色对勾就说明部署成功 🎉

之后它会按照设定时间自动运行，你不需要重复添加 Token，也不需要保持电脑开机。

## 🔄 Token 为什么不用天天换

第一次运行时，工作流会从 `WORKBUDDY_REFRESH_TOKEN` 读取账号信息。

运行成功后，它会：

```text
读取初始 Token
→ 自动刷新
→ 生成 wb_refresh_tokens.json
→ 保存最新 Token
→ 下次继续使用
```

所以正常情况下环境变量只需要配置一次。首次成功运行后，工作流会优先读取私有仓库中的 `wb_refresh_tokens.json`，并持续更新它。

### 后续添加或更换账号：直接生成 JSON

完成首次环境变量配置并成功运行后，后续不需要再修改 `WORKBUDDY_REFRESH_TOKEN`。登录需要添加或更新的 WorkBuddy 桌面账号，重新运行第 2 步对应的 macOS 或 Windows 命令；终端会直接输出可复制的完整 JSON。

从终端输出开头的 `{` 到结尾的 `}` 全部复制，然后在私有仓库中编辑 `wb_refresh_tokens.json`。

单账号模板：

```json
{
  "手机号1": {
    "refresh_token": "RT1",
    "access_token": "AT1"
  }
}
```

多账号模板：

```json
{
  "手机号1": {
    "refresh_token": "RT1",
    "access_token": "AT1"
  },
  "手机号2": {
    "refresh_token": "RT2",
    "access_token": "AT2"
  }
}
```

> [!IMPORTANT]
> 多个账号必须写在同一个 JSON 最外层对象中。除最后一个账号外，每个账号结束的 `}` 后都要加英文逗号 `,`。不要把两个带外层 `{}` 的完整 JSON 直接首尾拼接。

添加新账号时保留原有节点并插入新节点；更新同一账号时，只替换对应手机号节点。提交后手动运行一次 `Daily` 验证，日志应显示正确的账号数量。

可参考仓库中的 [`wb_refresh_tokens.example.jsonc`](wb_refresh_tokens.example.jsonc)。它带有说明注释，仅供阅读；实际运行的 `wb_refresh_tokens.json` 必须保持标准 JSON，不能包含 `//` 或 `#` 注释。

## 📁 仓库里有什么

```text
.github/workflows/daily.yml  GitHub Actions 工作流
daily.py                     主程序
requirements.txt             Python 依赖
wb_refresh_tokens.example.jsonc  多账号填写示例（带注释，不参与运行）
LICENSE                      开源许可证
```

## 🔐 请认真看这几条

- 从模板创建的运行仓库必须保持 `Private`
- 不要公开手机号、AT、RT 或 `wb_refresh_tokens.json`
- 真实 Token 只能放在私有仓库的 `wb_refresh_tokens.json`，不要写进 README、脚本或工作流文件
- 不要让多个仓库同时运行同一个账号，否则 Token 可能互相覆盖
- 更换仓库前，先停用旧仓库的 Actions

## ❓ 常见问题

<details>
<summary><strong>为什么有些桌面任务没有执行？</strong></summary>

GitHub Actions 使用 Linux，工作流还会加上 `--no-desktop`。`RichMeow_Chat`（桌面端对话）和 `skill_1`（尝鲜热门技能）会跳过，云端任务和互动玩法仍会运行。

`workstation_expert`（工作台搭建师）不看这个开关。账号上若还有这项未完成任务，云端没有 Windows 客户端，该账号本轮会在这一步失败。

</details>

<details>
<summary><strong>夜猫子为什么有的场次没做？</strong></summary>

脚本只在运行机器的本地时间 23:00 至次日 08:00 前发起夜猫子对话。GitHub Actions 默认时区是 UTC，北京时间 23:30 那场在 Runner 上是 15:30，会按窗口外跳过。三场定时分别会不会尝试，见上面的「运行边界」。

</details>

<details>
<summary><strong>日志里出现未覆盖的新任务怎么办？</strong></summary>

这是提示，不是失败。脚本不会为不认识的任务编一种做法。公众号扫码、真实捐款需要自己处理；把任务码留在 issue 里即可，不要附上 Token。

</details>

<details>
<summary><strong>为什么提示找不到认证文件？</strong></summary>

请先登录 WorkBuddy 桌面端并进入主界面，然后重新运行获取 Token 的命令。

</details>

<details>
<summary><strong>以后还需要重新添加 Token 吗？</strong></summary>

通常不需要。工作流会自动刷新并保存最新 Token；只有认证彻底失效时才需要重新获取。

</details>

## 📄 许可证

本项目采用 [MIT License](LICENSE)。

如果这个项目帮你省下了一点时间，欢迎点个 ⭐。
