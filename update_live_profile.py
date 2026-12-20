#!/usr/bin/env python3
"""Regenerate the LIVE AI card on Gowthamkumar09's GitHub profile.

Stdlib only. Runs in GitHub Actions (see live-ai-workflow.yml) every 6 hours:
fetches public GitHub data, redraws assets/live-ai.svg (animated terminal),
refreshes the marked README section, and writes assets/live.json.
No secrets needed for public data; GITHUB_TOKEN is used if present (rate limits).
"""
import argparse, html, json, os, sys, urllib.request
from datetime import datetime, timezone, timedelta

USER = "Gowthamkumar09"
IST = timezone(timedelta(hours=5, minutes=30))
START, END = "<!-- LIVE-AI:START -->", "<!-- LIVE-AI:END -->"


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                "User-Agent": "live-ai-profile"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def fetch():
    user = get(f"https://api.github.com/users/{USER}")
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
    commits = get(f"https://api.github.com/repos/{USER}/VYNTRIX/commits?per_page=3")
    active = [r for r in repos if not r.get("archived") and not r.get("fork")]
    return {
        "public_repos": user["public_repos"],
        "followers": user["followers"],
        "stars": sum(r.get("stargazers_count", 0) for r in repos),
        "latest_repo": active[0]["name"] if active else "VYNTRIX",
        "latest_commit": commits[0]["commit"]["message"].splitlines()[0][:64],
        "latest_commit_sha": commits[0]["sha"][:7],
        "latest_commit_at": commits[0]["commit"]["author"]["date"],
        "updated_at": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
    }


def esc(s):
    return html.escape(str(s), quote=True)


def render_svg(d):
    lines = [
        ("$ vyntrix status", "#8affc1"),
        (f"25 agents online · ships daily 06:00 IST", "#f5f5f5"),
        (f"latest: {d['latest_commit']}", "#d4d4d4"),
        (f"commit {d['latest_commit_sha']} · {d['public_repos']} public repos · {d['stars']} star{'s' if d['stars'] != 1 else ''}", "#a3a3a3"),
    ]
    text = ""
    for i, (line, colour) in enumerate(lines):
        text += (f'<text x="48" y="{150 + i * 34}" class="line" fill="{colour}" '
                 f'style="animation-delay:{i * 0.9:.1f}s">{esc(line)}</text>\n')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="340" viewBox="0 0 900 340" role="img" aria-label="Live AI profile status">
<style>
  .line {{ font: 500 19px ui-monospace, SFMono-Regular, Menlo, monospace; opacity: 0; animation: show .4s forwards; }}
  .title {{ font: 700 30px Helvetica, Arial, sans-serif; fill: #fff; letter-spacing: 4px; }}
  .sub {{ font: 500 13px Helvetica, Arial, sans-serif; fill: #a3a3a3; letter-spacing: 3px; }}
  .pill {{ font: 600 14px Helvetica, Arial, sans-serif; fill: #000; }}
  @keyframes show {{ to {{ opacity: 1; }} }}
  @keyframes pulse {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
  .dot {{ animation: pulse 1.6s infinite; }}
</style>
<rect x="2" y="2" width="896" height="336" rx="32" fill="#050505" stroke="#262626" stroke-width="2"/>
<circle cx="52" cy="54" r="7" fill="#8affc1" class="dot"/>
<text x="72" y="64" class="title">LIVE AI PROFILE</text>
<text x="48" y="98" class="sub">GOWTHAM KUMAR · UPDATED {esc(d['updated_at'].upper())}</text>
{text}
<rect x="48" y="282" width="238" height="36" rx="18" fill="#ffffff"/>
<text x="72" y="305" class="pill">● VYNTRIX LIVE</text>
<rect x="302" y="282" width="300" height="36" rx="18" fill="none" stroke="#404040"/>
<text x="326" y="305" class="pill" fill="#fff" style="fill:#fff">CLICK BELOW TO TALK TO IT</text>
</svg>
'''


def readme_section(d):
    return f"""{START}
<div align="center">

<img src="assets/live-ai.svg" alt="Live AI profile" width="900"/>

[![Talk to VYNTRIX](https://img.shields.io/badge/%E2%97%8F_TALK_TO_MY_AI-000000?style=for-the-badge)](https://vyntrix-r3ce.onrender.com)
[![Portfolio](https://img.shields.io/badge/GOWTHAM.OS_PORTFOLIO-ffffff?style=for-the-badge&logoColor=black)](https://gowthamkumar09.github.io/gowtham-os/)

<sub>Auto-updated every 6 hours by GitHub Actions · latest VYNTRIX commit <code>{esc(d['latest_commit_sha'])}</code> · {esc(d['updated_at'])}</sub>

</div>
{END}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo-json", help="render from a JSON file instead of the API (testing)")
    ap.add_argument("--out", default=".", help="profile repo root")
    args = ap.parse_args()
    data = json.load(open(args.demo_json)) if args.demo_json else fetch()
    assets = os.path.join(args.out, "assets")
    os.makedirs(assets, exist_ok=True)
    open(os.path.join(assets, "live-ai.svg"), "w").write(render_svg(data))
    json.dump(data, open(os.path.join(assets, "live.json"), "w"), indent=2)
    readme_path = os.path.join(args.out, "README.md")
    if os.path.exists(readme_path):
        readme = open(readme_path).read()
        section = readme_section(data)
        if START in readme and END in readme:
            readme = readme.split(START)[0] + section + readme.split(END, 1)[1]
        else:
            readme = readme.rstrip() + "\n\n" + section + "\n"
        open(readme_path, "w").write(readme)
    print("live-ai updated:", data["updated_at"], data["latest_commit_sha"])


if __name__ == "__main__":
    main()
