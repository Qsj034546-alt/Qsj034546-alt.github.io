import json, os, subprocess, urllib.request, urllib.parse, urllib.error

CID = "a0c62eaa-f75a-4ab6-8bfb-b7050157004d"
SECRET = os.environ["TESLA_CLIENT_SECRET"]
code = open("auth_code.txt").read().strip()
result = []

def finish(ok):
    open("result.txt", "w").write("\n".join(result))
    subprocess.run(["git", "config", "user.email", "jarvis@local"])
    subprocess.run(["git", "config", "user.name", "jarvis"])
    subprocess.run(["git", "add", "-A"])
    subprocess.run(["git", "commit", "-m", "Exchange result"])
    subprocess.run(["git", "push"])
    raise SystemExit(0 if ok else 1)

# Register partner account first
pbody = urllib.parse.urlencode({
    "grant_type": "client_credentials", "client_id": CID,
    "client_secret": SECRET,
    "scope": "openid vehicle_device_data vehicle_location vehicle_cmds vehicle_charging_cmds",
    "audience": "https://fleet-api.prd.cn.vn.cloud.tesla.cn"}).encode()
preq = urllib.request.Request("https://auth.tesla.cn/oauth2/v3/token", data=pbody,
    headers={"Content-Type": "application/x-www-form-urlencoded"})
try:
    ptok = json.loads(urllib.request.urlopen(preq, timeout=30).read())["access_token"]
    rreq = urllib.request.Request(
        "https://fleet-api.prd.cn.vn.cloud.tesla.cn/api/1/partner_accounts",
        method="POST", data=json.dumps({"domain": "qsj034546-alt.github.io"}).encode(),
        headers={"Authorization": "Bearer " + ptok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(rreq, timeout=30) as resp:
            result.append(f"register {resp.status} {resp.read().decode()[:200]}")
    except urllib.error.HTTPError as e:
        result.append(f"register {e.code} {e.read().decode()[:200]}")
except Exception as e:
    result.append(f"partner token FAIL {e}")

body = urllib.parse.urlencode({
    "grant_type": "authorization_code",
    "client_id": CID,
    "client_secret": SECRET,
    "code": code,
    "redirect_uri": "https://qsj034546-alt.github.io/callback.html",
    "audience": "https://fleet-api.prd.cn.vn.cloud.tesla.cn",
}).encode()
req = urllib.request.Request(
    "https://auth.tesla.cn/oauth2/v3/token", data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"})
try:
    data = json.loads(urllib.request.urlopen(req, timeout=30).read())
    result.append("exchange OK keys: " + ",".join(data.keys()))
except urllib.error.HTTPError as e:
    result.append(f"exchange FAIL {e.code} {e.read().decode()[:300]}")
    finish(False)

open("/tmp/tokens.json", "w").write(json.dumps(data))
subprocess.run(["openssl", "rand", "-out", "/tmp/key.bin", "32"], check=True)
r1 = subprocess.run(
    ["openssl", "enc", "-aes-256-cbc", "-salt", "-pbkdf2",
     "-in", "/tmp/tokens.json", "-out", "tokens.enc", "-pass", "file:/tmp/key.bin"],
    capture_output=True, text=True)
r2 = subprocess.run(
    ["openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", "rsa-public.pem",
     "-pkeyopt", "rsa_padding_mode:oaep", "-in", "/tmp/key.bin", "-out", "key.enc"],
    capture_output=True, text=True)
result.append(f"encrypt rc={r1.returncode}/{r2.returncode} {r1.stderr[:100]} {r2.stderr[:100]}")
finish(r1.returncode == 0 and r2.returncode == 0)
