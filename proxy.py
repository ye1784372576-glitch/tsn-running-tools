# -*- coding: utf-8 -*-
"""HTTP 明文抓包代理（服务端是纯 HTTP，不需要证书）

手机把 a.sxstczx.com 的请求指到这里，我们记录完整请求/响应后转发给真实服务器。
"""
import http.server
import json
import os
import socketserver
import sys
import time
import urllib.parse
import urllib.request

UPSTREAM = "http://a.sxstczx.com"
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxy_logs")
os.makedirs(LOG_DIR, exist_ok=True)


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def _handle(self, method):
        ts = time.strftime("%H%M%S")
        path = self.path
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""

        target = UPSTREAM + path
        headers = {k: v for k, v in self.headers.items()
                   if k.lower() not in ("host", "connection", "accept-encoding", "content-length")}

        record = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "method": method,
            "path": path,
            "headers": dict(self.headers.items()),
            "body_raw": body.decode("utf-8", "replace")[:20000],
        }

        try:
            if body:
                headers["Content-Length"] = str(len(body))
                req = urllib.request.Request(target, data=body, headers=headers, method=method)
            else:
                req = urllib.request.Request(target, headers=headers, method=method)
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = resp.status
                rbody = resp.read()
                rheaders = dict(resp.headers.items())
        except Exception as e:
            status = 502
            rbody = json.dumps({"proxy_error": str(e)}).encode()
            rheaders = {"Content-Type": "application/json"}

        record["status"] = status
        record["resp_raw"] = rbody.decode("utf-8", "replace")[:20000]

        # 只记录与跑步相关的，其他路径也记但简略
        key = path.split("?")[0].replace("/", "_")[:60]
        fn = os.path.join(LOG_DIR, "%s_%s.json" % (ts, key))
        try:
            with open(fn, "w", encoding="utf-8") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

        print("[%s] %s %s -> %d  (%d bytes)" % (ts, method, path.split("?")[0][:70], status, len(rbody)), flush=True)

        self.send_response(status)
        for k, v in rheaders.items():
            if k.lower() in ("transfer-encoding", "connection", "content-length"):
                continue
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(rbody)))
        self.end_headers()
        self.wfile.write(rbody)

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")

    def do_PUT(self):
        self._handle("PUT")


class Threaded(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8888
    print("抓包代理启动: 0.0.0.0:%d -> %s" % (port, UPSTREAM), flush=True)
    print("日志目录: %s" % LOG_DIR, flush=True)
    Threaded(("0.0.0.0", port), Handler).serve_forever()