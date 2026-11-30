#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🍎 macOS 一键提取 WorkBuddy Token → 生成 wb_refresh_tokens.json

解决自动登录失败的根因：桌面端新版将 accessToken/refreshToken 以 $wbEncrypted
(suite 1) 格式加密存储，无法直接从 .info 文件里找到 eyJ 明文 token。
本脚本调用本机 WorkBuddy 客户端运行时解密（只读认证文件，不修改登录状态），
并把 手机号:RT 写入 wb_refresh_tokens.json，使 daily.py 离线也能自动续期。

用法：
    python3 macos_extract.py          # 提取并合并进 wb_refresh_tokens.json
依赖：
    本机已安装并登录 WorkBuddy.app；无需第三方库（仅标准库）。
"""
import json
import os
import plistlib
import subprocess
import sys
from pathlib import Path

AUTH_PATH = Path.home() / "Library/Application Support/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info"
STORE = Path(__file__).resolve().parent / "wb_refresh_tokens.json"

JS = r"""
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


def find_client():
    """定位 WorkBuddy 客户端可执行文件"""
    out = []
    for root in (Path("/Applications"), Path.home() / "Applications"):
        for bundle in root.glob("*.app"):
            if "workbuddy" not in bundle.name.lower():
                continue
            try:
                with (bundle / "Contents/Info.plist").open("rb") as f:
                    name = plistlib.load(f)["CFBundleExecutable"]
                exe = bundle / "Contents/MacOS" / name
                if Path(name).name == name and exe.is_file():
                    out.append(exe)
            except Exception:
                pass
    return out


def decrypt(values):
    exes = find_client()
    if not exes:
        sys.exit("❌ 未找到 WorkBuddy 客户端，请先安装并登录。")
    env = os.environ.copy()
    env["ELECTRON_RUN_AS_NODE"] = "1"
    errors = []
    for exe in exes:
        try:
            proc = subprocess.run([str(exe), "-e", JS], input=json.dumps(values),
                                  text=True, capture_output=True, env=env, timeout=20)
            result = json.loads(proc.stdout)
            if result.get("ok"):
                return result["result"]
            errors.append(result.get("error", "UNKNOWN"))
        except subprocess.TimeoutExpired:
            errors.append("TIMEOUT")
        except Exception:
            errors.append("RUNTIME_UNAVAILABLE")
    sys.exit("❌ 解密失败: " + ", ".join(errors))


def unwrap(v):
    """token 可能被 JSON 双重包装，逐层解掉"""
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


def main():
    try:
        data = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
    except Exception:
        sys.exit("❌ 无法读取认证文件，请先登录 WorkBuddy：%s" % AUTH_PATH)
    auth = data.get("auth") or {}
    values = {}
    for field in ("accessToken", "refreshToken"):
        top = data.get(field)
        values[field] = top if isinstance(top, str) and top else auth.get(field)
        if values[field] is None:
            sys.exit("❌ 认证文件缺少 %s，请先登录 WorkBuddy。" % field)

    dec = decrypt(values)
    at, rt = unwrap(dec.get("accessToken")), unwrap(dec.get("refreshToken"))
    if not rt.startswith("eyJ"):
        sys.exit("❌ refreshToken 解密结果异常。")

    # 从 AT 解出手机号（preferred_username）
    phone = ""
    try:
        import base64
        pay = at.split(".")[1]
        pay += "=" * (4 - len(pay) % 4)
        phone = json.loads(base64.urlsafe_b64decode(pay)).get("preferred_username", "")
    except Exception:
        pass
    if not phone:
        try:
            with open("/dev/tty", "w") as tty:
                tty.write("无法从 AT 解出手机号，请手动输入：")
                tty.flush()
            with open("/dev/tty", "r") as tty:
                phone = tty.readline().strip()
        except OSError:
            phone = "acct-1"

    store = {}
    if STORE.exists():
        try:
            store = json.loads(STORE.read_text(encoding="utf-8"))
        except Exception:
            store = {}
    store[phone] = {"refresh_token": rt, "access_token": at}
    STORE.write_text(json.dumps(store, ensure_ascii=False, indent=1), encoding="utf-8")
    print("✅ 已写入 %s（账号 %s，共 %d 个）" % (STORE.name, phone, len(store)))
    print("   之后运行 python3 daily.py 即可自动续期登录，无需再配置环境变量。")


if __name__ == "__main__":
    main()
