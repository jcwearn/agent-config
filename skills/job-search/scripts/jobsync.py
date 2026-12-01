"""Call a JobSync MCP tool: jobsync.py <tool> [args.json | -]

Endpoint is read from ~/.config/job-search/profile.md, the bearer token from the
macOS keychain (service `jobsync-mcp`) and handed to curl over an fd, so it never
appears in argv or the environment. Prints the tool's text content; with
--json prints the raw JSON-RPC result.
"""
import json, os, re, subprocess, sys

PROFILE = os.path.expanduser("~/.config/job-search/profile.md")


def endpoint():
    m = re.search(r"https://\S+/api/mcp", open(PROFILE).read())
    if not m:
        sys.exit(f"no JobSync MCP endpoint in {PROFILE}")
    return m.group(0)


def call(tool, args, method="tools/call"):
    tok = subprocess.run(["security", "find-generic-password", "-s", "jobsync-mcp", "-w"],
                         capture_output=True, text=True, check=True).stdout.strip()
    cfg = (f'header = "Authorization: Bearer {tok}"\n'
           'header = "Content-Type: application/json"\n'
           'header = "Accept: application/json, text/event-stream"\n')
    params = {"name": tool, "arguments": args} if method == "tools/call" else {}
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    r, w = os.pipe()
    os.write(w, cfg.encode())
    os.close(w)
    p = subprocess.run(["curl", "-sS", "-K", f"/dev/fd/{r}", "-X", "POST", endpoint(), "--data-binary", "@-"],
                       input=body, capture_output=True, text=True, pass_fds=(r,))
    os.close(r)
    line = next((l[6:] for l in p.stdout.splitlines() if l.startswith("data: ")), p.stdout)
    return json.loads(line)


if __name__ == "__main__":
    argv = [a for a in sys.argv[1:] if a != "--json"]
    if not argv:
        sys.exit(__doc__)
    tool = argv[0]
    src = argv[1] if len(argv) > 1 else "-"
    args = json.load(sys.stdin if src == "-" else open(src)) if tool != "tools/list" else {}
    res = call(tool, args, method="tools/list" if tool == "tools/list" else "tools/call")
    if "--json" in sys.argv or tool == "tools/list":
        print(json.dumps(res, indent=1))
    else:
        print("\n".join(c.get("text", "") for c in res.get("result", {}).get("content", [])) or json.dumps(res))
