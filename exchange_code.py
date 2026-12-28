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
r = subprocess.run(
    ["openssl", "cms", "-encrypt", "-binary", "-aes-256-cbc",
     "-in", "/tmp/tokens.json", "-outform", "DER", "-out", "tokens.enc",
     "public-key.pem"], capture_output=True, text=True)
result.append(f"encrypt rc={r.returncode} {r.stderr[:200]}")
finish(r.returncode == 0)
