"""Public HTTPS OAuth redirect relay. Never stores tokens, secrets or authorization codes."""
import os, re
from html import escape
from urllib.parse import urlencode
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse

app=FastAPI(title="MediaDesk Public",docs_url=None,redoc_url=None,openapi_url=None)
OWNER=os.environ.get("MEDIADESK_OWNER","").strip()
EMAIL=os.environ.get("MEDIADESK_CONTACT","").strip()
LOCAL="http://localhost:8000/oauth/callback"
STATE=re.compile(r"^[A-Za-z0-9_-]{43}$")
if not OWNER or not re.fullmatch(r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+",EMAIL):
    raise RuntimeError("Set MEDIADESK_OWNER and MEDIADESK_CONTACT before deploying.")
name=escape(OWNER);email=escape(EMAIL)
CSS="""*{box-sizing:border-box}body{font:16px/1.65 system-ui,-apple-system,sans-serif;background:#f5f6fa;color:#242941;margin:0}header{background:#fff;border-bottom:1px solid #e2e5ec;padding:20px max(24px,calc((100% - 930px)/2));display:flex;gap:24px;align-items:center;flex-wrap:wrap}header strong{font-size:21px;color:#4437ce}nav{display:flex;gap:18px;flex-wrap:wrap}a{color:#4338ca;text-decoration:none}a:hover{text-decoration:underline}main{max-width:930px;margin:48px auto;padding:0 24px}h1{font-size:clamp(30px,5vw,48px);line-height:1.15;letter-spacing:-1.3px;margin:0 0 18px}h2{margin-top:28px;font-size:21px}p,li{max-width:75ch}section{background:white;border:1px solid #e2e5ec;padding:clamp(22px,4vw,42px);border-radius:16px;margin-bottom:16px}.features{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.features article{background:#f5f5fd;border:1px solid #eeedf9;padding:20px;border-radius:12px}.badge{display:inline-block;background:#eceafb;color:#4437ce;padding:4px 12px;border-radius:30px;font-size:13px;margin-bottom:12px}footer{max-width:930px;margin:24px auto;padding:0 24px;color:#62697a;font-size:14px}.small{color:#62697a;font-size:14px}code{overflow-wrap:anywhere}"""
@app.middleware("http")
async def secure(request:Request, call_next):
    response=await call_next(request)
    response.headers["Cache-Control"]="no-store"
    response.headers["Referrer-Policy"]="no-referrer"
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Content-Security-Policy"]="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    response.headers["Strict-Transport-Security"]="max-age=31536000"
    return response

def page(title,body):
    return HTMLResponse(f"""<!doctype html><html lang="en"><head><meta name="facebook-domain-verification" content="4b6rfyn7iemhbyb67dczp6gq7zhn6s" /><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · MediaDesk</title><style>{CSS}</style></head><body><header><strong><a href="/">MediaDesk</a></strong><nav><a href="/privacy">Privacy</a><a href="/data-deletion">Data deletion</a><a href="/support">Support</a></nav></header><main>{body}</main><footer>MediaDesk · Independent local advertising workspace · Operated by {name}</footer></body></html>""")

@app.get("/")
def home():
    return page("Local advertising workspace",f"""<section><span class="badge">Local desktop workspace</span><h1>Manage authorized Meta advertising accounts in one place.</h1><p>MediaDesk runs on your Mac or Windows computer. Connect a Facebook profile using Meta’s authorization screen, select the ad accounts you are allowed to manage, view performance and prepare paused campaigns.</p><div class="features"><article><b>Account management</b><p>View connected accounts and campaign performance.</p></article><article><b>Campaign preparation</b><p>Review a dry run and create paused advertising objects.</p></article><article><b>Local data</b><p>Credentials, campaign data and assets are stored on the local computer.</p></article></div><h2>Business information</h2>
<p><strong>Product name:</strong> MediaDesk</p>
<p><strong>Business operator:</strong> {name}</p>
<p><strong>Contact email:</strong> <a href="mailto:{email}">{email}</a></p><p class="small">This public site provides documentation and the authorization return endpoint. It is not an online Ads Manager and does not accept Facebook passwords. MediaDesk is not affiliated with or endorsed by Meta.</p><p><a href="/support">Contact support</a> · <a href="/privacy">Privacy policy</a></p></section>""")

@app.get("/privacy")
def privacy():
    return page("Privacy policy",f"""<section><h1>Privacy policy</h1><p>Effective: December 29, 2026. Operator: {name}. Contact: <a href="mailto:{email}">{email}</a>.</p>
    <h2>Scope and purpose</h2><p>MediaDesk is a local application for authorized Meta advertising account management. It uses the official Meta authorization and Marketing API to connect accounts, read campaign performance and perform user-authorized advertising changes.</p>
    <h2>Information processed</h2><ul><li>Meta profile identifier and name; granted permissions; account identifiers, names, currencies, status and time zones.</li><li>Authorization tokens and app credentials, campaign and ad objects, performance reports, local operation histories, creative files and local team accounts.</li><li>The HTTPS return endpoint receives a short-lived authorization code and state (or a denial indication), IP and ordinary request metadata from the browser. Its application code forwards the necessary parameters to MediaDesk on the same computer without creating a database or intentionally retaining authorization codes. The hosting provider may process request and security metadata; exact logging and retention depend on host configuration.</li><li>Optional integrations may use user-configured Telegram and tracker services (Binom/Keitaro); data sent to them is governed by their own services and the operator's chosen settings.</li></ul>
    <h2>Storage and access</h2><p>The local workstation stores OAuth credentials encrypted in a local database with a corresponding local key. Local administrators control access and backups. The public relay does not receive the App Secret or exchange codes for access tokens. The local application exchanges the code directly with Meta and uses tokens only for the granted functionality. Local account holders and authorized administrators may access their permitted workspace data.</p>
    <h2>Sharing and retention</h2><p>Data is exchanged with Meta for the requested advertising operations and with configured integrations when those features are used. Local data remains on the workstation until removed or the workspace is reset; backup copies may persist separately. The relay does not intentionally store advertising data or access tokens. We do not sell Meta user data. Contact the operator about access, correction or deletion.</p>
    <h2>Choices and deletion</h2><p>Disconnect within MediaDesk and revoke the app’s access in Facebook settings. Disconnecting does not delete saved reports, backups or campaigns on Meta. For deletion of local information and further assistance, see <a href="/data-deletion">Data deletion</a>.</p>
    <h2>Contact</h2><p>Questions, requests and privacy concerns: <a href="mailto:{email}">{email}</a>.</p></section>""")

@app.get("/data-deletion")
def deletion():
    return page("Data deletion",f"""<section><h1>Data deletion instructions</h1><h2>Disconnect Meta</h2><ol><li>In the local MediaDesk application, open Accounts and disconnect the relevant Facebook profile or ad account.</li><li>In Facebook settings, open Apps and Websites or Business Integrations and remove MediaDesk where applicable. This revokes its Meta access.</li></ol><h2>Remove stored local records</h2><p>Disconnecting removes local credentials when no connected accounts remain for the profile, but saved reports, operation history and backups may still contain data. Ask your local workspace administrator to remove the relevant records and backups. A full local workspace reset is available: stop MediaDesk, back up unrelated data if appropriate, then remove the configured data directory and any legacy Meta tokens/account identifiers from the local .env file. Remove relevant backups too. This permanently removes the workspace database, assets and team settings; restart to create a new workspace.</p><p>Neither local deletion nor disconnecting automatically deletes campaigns or other objects from Meta.</p><h2>Request assistance</h2><p>Send a request to <a href="mailto:{email}">{email}</a> with the subject “MediaDesk data deletion” and identify the relevant account without supplying your password, token or App Secret. We will verify the request and coordinate with the local workspace administrator. The public site cannot directly access or erase files on your computer.</p></section>""")

@app.get("/support")
def support():
    return page("Support",f"""<section><h1>Support</h1><p>MediaDesk is installed locally on macOS and Windows. The public site does not expose the local application or its accounts.</p><p>For installation, authorization or data requests, contact <a href="mailto:{email}">{email}</a>. Never send credentials or authorization links.</p><p>Operator: {name}.</p></section>""")

@app.get("/healthz")
def health():return PlainTextResponse("ok")

@app.get("/oauth/callback")
def callback(request:Request):
    q=request.query_params
    # Reject duplicate parameters, invalid state, missing data and oversized inputs.
    state=q.get("state","");code=q.get("code","");error=q.get("error","")
    if (len(request.url.query)>10000 or len(q.getlist("state"))!=1 or
        len(q.getlist("code"))>1 or len(q.getlist("error"))>1 or
        not STATE.fullmatch(state) or len(code)>4096 or
        any(ord(ch)<32 or ord(ch)==127 for ch in code) or
        bool(code)==bool(error)):
        return page("Authorization not completed","<section><h1>Authorization not completed</h1><p>Return to the local MediaDesk app and generate a new authorization link. Do not share this URL.</p></section>")
    # Allowlist exactly these fields and one fixed loopback destination. No open redirect.
    params={"state":state,**({"code":code} if code else {"error":"access_denied"})}
    return RedirectResponse(LOCAL+"?"+urlencode(params),status_code=303)
