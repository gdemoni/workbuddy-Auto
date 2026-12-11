#!/usr/bin/env python3
"""CodeArts daily check-in using user-provisioned IAM access keys."""
import datetime as dt
import hashlib
import hmac
import http.client
import json
import os
import re
import sys
import time
from urllib.parse import quote, urlencode

HOST = "snap-access.cn-north-4.myhuaweicloud.com"
ALGORITHM = "SDK-HMAC-SHA256"


class CheckinError(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def signed_request(ak, sk, method, path, query=None, payload=None, now=None):
    query = query or {}
    canonical_query = urlencode(sorted(query.items()), quote_via=quote, safe="-_.~")
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8") if payload is not None else b""
    date = (now or dt.datetime.now(dt.timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    headers = {"host": HOST, "content-type": "application/json",
               "x-sdk-date": date, "agent-type": "PromptCenter"}
    names = ";".join(sorted(headers))
    canonical_headers = "".join(f"{k}:{headers[k].strip()}\n" for k in sorted(headers))
    canonical_uri = quote(path, safe="/-_.~")
    if not canonical_uri.endswith("/"):
        canonical_uri += "/"
    canonical = "\n".join((method, canonical_uri, canonical_query,
                            canonical_headers, names, sha256(body)))
    to_sign = "\n".join((ALGORITHM, date, sha256(canonical.encode())))
    signature = hmac.new(sk.encode(), to_sign.encode(), hashlib.sha256).hexdigest()
    headers["Authorization"] = f"{ALGORITHM} Access={ak}, SignedHeaders={names}, Signature={signature}"
    target = path + ("?" + canonical_query if canonical_query else "")
    return target, headers, body


def request(account, method, path, query=None, payload=None):
    target, headers, body = signed_request(account["ak"], account["sk"], method, path, query, payload)
    conn = http.client.HTTPSConnection(HOST, timeout=25)
    try:
        conn.request(method, target, body=body if method != "GET" else None, headers=headers)
        response = conn.getresponse()
        if response.status in (401, 403):
            raise CheckinError("鉴权或权限被拒绝，请检查 IAM 密钥及账号授权")
        if response.status != 200:
            raise CheckinError(f"HTTP {response.status}，停止本轮")
        raw = response.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise CheckinError("响应过大")
        doc = json.loads(raw)
    except (OSError, ValueError, http.client.HTTPException):
        raise CheckinError("网络或响应异常，停止本轮") from None
    finally:
        conn.close()
    if not isinstance(doc, dict):
        raise CheckinError("响应格式未知")
    if "code" in doc and str(doc["code"]) != "0":
        code = str(doc["code"])
        raise CheckinError("服务端业务拒绝：" + (code if re.fullmatch(r"[0-9]{1,12}", code) else "未知"))
    return doc


def activity(doc):
    data = doc.get("data", doc.get("Data", doc.get("result", doc)))
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise CheckinError("活动列表格式未知")
    candidates = []
    for item in items:
        if not isinstance(item, dict):
            continue
        extra = item.get("extra") or {}
        if item.get("type") == "USER_LOGIN" or (
            not item.get("type") and isinstance(extra, dict) and extra.get("triggerEvent") == "user.login"
        ):
            candidates.append(item)
    if len(candidates) != 1:
        raise CheckinError("找不到唯一每日签到活动，停止请求")
    item = candidates[0]
    cid = item.get("campaignId")
    if type(cid) is not int or cid <= 0:
        raise CheckinError("活动 ID 无效")
    if item.get("status") not in ("ELIGIBLE", "CLAIMED", "CONFIRMED"):
        raise CheckinError("活动状态未知或不可用")
    return item


def status(account):
    return activity(request(account, "GET", "/v1/ops/delivery", {"channel": "IDE"}))


def checkin(account, status_only=False):
    current = status(account)
    cid = current["campaignId"]
    state = current["status"]
    if state == "CONFIRMED":
        return "今日已签到"
    if status_only:
        return "待确认" if state == "CLAIMED" else (
            "可领取（仅查询）" if current.get("claimable") is True else "当前不可领取"
        )
    if state == "ELIGIBLE":
        if current.get("claimable") is not True:
            return "当前不可领取"
        request(account, "POST", "/v1/ops/claim", payload={
            "campaignId": cid, "idempotentKey": f"claim_{cid}_{int(time.time()*1000)}",
            "channel": "IDE"})
        current = status(account)
        if current["campaignId"] != cid:
            raise CheckinError("活动已变化，停止本轮")
        if current["status"] == "CONFIRMED":
            return "签到成功（服务端已确认）"
        if current["status"] != "CLAIMED":
            raise CheckinError("未确认领取状态，停止本轮")
    request(account, "POST", "/v1/ops/confirm", payload={"campaignId": cid})
    final = status(account)
    if final["campaignId"] != cid or final["status"] != "CONFIRMED":
        raise CheckinError("未确认签到成功")
    return "签到成功（服务端已确认）" if state == "ELIGIBLE" else "已完成确认"


def accounts_from_env():
    try:
        accounts = json.loads(os.environ.get("CODEARTS_ACCOUNTS", "[]"))
    except ValueError:
        raise CheckinError("CODEARTS_ACCOUNTS JSON 格式错误") from None
    if not isinstance(accounts, list) or not accounts:
        raise CheckinError("请配置非空 CODEARTS_ACCOUNTS JSON 数组")
    seen = set()
    for account in accounts:
        if not isinstance(account, dict):
            raise CheckinError("账号格式错误")
        for key in ("ak", "sk"):
            value = account.get(key)
            if not isinstance(value, str) or not value.strip() or not value.isascii() or any(c.isspace() for c in value):
                raise CheckinError("密钥字段无效：" + key)
        if account["ak"] in seen:
            raise CheckinError("发现重复 AK")
        seen.add(account["ak"])
    return accounts


def main():
    accounts = accounts_from_env()
    status_only = "--status" in sys.argv[1:] or os.environ.get("CODEARTS_STATUS_ONLY", "").lower() == "true"
    rows = []
    failed = 0
    for i, account in enumerate(accounts, 1):
        try:
            message = checkin(account, status_only)
        except CheckinError as exc:
            message = "失败：" + str(exc)
            failed += 1
        line = f"账号 {i}：{message}"
        print(line)
        rows.append(line)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("## 华为码道每日签到\n\n" + "\n".join("- " + row for row in rows) + "\n")
    return int(failed > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except CheckinError as exc:
        print(str(exc))
        sys.exit(1)
