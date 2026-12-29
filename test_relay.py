import os, unittest
from urllib.parse import urlsplit,parse_qs
from fastapi.testclient import TestClient
os.environ["MEDIADESK_OWNER"]="Test Operator";os.environ["MEDIADESK_CONTACT"]="test@example.com"
from relay import app
class RelayTest(unittest.TestCase):
    def setUp(self):self.c=TestClient(app,base_url="https://relay.example");self.state="a"*43
    def test_pages(self):
        for path in ("/","/privacy","/data-deletion","/support","/healthz"):
            r=self.c.get(path);self.assertEqual(r.status_code,200);self.assertEqual(r.headers["cache-control"],"no-store")
    def test_fixed_target(self):
        r=self.c.get("/oauth/callback",params={"state":self.state,"code":"a&b","redirect_uri":"https://evil.example","foo":"bar"},follow_redirects=False)
        self.assertEqual(r.status_code,303);u=urlsplit(r.headers["location"])
        self.assertEqual((u.scheme,u.netloc,u.path),("http","localhost:8000","/oauth/callback"))
        self.assertEqual(parse_qs(u.query),{"state":[self.state],"code":["a&b"]})
        self.assertEqual(r.headers["referrer-policy"],"no-referrer")
    def test_denial(self):
        r=self.c.get("/oauth/callback",params={"state":self.state,"error":"access_denied","error_description":"private"},follow_redirects=False)
        self.assertEqual(r.status_code,303);self.assertNotIn("private",r.headers["location"])
    def test_bad_callback(self):
        for params in ({"state":"bad","code":"xx"},{"state":self.state},{"state":self.state,"code":"xx","error":"x"}):
            r=self.c.get("/oauth/callback",params=params,follow_redirects=False);self.assertEqual(r.status_code,200);self.assertNotIn("location",r.headers)
        r=self.c.get("/oauth/callback?state="+self.state+"&state="+self.state+"&code=abc",follow_redirects=False);self.assertEqual(r.status_code,200)
