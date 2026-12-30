#!/usr/bin/env python3
"""rmnews relay: fetches the app's own news sources for a tablet whose network can't reach them.

GET  <PREFIX>/<token>/<host>/<path>?<query>  ->  https://<host>/<path>?<query>
POST the same way, but only to the translation service.

For the owner of the token only, and only for the sites below (redirects included).
It passes on nothing about the reader and keeps no log. Runs on localhost behind nginx
(see README.md). Python 3.8+, standard library only.
"""
import hmac
import http.client
import os
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Each name covers its subdomains. Keep in step with RELAYED in app/ui/News.js.
SITES = ("bbc.co.uk", "bbc.com", "bbci.co.uk", "bbcimg.co.uk", "theguardian.com", "guim.co.uk",
         "npr.org", "npr.brightspotcdn.com", "aljazeera.com", "dw.com", "nytimes.com", "nyt.com",
         "translate.googleapis.com")
POST_HOST = "translate.googleapis.com"
TYPES = ("text/", "image/", "application/json", "application/xml", "application/rss+xml",
         "application/rdf+xml", "application/atom+xml", "application/xhtml+xml")
MAX_BODY = 12 * 1024 * 1024
MAX_POST = 64 * 1024
MAX_ACTIVE = 16             # upstream fetches at once; the tablet makes 4
AGENT = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) "
         "Version/18.0 Safari/605.1.15")
PLAIN = "text/plain; charset=utf-8"

PREFIX = os.environ.get("PREFIX", "/lightread/rm")
TOKEN = os.environ.get("TOKEN", "")
ROUTE = re.compile(re.escape(PREFIX) + r"/([A-Za-z0-9_-]+)/([a-z0-9.-]+)(/[\x21-\x7e]*)")


def allowed(url):
    p = urllib.parse.urlsplit(url)
    try:
        port = p.port
    except ValueError:
        return False
    host = p.hostname or ""
    return (p.scheme == "https" and port in (None, 443) and "@" not in p.netloc
            and any(host == s or host.endswith("." + s) for s in SITES))


class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if newurl.startswith("http://"):
            newurl = "https://" + newurl[7:]
        if not allowed(newurl):
            raise urllib.error.HTTPError(req.full_url, 502, "redirect refused", headers, None)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), Redirects())
active = threading.BoundedSemaphore(MAX_ACTIVE)


def fetch(url, data, data_type):
    headers = {"User-Agent": AGENT, "Accept": "*/*", "Accept-Language": "en,zh;q=0.8"}
    if data is not None:
        headers["Content-Type"] = data_type
    try:
        with opener.open(urllib.request.Request(url, data=data, headers=headers), timeout=20) as r:
            ctype = r.headers.get("Content-Type", "application/octet-stream")
            if not ctype.lower().startswith(TYPES):
                return 415, PLAIN, b""
            body = r.read(MAX_BODY + 1)
            return (413, PLAIN, b"") if len(body) > MAX_BODY else (200, ctype, body)
    except urllib.error.HTTPError as e:
        return (e.code if 400 <= e.code < 600 else 502), PLAIN, b""
    except (OSError, http.client.HTTPException, ValueError):
        return 502, PLAIN, b""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version, sys_version = "relay", ""
    timeout = 30

    def log_message(self, *args):
        pass                # no access log

    def reply(self, status, ctype=PLAIN, body=b""):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def target(self):
        m = ROUTE.fullmatch(self.path)
        if not m or not TOKEN or not hmac.compare_digest(m[1], TOKEN):
            return None, None
        url = "https://" + m[2] + m[3]
        return (m[2], url) if allowed(url) else (None, None)

    def relay(self, url, data=None, data_type=None):
        if not active.acquire(timeout=15):
            return self.reply(503)
        try:
            answer = fetch(url, data, data_type)
        finally:
            active.release()
        self.reply(*answer)

    def do_GET(self):
        host, url = self.target()
        if not url:
            return self.reply(404)
        self.relay(url)

    def do_POST(self):
        host, url = self.target()
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            length = -1
        if host != POST_HOST or not 0 <= length <= MAX_POST:
            self.close_connection = True        # the body stays unread
            return self.reply(404 if host != POST_HOST else 413)
        self.relay(url, self.rfile.read(length),
                   self.headers.get("Content-Type", "application/x-www-form-urlencoded"))


class Server(ThreadingHTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    if len(TOKEN) < 24:
        raise SystemExit("TOKEN is missing or too short")
    Server(("127.0.0.1", int(os.environ.get("PORT", "8788"))), Handler).serve_forever()
