# -*- coding: utf-8 -*-
"""Standalone Stdio MCP client for live CODESYS V3.5 Native MCP."""
import json
import os
import subprocess

DEFAULT_CLI_PATH = os.environ.get(
    "CODESYS_MCP_CLI",
    r"\\VBOXSVR\Repos_VM\codesys-plugin\bin\Release\CodesysMcpCli.exe",
)


def check_ok(res, label="mcp"):
    if isinstance(res, dict):
        if "_rpcError" in res:
            raise RuntimeError("%s RPC error: %s" % (label, json.dumps(res["_rpcError"], ensure_ascii=False)))
        if res.get("success") is False:
            raise RuntimeError("%s failed: %s" % (label, json.dumps(res, ensure_ascii=False)))
        raw = res.get("_rawText", "")
        if isinstance(raw, str) and raw.startswith("Error executing tool"):
            raise RuntimeError("%s tool error: %s" % (label, raw))
    return res


class CodesysMcpClient:
    def __init__(self, cli_path=DEFAULT_CLI_PATH, pipe=None):
        if pipe is None:
            pipe = os.environ.get("CODESYS_MCP_PIPE", "codesys_mcp_pipe")
        self.proc = subprocess.Popen(
            [cli_path, "--pipe", pipe],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._id = 0
        self.init_resp = self._rpc("initialize", {})

    def _rpc(self, method, params=None):
        self._id += 1
        req_id = self._id
        payload = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": method,
            "params": params or {},
        }
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                err = self.proc.stderr.read()
                raise RuntimeError("MCP EOF before response id=%d stderr=%s" % (req_id, err))
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if obj.get("id") == req_id:
                return obj

    def call(self, tool_name, arguments=None):
        resp = self._rpc("tools/call", {"name": tool_name, "arguments": arguments or {}})
        if "error" in resp:
            return {"_rpcError": resp["error"]}
        content = resp.get("result", {}).get("content", [])
        if content and content[0].get("type") == "text":
            txt = content[0].get("text", "")
            try:
                return json.loads(txt)
            except Exception:
                return {"_rawText": txt}
        return resp.get("result", {})

    def read_vars(self, expressions):
        res = check_ok(self.call("read_variables", {"expressions": list(expressions)}), "read_variables")
        return res.get("values", {})

    def write_var(self, name, value):
        return check_ok(self.call("write_variable", {"name": name, "value": str(value)}), "write_variable(%s)" % name)

    def wait_var(self, name, target, operator="equals", timeout_ms=20000, poll_ms=100):
        return check_ok(self.call("wait_for_variable", {
            "name": name,
            "target_value": str(target),
            "operator": operator,
            "timeout_ms": timeout_ms,
            "poll_ms": poll_ms,
        }), "wait_for_variable(%s)" % name)

    def close(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=3)
        except Exception:
            pass
