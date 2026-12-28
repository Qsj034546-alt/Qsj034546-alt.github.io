import json, os, urllib.request, urllib.parse, urllib.error

CID = "a0c62eaa-f75a-4ab6-8bfb-b7050157004d"
SECRET = os.environ["TESLA_CLIENT_SECRET"]
API = "https://fleet-api.prd.cn.vn.cloud.tesla.cn"

body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": CID,
    "client_secret": SECRET,
    "scope": "openid vehicle_device_data vehicle_location vehicle_cmds vehicle_charging_cmds",
    "audience": API,
}).encode()
req = urllib.request.Request(
    "https://auth.tesla.cn/oauth2/v3/token", data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"})
try:
    tok = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]
    print("partner token OK")
except Exception as e:
    print("partner token FAIL", e)
    raise SystemExit(1)

def api(method, path, data=None):
    r = urllib.request.Request(
        API + path, method=method,
        data=json.dumps(data).encode() if data else None,
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, resp.read().decode()[:500]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:500]

print("register:", api("POST", "/api/1/partner_accounts", {"domain": "qsj034546-alt.github.io"}))
print("verify:", api("GET", "/api/1/partner_accounts/public_key?domain=qsj034546-alt.github.io"))
