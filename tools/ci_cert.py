#!/usr/bin/env python3
"""在 CI 里用 ASC API 造一张分发证书 + 描述文件，直接导入 keychain。

为什么不用 p12：
  本地 keys/certs/dist_latest.p12 的密码不在这台机器上，
  而重设密码需要原始口令；索性每次 CI 现场生成一张新证书。
  苹果允许同一账号有 2 张 Apple Distribution 证书（当前已有 2 张，
  所以这里会先删掉一张到期的或最旧的，再建新的）。

用法：python3 tools/ci_cert.py --team M9J47QVZX7 --bundle top.webchangming.growth
输出：cert.p12（password 为空）/ profiles/*.mobileprovision
依赖：cryptography（GH Actions 的 macos runner 自带）
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

ASC = "https://api.appstoreconnect.apple.com"


# ---------------------------------------------------------------- JWT
def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def der_to_raw(sig: bytes) -> bytes:
    i = 2 if sig[1] < 0x80 else 2 + (sig[1] & 0x3F)
    rlen = sig[i + 1]
    r = sig[i + 2:i + 2 + rlen]
    j = i + 2 + rlen
    slen = sig[j + 1]
    s = sig[j + 2:j + 2 + slen]
    return r.lstrip(b"\x00").rjust(32, b"\x00") + s.lstrip(b"\x00").rjust(32, b"\x00")


def token(key_id: str, issuer: str, key_pem: str) -> str:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    key = serialization.load_pem_private_key(key_pem.encode(), password=None)
    hdr = b64u(json.dumps({"alg": "ES256", "kid": key_id, "typ": "JWT"}).encode())
    now = int(time.time())
    pl = b64u(json.dumps({
        "iss": issuer, "iat": now, "exp": now + 900, "aud": "appstoreconnect-v1"
    }).encode())
    sig = key.sign(f"{hdr}.{pl}".encode(), ec.ECDSA(hashes.SHA256()))
    return f"{hdr}.{pl}.{b64u(der_to_raw(sig))}"


def call(method, path, body=None, ok=(200, 201, 204), tok=""):
    url = path if path.startswith("http") else ASC + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")


# ---------------------------------------------------------------- 主流程
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", default="M9J47QVZX7")
    ap.add_argument("--bundle", default="top.webchangming.growth")
    ap.add_argument("--bundle-name", default="Growth Math")
    ap.add_argument("--out", default=".")
    a = ap.parse_args()

    key_id = os.environ["ASC_KEY_ID"]
    issuer = os.environ["ASC_ISSUER_ID"]
    pem = os.environ["ASC_KEY_P8"]
    tok = token(key_id, issuer, pem)

    # 1) 清理已有的分发证书（苹果上限 2 张）
    code, d = call("GET", "/v1/certificates?limit=50&fields[certificates]=name,expirationDate,certificateType", tok=tok)
    dist = [x for x in d.get("data", []) if x["attributes"]["certificateType"] == "DISTRIBUTION"]
    print(f"existing distribution certs: {len(dist)}")
    if len(dist) >= 2:
        victim = sorted(dist, key=lambda x: x["attributes"]["expirationDate"])[0]
        print("revoking", victim["id"], victim["attributes"]["name"], victim["attributes"]["expirationDate"])
        c, _ = call("DELETE", f"/v1/certificates/{victim['id']}", tok=tok)
        print("revoke status", c)

    # 2) 生成私钥 + CSR
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    csr = (x509.CertificateSigningRequestBuilder()
           .subject_name(x509.Name([
               x509.NameAttribute(NameOID.COMMON_NAME, "Growth CI"),
               x509.NameAttribute(NameOID.COUNTRY_NAME, "CN"),
           ]))
           .sign(key, hashes.SHA256()))
    csr_b64 = base64.b64encode(csr.public_bytes(serialization.Encoding.DER)).decode()

    # 3) 提交给苹果签发
    body = {"data": {"type": "certificates", "attributes": {
        "certificateType": "DISTRIBUTION", "csrContent": csr_b64}}}
    code, d = call("POST", "/v1/certificates", body, tok=tok)
    if code != 201:
        print("cert create failed", code, json.dumps(d, ensure_ascii=False)[:500])
        return 1
    cert_id = d["data"]["id"]
    leaf = base64.b64decode(d["data"]["attributes"]["certificateContent"])
    print("new cert", cert_id)

    # 4) 拼 p12（叶子 + 私钥，口令置空）
    from cryptography.hazmat.primitives.serialization import pkcs12
    os.makedirs(a.out, exist_ok=True)
    leaf_obj = x509.load_der_x509_certificate(leaf)
    p12 = pkcs12.serialize_key_and_certificates(
        name=b"Growth CI", key=key, cert=leaf_obj, cas=None,
        encryption_algorithm=serialization.NoEncryption())
    p12_path = os.path.join(a.out, "ci_dist.p12")
    with open(p12_path, "wb") as f:
        f.write(p12)
    print("wrote", p12_path)

    # 5) 拿 Bundle ID
    code, d = call("GET", f"/v1/bundleIds?filter[identifier]={a.bundle}", tok=tok)
    if code != 200 or not d.get("data"):
        print("bundle id not found", code)
        return 1
    bid = d["data"][0]["id"]

    # 6) 描述文件（App Store 类型）
    # 同名描述文件会 409，先清掉旧的
    code, d = call("GET", "/v1/profiles?limit=50&fields[profiles]=name,profileType", tok=tok)
    for p in d.get("data", []):
        if p["attributes"]["name"] == "Growth CI AppStore":
            c, _ = call("DELETE", f"/v1/profiles/{p['id']}", tok=tok)
            print("deleted old profile", p["id"], c)
    body = {"data": {"type": "profiles", "attributes": {
        "name": "Growth CI AppStore", "profileType": "IOS_APP_STORE"},
        "relationships": {
            "bundleId": {"data": {"type": "bundleIds", "id": bid}},
            "certificates": {"data": [{"type": "certificates", "id": cert_id}]}}}}
    code, d = call("POST", "/v1/profiles", body, tok=tok)
    if code != 201:
        print("profile create failed", code, json.dumps(d, ensure_ascii=False)[:500])
        return 1
    os.makedirs(os.path.join(a.out, "profiles"), exist_ok=True)
    prof = os.path.join(a.out, "profiles", "Growth_AppStore.mobileprovision")
    with open(prof, "wb") as f:
        f.write(base64.b64decode(d["data"]["attributes"]["profileContent"]))
    print("wrote", prof)
    print("CERT_ID", cert_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())