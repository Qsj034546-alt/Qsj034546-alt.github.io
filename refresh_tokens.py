import json, os, subprocess, urllib.request, urllib.parse, urllib.error

CID = "a0c62eaa-f75a-4ab6-8bfb-b7050157004d"
SECRET = os.environ["TESLA_CLIENT_SECRET"]
result = []

def finish(ok):
    open("refresh_result.txt", "w").write("\n".join(result))
    subprocess.run(["git", "config", "user.email", "jarvis@local"])
    subprocess.run(["git", "config", "user.name", "jarvis"])
    subprocess.run(["git", "add", "-A"])
    subprocess.run(["git", "commit", "-m", "Refresh result"])
    subprocess.run(["git", "push"])
    raise SystemExit(0 if ok else 1)

# Decrypt refresh token with client secret as passphrase
try:
    subprocess.run(["bash", "-c", "tr -d "[:space:]" < refresh.enc.b64 | base64 -d > refresh.enc"], check=True)
except Exception as e:
    result.append(f"b64 decode FAIL {e}")
    finish(False)
r = subprocess.run(
    ["openssl", "enc", "-d", "-aes-256-cbc", "-salt", "-pbkdf2",
     "-in", "refresh.enc", "-out", "/tmp/refresh.txt", "-pass", "env:TESLA_CLIENT_SECRET"],
    capture_output=True, text=True)
if r.returncode != 0:
    result.append("decrypt refresh FAIL " + r.stderr[:200])
    finish(False)
refresh = open("/tmp/refresh.txt").read().strip()

body = urllib.parse.urlencode({
    "grant_type": "refresh_token",
    "client_id": CID,
    "client_secret": SECRET,
    "refresh_token": refresh,
    "scope": "openid offline_access vehicle_device_data vehicle_location vehicle_cmds vehicle_charging_cmds",
    "audience": "https://fleet-api.prd.cn.vn.cloud.tesla.cn",
}).encode()
req = urllib.request.Request(
    "https://auth.tesla.cn/oauth2/v3/token", data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"})
try:
    data = json.loads(urllib.request.urlopen(req, timeout=30).read())
    result.append("refresh OK keys: " + ",".join(data.keys()))
except urllib.error.HTTPError as e:
    result.append(f"refresh FAIL {e.code} {e.read().decode()[:300]}")
    finish(False)

# Encrypt new tokens for Jarvis (hybrid RSA/AES)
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
# Encrypt new refresh token for next refresh run
open("/tmp/refresh2.txt", "w").write(data["refresh_token"])
r3 = subprocess.run(
    ["openssl", "enc", "-aes-256-cbc", "-salt", "-pbkdf2",
     "-in", "/tmp/refresh2.txt", "-out", "refresh.enc", "-pass", "env:TESLA_CLIENT_SECRET"],
    capture_output=True, text=True)
subprocess.run(["bash", "-c", "base64 -w0 refresh.enc > refresh.enc.b64"], check=True)
result.append(f"encrypt rc={r1.returncode}/{r2.returncode}/{r3.returncode}")
finish(r1.returncode == 0 and r2.returncode == 0 and r3.returncode == 0)
