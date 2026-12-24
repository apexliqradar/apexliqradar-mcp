"""ApexLiqRadar MCP client + CLI. Stdlib only, no keys, no signing."""
import json
import os
import re
import sys
import urllib.error
import urllib.request
import urllib.parse

BASE = os.environ.get("APEXLIQRADAR_URL", "https://apexliqradar.com").rstrip("/")
ADDR = re.compile(r"^0x[0-9a-fA-F]{40}$")
ENDPOINTS = {
    "summary": ("GET", "/api/public/summary"),
    "demo": ("GET", "/api/x402/demo"),
    "wallet_risk": ("GET", "/api/free/wallet-risk"),
    "cliff_preview": ("GET", "/api/free/cliff-preview"),
    "loan_decay_preview": ("GET", "/api/free/loan-decay-preview"),
    "scout": ("GET", "/api/x402/scout"),
    "scout100": ("GET", "/api/x402/scout100"),
    "calldata": ("GET", "/api/x402/calldata"),
    "divergence": ("GET", "/api/x402/divergence"),
    "heatmap": ("GET", "/api/x402/heatmap"),
    "squeeze": ("GET", "/api/x402/squeeze"),
    "shock": ("GET", "/api/x402/shock"),
    "profile": ("GET", "/api/x402/profile"),
    "deadlist": ("GET", "/api/x402/deadlist"),
    "unmask": ("POST", "/api/x402/unmask"),
}


def _request(method, path, params=None, headers=None, timeout=15):
    """Returns dict; non-200 (e.g. 402) responses are returned with payment headers."""
    url = BASE + path
    data = None
    if method == "GET" and params:
        url += "?" + urllib.parse.urlencode(params)
    elif method == "POST":
        data = json.dumps(params or {}).encode()
    h = {"User-Agent": "apexliqradar-mcp/0.1", "Accept": "application/json"}
    if data is not None:
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status, body, hd = r.status, r.read().decode("utf-8", "replace"), r.headers
    except urllib.error.HTTPError as e:
        status, body, hd = e.code, e.read().decode("utf-8", "replace"), e.headers
    try:
        out = json.loads(body)
    except ValueError:
        out = {"raw": body[:4000]}
    if status != 200:
        pay = {k: v for k, v in hd.items() if "payment" in k.lower() or k.lower().startswith("x-")}
        return {"http_status": status, "payment_headers": pay, "body": out}
    return out

def preview_calldata(address, amount):
    """Local ERC-20 transfer(address,uint256) calldata preview. No network."""
    if not ADDR.match(address):
        raise ValueError("invalid address")
    amount = int(amount)
    if amount < 0 or amount >= 2 ** 256:
        raise ValueError("amount out of range")
    return {"selector": "0xa9059cbb", "to": address, "amount": amount,
            "calldata": "0xa9059cbb" + address[2:].lower().rjust(64, "0") + format(amount, "064x"),
            "note": "preview only; nothing is signed or sent"}


def call_tool(name, args):
    args = args or {}
    if name == "preview_calldata":
        return preview_calldata(args.get("address", ""), args.get("amount", 0))
    if name in ENDPOINTS:
        m, path = ENDPOINTS[name]
        args = {k: v for k, v in args.items() if v is not None}
        hdr = {}
        if "pass_token" in args:
            hdr["X-Pass-Token"] = str(args.pop("pass_token"))
        return _request(m, path, args, hdr)
    raise ValueError("unknown tool: " + name)


def _schema(props, req=()):
    return {"type": "object", "properties": {k: {"type": t} for k, t in props.items()}, "required": list(req)}


TOOLS = [
    {"name": "summary", "description": "Free ($0.00) 26-chain (149 live lending markets, 5.62M+ borrowers) public liquidation summary and stateless 85/15 flash router status.", "inputSchema": _schema({})},
    {"name": "demo", "description": "Free ($0.00) 5-row 26-chain EVM schema preview.", "inputSchema": _schema({})},
    {"name": "wallet_risk", "description": "Free ($0.00) instant 26-chain EVM wallet liquidation risk & cold biography summary.", "inputSchema": _schema({"address": "string"}, ["address"])},
    {"name": "cliff_preview", "description": "Free ($0.00) top-5 ETH/BTC protocol liquidation cliff heatmap preview across 149 lending markets.", "inputSchema": _schema({"chain": "string"})},
    {"name": "loan_decay_preview", "description": "Free ($0.00) anonymized historical loan HF decay trajectory preview + institutional archive coverage.", "inputSchema": _schema({"chain": "string"})},
    {"name": "scout", "description": "Paid ($0.02 x402) L2 liquidation scout overview (25 rows).", "inputSchema": _schema({"chain": "string"})},
    {"name": "scout100", "description": "Paid ($0.05 x402) 26-chain liquidation scout across 149 lending markets (100 rows).", "inputSchema": _schema({"chain": "string"})},
    {"name": "calldata", "description": "Paid ($0.10 Top-10 / $0.50 Top-50 x402, excluded from 2X Flash Sale) 26-chain liquidation calldata & stateless 85/15 flash router compilation.", "inputSchema": _schema({"chain": "string", "borrower": "string"})},
    {"name": "divergence", "description": "Paid ($0.05 x402) 26-chain oracle-vs-spot divergence feed.", "inputSchema": _schema({"chain": "string"})},
    {"name": "heatmap", "description": "Paid ($0.05 x402) 26-chain ETH/BTC liquidation cliff heatmap across 5.62M+ borrowers.", "inputSchema": _schema({"chain": "string"})},
    {"name": "squeeze", "description": "Paid ($0.05 x402) 26-chain 90%+ reserve utilization APY squeeze radar.", "inputSchema": _schema({"chain": "string"})},
    {"name": "shock", "description": "Paid ($0.25 1-chain / $1.00 all-chain x402) 26-chain in-RAM 5.62M+ borrower price-shock book simulator at custom drop %.", "inputSchema": _schema({"chain": "string", "eth_drop_pct": "number", "btc_drop_pct": "number"})},
    {"name": "profile", "description": "Paid ($0.25 x402) 26-chain cross-protocol borrower risk profile across 149 markets.", "inputSchema": _schema({"wallet": "string"}, ["wallet"])},
    {"name": "deadlist", "description": "Paid ($0.25 x402) scrubbed dead/revert-trap account blocklist.", "inputSchema": _schema({"chain": "string", "mode": "string", "pass_token": "string"})},
    {"name": "unmask", "description": "Paid ($0.09-$2.99 x402; $0.99 card floor bundles 5-unmask starter pack) 4h session unmask for borrower addresses.", "inputSchema": _schema({"address": "string"}, ["address"])},
    {"name": "preview_calldata", "description": "Free ($0.00) local offline ERC-20 transfer calldata preview.", "inputSchema": _schema({"address": "string", "amount": "integer"}, ["address", "amount"])},
]


def handle(msg):
    mid, method = msg.get("id"), msg.get("method")
    if mid is None:
        return None
    def ok(r):
        return {"jsonrpc": "2.0", "id": mid, "result": r}
    if method == "initialize":
        return ok({"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                   "serverInfo": {
                       "name": "apexliqradar-mcp",
                       "title": "ApexLiqRadar",
                       "version": "0.2.0",
                       "description": "26-chain EVM DeFi liquidation intelligence across 5.62M+ borrower accounts and 149 live lending markets (Aave V3/V4, Morpho Blue, Compound V3, Moonwell/Venus/Benqi/Mendi/LayerBank, Fluid, Euler V2, Silo V2, Dolomite), stateless 85/15 flash router compilation, and x402 Base USDC calldata.",
                       "websiteUrl": "https://apexliqradar.com",
                   }})
    if method == "tools/list":
        return ok({"tools": TOOLS})
    if method == "tools/call":
        p = msg.get("params", {})
        try:
            out = call_tool(p.get("name"), p.get("arguments"))
            return ok({"content": [{"type": "text", "text": json.dumps(out)}]})
        except Exception as e:
            return ok({"isError": True, "content": [{"type": "text", "text": str(e)}]})
    if method == "ping":
        return ok({})
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found"}}


def serve():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle(json.loads(line))
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


def selftest():
    p = preview_calldata("0x" + "ab" * 20, 255)
    assert p["calldata"].startswith("0xa9059cbb") and len(p["calldata"]) == 2 + 8 + 128 and p["calldata"].endswith("ff")
    r = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    expected_tools = ["summary", "demo", "wallet_risk", "cliff_preview", "loan_decay_preview", "scout", "scout100", "calldata", "divergence", "heatmap", "squeeze", "shock", "profile", "deadlist", "unmask", "preview_calldata"]
    assert [t["name"] for t in r["result"]["tools"]] == expected_tools
    r = handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "preview_calldata", "arguments": {"address": "bad", "amount": 1}}})
    assert r["result"]["isError"]
    print("SELFTEST PASS")
    return 0


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if not a:
        serve()
        return 0
    if a[0] == "--selftest":
        return selftest()
    if a[0] == "preview" and len(a) == 3:
        print(json.dumps(preview_calldata(a[1], a[2]), indent=2))
        return 0
    if a[0] in ENDPOINTS:
        params = dict(x.split("=", 1) for x in a[1:] if "=" in x)
        print(json.dumps(call_tool(a[0], params), indent=2))
        return 0
    print("usage: apexliqradar-mcp [wallet_risk|cliff_preview|loan_decay_preview|scout|calldata|deadlist|unmask k=v ... | preview ADDR AMOUNT | --selftest]")
    return 2


if __name__ == "__main__":
    sys.exit(main())


