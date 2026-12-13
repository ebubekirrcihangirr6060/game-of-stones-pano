#!/usr/bin/env python3
"""Game of Stones görev kulvarları statik HTML üreticisi."""

from datetime import datetime, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

REPO = "ebubekirrcihangirr6060/challenge-01"
REPO_URL = f"https://github.com/{REPO}"
DOCS_DIR = Path(os.environ.get("KULVAR_DOCS", r"C:\Users\ebube\OneDrive\Masaüstü\Projeler\T3-challenge-01\takimlar\game-of-stones\docs"))
GOREVLER_JSON = DOCS_DIR / "gorevler.json"
GOREVLER_MD = DOCS_DIR / "GOREVLER.md"
OUT_HTML = Path(os.environ.get("KULVAR_OUT", Path(__file__).resolve().parent / "index.html"))

LANES = [
    ("A", "REPO", "Repo, TIDL ve otomasyon", "ebubekirrcihangirr6060"),
    ("B", "MET", "Matematik, eğitim ve metrikler", "GaziFe"),
    ("C", "SAHA", "Donanım, saha verisi ve video", "Apoxtr"),
    ("D", "DEMO", "Canlı demo (web ekranı)", "muhammedeminalan"),
    ("E", "DOK", "Dokümantasyon ve başvuru", "Kadircelik-stack"),
    ("F", "KAP", "Kaptan: T3 iletişimi ve teslim", "ebubekirrcihangirr6060"),
    ("G", "DAN", "Danışman (YZ/ML)", "GitHub yok"),
]
AYLAR = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
CHIP_LABELS = {"done": "Bitti", "startable": "Hemen başlanabilir", "waiting": "Bekliyor"}

CSS = (
    ":root{color-scheme:light dark;--bg:light-dark(#fff,#0e1116);--ink:light-dark(#111,#eef2f7);"
    "--muted:light-dark(#4d5562,#9aa4b2);--surf:light-dark(#f6f8fa,#161b22);--bd:light-dark(#d8dee6,#2a323e);"
    "--blue:#0a5cff;--blue-ink:light-dark(#0847c7,#75a4ff);--blue-bg:light-dark(#edf3ff,#11203d);"
    "--blue-bd:light-dark(#b0caff,#1e448f);--green:#00a05a;--green-bg:light-dark(#eaf9f1,#0f291e);"
    "--green-bd:light-dark(#9ce0be,#1a5c3d);--amber:#ffb400;--amber-bg:light-dark(#fff6db,#2e2408);"
    "--amber-ink:light-dark(#7a5400,#ffd15c);--red:#e6261f}"
    ':root[data-theme="light"]{color-scheme:light}:root[data-theme="dark"]{color-scheme:dark}'
    "*{box-sizing:border-box}"
    "body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.45 'Figtree',system-ui,sans-serif}"
    ".wrap{max-width:1360px;margin:0 auto;padding:24px 16px 40px}"
    "a{color:var(--blue-ink);text-decoration:none}a:hover{text-decoration:underline}"
    ".sub{margin:0 0 6px;font-size:14px;font-weight:600;color:var(--muted)}"
    "h1{margin:0 0 10px;font-size:clamp(32px,4.5vw,44px);line-height:1.05;font-weight:800;letter-spacing:-0.02em}"
    ".lead{margin:0 0 18px;max-width:74ch;color:var(--muted)}"
    ".summary{display:flex;flex-wrap:wrap;gap:8px 16px;padding:12px 14px;background:var(--surf);"
    "border:1px solid var(--bd);border-radius:10px;font-size:14px;margin-bottom:18px}"
    ".summary strong{font-weight:600}.deadline-urgent{color:var(--red);font-weight:600}"
    ".start-box{padding:14px 16px;background:var(--blue-bg);border:1px solid var(--blue-bd);"
    "border-left:4px solid var(--blue);border-radius:10px;margin-bottom:26px}"
    ".start-box h2{margin:0 0 8px;font-size:18px;font-weight:800;line-height:1.2}"
    ".start-box ul{margin:0;padding-left:18px;display:grid;gap:6px}.start-box li{font-size:15px}"
    ".role-tag{color:var(--muted);font-size:14px}.lane{margin-bottom:24px}"
    ".lane-head{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 10px;margin-bottom:10px;"
    "padding-bottom:6px;border-bottom:1px solid var(--bd)}"
    ".lane-letter{display:inline-grid;place-items:center;min-width:26px;height:26px;padding:0 7px;"
    "border-radius:6px;background:var(--ink);color:var(--bg);font-weight:800;font-size:14px}"
    ".lane-desc{font-weight:600;font-size:16px}.lane-user{color:var(--muted);font-size:14px;margin-left:auto}"
    ".cards{display:flex;gap:12px;overflow-x:auto;padding-bottom:8px;scroll-snap-type:x proximity}"
    ".card{flex:0 0 220px;min-width:205px;border:1px solid var(--bd);border-radius:10px;padding:12px;"
    "background:var(--surf);display:flex;flex-direction:column;gap:8px;scroll-snap-align:start}"
    ".card.done{background:var(--green-bg);border-color:var(--green-bd)}"
    ".card.startable{background:var(--blue-bg);border-color:var(--blue-bd)}"
    ".card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:13px}"
    ".issue-link{font-weight:600;font-size:14px}.order{color:var(--muted);font-size:13px}"
    ".card-title{font-size:14px;font-weight:600;line-height:1.35;flex:1}"
    ".card.done .card-title{text-decoration:line-through;color:var(--muted)}"
    ".card-meta{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;font-size:13px;color:var(--muted)}"
    ".crit{padding:1px 7px;border-radius:999px;background:var(--amber-bg);color:var(--amber-ink);"
    "border:1px solid var(--amber);font-size:13px;font-weight:600}"
    ".card-foot{display:flex;flex-direction:column;gap:4px;margin-top:2px}"
    ".chip{align-self:flex-start;padding:2px 9px;border-radius:999px;font-size:13px;font-weight:600}"
    ".chip-done{background:var(--green);color:#fff}.chip-startable{background:var(--blue);color:#fff}"
    ".chip-waiting{background:var(--bg);color:var(--muted);border:1px solid var(--bd)}"
    ".deps{font-size:13px;color:var(--muted);line-height:1.3}"
    ".extra-box{margin-top:28px;padding:14px 16px;background:var(--surf);border:1px solid var(--bd);"
    "border-radius:10px;color:var(--muted)}"
    ".extra-box h2{margin:0 0 6px;font-size:17px;font-weight:800;line-height:1.2}"
    ".extra-note{margin:0 0 12px;font-size:14px;color:var(--muted)}"
    ".extra-list{margin:0;padding:0;list-style:none;display:grid;gap:6px}"
    ".extra-list li{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:14px;"
    "padding:4px 0;border-top:1px solid var(--bd)}"
    ".extra-list li:first-child{border-top:none}"
    ".extra-list .chip{font-size:12px;padding:1px 7px}"
    "footer{margin-top:32px;padding-top:16px;border-top:1px solid var(--bd);font-size:14px;"
    "color:var(--muted);display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}"
    "@media(max-width:480px){.wrap{padding:18px 12px 32px}.lane-user{margin-left:0}.card{flex-basis:210px}}"
)


def fetch_issues():
    env = {**os.environ, "GH_PROMPT_DISABLED": "1"}
    cmd = [
        "gh", "issue", "list", "-R", REPO, "--state", "all", "--limit", "200",
        "--json", "number,title,state,labels,assignees,url",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True, env=env)
    by_id = {}
    for item in json.loads(res.stdout):
        m = re.match(r"^(G-\d+)\s", item.get("title", ""))
        if m:
            by_id[m.group(1)] = item
    return by_id


def parse_times():
    times = {}
    if not GOREVLER_MD.exists():
        return times
    pat = re.compile(r"^\|\s*(G-\d+)\s*\|[^|]*\|[^|]*\|[^|]*\|\s*\d{4}-\d{2}-\d{2}\s+(\d{2}:\d{2})\s*\|")
    for line in GOREVLER_MD.read_text(encoding="utf-8").splitlines():
        m = pat.match(line)
        if m:
            times[m.group(1)] = m.group(2)
    return times


def fmt_due(date_str, time_str):
    _, m, d = date_str.split("-")
    base = f"{int(d)} {AYLAR[int(m)]}"
    return f"{base} {time_str}" if time_str else base


def trim_title(text, limit=70):
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def istanbul_now():
    try:
        tz = ZoneInfo("Europe/Istanbul")
    except Exception:
        tz = timezone(timedelta(hours=3))
    return datetime.now(tz), tz


def build_html(tasks, issues, times):
    now, tz = istanbul_now()
    diff = datetime(2026, 12, 20, 12, 0, tzinfo=tz) - now
    if diff.total_seconds() <= 0:
        days_text, urgent = "Süre doldu", True
    else:
        d, h = diff.days, diff.seconds // 3600
        days_text, urgent = (f"{d} gün {h} sa" if d else f"{h} sa"), d < 2
    updated_text = f"{now.day} {AYLAR[now.month]} {now.year} {now:%H:%M}"

    closed_ids = {tid for tid, iss in issues.items() if iss.get("state") == "CLOSED"}
    extra_ids = {
        tid for tid, iss in issues.items()
        if any(lbl.get("name") == "ekstra-iyilestirme" for lbl in iss.get("labels", []))
    }
    core_tasks = [t for t in tasks if t["id"] not in extra_ids]
    extra_tasks = sorted(
        (t for t in tasks if t["id"] in extra_ids),
        key=lambda t: (int(m.group(1)), t["id"]) if (m := re.search(r"(\d+)", t["id"])) else (0, t["id"]),
    )
    lane_users = {role: user for _, role, _, user in LANES}
    ref_of = lambda tid: f"#{issues[tid]['number']}" if tid in issues else tid

    done_nums, startable_list, enriched = [], [], {}
    counts = {"done": 0, "startable": 0, "waiting": 0, "extra": len(extra_tasks)}
    for t in core_tasks:
        tid = t["id"]
        open_dep_ids = [
            dep for dep in t.get("bagimli", [])
            if dep in issues and dep not in extra_ids and dep not in closed_ids
        ]
        st = "done" if tid in closed_ids else ("startable" if not open_dep_ids else "waiting")
        counts[st] += 1
        iss = issues.get(tid, {})
        info = {
            "task": t, "status": st, "ref": ref_of(tid),
            "url": iss.get("url", f"{REPO_URL}/issues"),
            "crit": any(lbl.get("name") == "kritik-yol" for lbl in iss.get("labels", [])),
            "time": times.get(tid, ""),
            "open_deps": [ref_of(dep) for dep in open_dep_ids],
        }
        enriched[tid] = info
        if st == "done" and "number" in iss:
            done_nums.append(iss["number"])
        elif st == "startable":
            startable_list.append(info)

    done_str = ", ".join(f"#{n}" for n in sorted(done_nums)) if done_nums else "yok"
    startable_list.sort(key=lambda x: (x["task"]["son_tarih"], x["time"], x["task"]["id"]))
    if startable_list:
        items = "".join(
            f'<li><a href="{escape(x["url"], True)}">{escape(x["ref"])}</a> {escape(x["task"]["baslik"])} — '
            f'<span class="role-tag">{escape(x["task"]["sorumlu"])} {escape(lane_users.get(x["task"]["sorumlu"], ""))}</span></li>'
            for x in startable_list
        )
        start_body = f"<ul>{items}</ul>"
    else:
        start_body = "<p>Şu an hemen başlanabilecek açık görev yok.</p>"

    lanes_html = []
    for letter, role, desc, user in LANES:
        role_tasks = sorted(
            (enriched[t["id"]] for t in core_tasks if t["sorumlu"] == role),
            key=lambda x: (x["task"]["son_tarih"], x["time"], x["task"]["id"]),
        )
        cards = []
        for idx, x in enumerate(role_tasks, 1):
            t, st = x["task"], x["status"]
            crit_html = '<span class="crit">kritik yol</span>' if x["crit"] else ""
            deps_html = (
                f'<div class="deps">bekliyor: {escape(", ".join(x["open_deps"]))}</div>'
                if st == "waiting" and x["open_deps"] else ""
            )
            cards.append(
                f'<article class="card {st}">'
                f'<div class="card-top"><a class="issue-link" href="{escape(x["url"], True)}">{escape(x["ref"])}</a>'
                f'<span class="order">{idx}. sıra</span></div>'
                f'<div class="card-title" title="{escape(t["baslik"], True)}">{escape(trim_title(t["baslik"]))}</div>'
                f'<div class="card-meta"><span>{escape(fmt_due(t["son_tarih"], x["time"]))}</span>'
                f'<span>{t["tahmini_saat"]:g} sa</span>{crit_html}</div>'
                f'<div class="card-foot"><span class="chip chip-{st}">{CHIP_LABELS[st]}</span>{deps_html}</div>'
                f"</article>"
            )
        lanes_html.append(
            f'<section class="lane"><div class="lane-head"><span class="lane-letter">{letter}</span>'
            f'<span class="lane-desc">{escape(role)} · {escape(desc)}</span>'
            f'<span class="lane-user">{escape(user)}</span></div>'
            f'<div class="cards">{"".join(cards)}</div></section>'
        )

    if extra_tasks:
        extra_items = []
        for t in extra_tasks:
            tid = t["id"]
            iss = issues.get(tid, {})
            url = iss.get("url", f"{REPO_URL}/issues")
            done_chip = '<span class="chip chip-done">Bitti</span>' if tid in closed_ids else ""
            extra_items.append(
                f'<li><a class="issue-link" href="{escape(url, True)}">{escape(ref_of(tid))}</a>'
                f'<span>{escape(t["baslik"])}</span>'
                f'<span class="role-tag">· {escape(t["sorumlu"])} {escape(lane_users.get(t["sorumlu"], ""))}</span>'
                f"{done_chip}</li>"
            )
        extra_body = f'<ul class="extra-list">{"".join(extra_items)}</ul>'
    else:
        extra_body = '<p class="extra-note">Şu an ekstra iyileştirme görevi yok.</p>'

    deadline_cls = ' class="deadline-urgent"' if urgent else ""
    total = len(core_tasks)
    html = (
        '<!DOCTYPE html>\n<html lang="tr">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>Game of Stones görev kulvarları</title>\n'
        '<meta name="claude:search" content="Takım görev panosu: her kişi için bir kulvar, görev kartları soldan sağa sırayla, durumları Bitti, Hemen başlanabilir, Bekliyor. Kanban benzeri proje takip panosu.">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&display=swap" rel="stylesheet">\n'
        f"<style>{CSS}</style>\n</head>\n<body>\n<div class=\"wrap\">\n  <header>\n"
        '    <p class="sub">T3 Gemstone Challenge-1 · Edge AI</p>\n'
        '    <h1>Game of Stones görev kulvarları</h1>\n'
        '    <p class="lead">Her kişi kendi kulvarında görevleri soldan sağa, sırayla yapar. Panoda yalnızca 20 Aralık çekirdek teslimi için gereken görevler var; bir görevi bitirince GitHub issue\'sunu kapat, pano 10-15 dakikada güncellenir.</p>\n'
        f'    <div class="summary">'
        f'<span><strong>Bitti:</strong> {escape(done_str)}</span>'
        f'<span><strong>Hemen başlanabilir:</strong> {counts["startable"]}</span>'
        f'<span><strong>Kalan görev:</strong> {total - counts["done"]}</span>'
        f'<span><strong>Toplam:</strong> {total}</span>'
        f'<span{deadline_cls}><strong>20 Ara 12.00 hedefine:</strong> {escape(days_text)}</span>'
        f'<span><strong>Son güncelleme:</strong> {escape(updated_text)}</span>'
        '</div>\n  </header>\n'
        f'  <section class="start-box"><h2>Şimdi başlanabilecekler</h2>{start_body}</section>\n'
        f'  <main>{"".join(lanes_html)}</main>\n'
        '  <section class="extra-box"><h2>Ekstra iyileştirmeler (vakit kalırsa)</h2>'
        '<p class="extra-note">Çekirdek teslim için zorunlu değil; çekirdek görevler bunları beklemez. İlk 10\'a kalırsak final döneminde yapılır.</p>'
        f'{extra_body}</section>\n'
        f'  <footer><span><a href="{REPO_URL}">GitHub deposu</a> · <a href="{REPO_URL}/milestones">Kilometre taşları</a></span>'
        '<span>Bu sayfa GitHub issue durumlarından üretilir.</span></footer>\n'
        "</div>\n</body>\n</html>\n"
    )
    return html, counts


def main():
    tasks = json.loads(GOREVLER_JSON.read_text(encoding="utf-8"))
    html, counts = build_html(tasks, fetch_issues(), parse_times())
    OUT_HTML.write_text(html, encoding="utf-8", newline="\n")
    print(
        f"Üretildi: {OUT_HTML.name} | Bitti: {counts['done']}, "
        f"Hemen başlanabilir: {counts['startable']}, Bekliyor: {counts['waiting']}, "
        f"Ekstra: {counts['extra']}"
    )


if __name__ == "__main__":
    main()
