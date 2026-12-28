import json, os, subprocess, urllib.request, urllib.parse, urllib.error

CID = "a0c62eaa-f75a-4ab6-8bfb-b7050157004d"
SECRET = os.environ["TESLA_CLIENT_SECRET"]
code = open("auth_code.txt").read().strip()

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
except urllib.error.HTTPError as e:
    print("exchange FAIL", e.code, e.read().decode()[:300])
    raise SystemExit(1)
print("exchange OK, keys:", list(data.keys()))

# Encrypt tokens with Jarvis public key (EC P-256) via openssl CMS
open("/tmp/tokens.json", "w").write(json.dumps(data))
subprocess.run(
    ["openssl", "cms", "-encrypt", "-binary", "-aes-256-cbc",
     "-in", "/tmp/tokens.json", "-outform", "DER", "-out", "tokens.enc",
     "public-key.pem"],
    check=True)
print("tokens encrypted")

subprocess.run(["git", "config", "user.email", "jarvis@local"], check=True)
subprocess.run(["git", "config", "user.name", "jarvis"], check=True)
subprocess.run(["git", "add", "tokens.enc"], check=True)
subprocess.run(["git", "commit", "-m", "Store encrypted Tesla tokens"], check=True)
subprocess.run(["git", "push"], check=True)
print("tokens committed")
