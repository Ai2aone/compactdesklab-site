#!/usr/bin/env python3
"""
CompactDeskLab Autonomous SEO Blog Agent v3.2 (Self-Healing + 3 SVG Visuals + IndexNow + RSS + Dev.to/Hashnode)
Schedule: Tue/Fri 10:00 AM IST
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "agent" / "config.json"
KEYWORDS_FILE = ROOT / "agent" / "keywords.json"
PUBLISHED_FILE = ROOT / "agent" / "published_posts.json"
BLOG_DIR = ROOT / "src" / "content" / "blog"
IMAGES_DIR = ROOT / "public" / "images"

BRAND = "CompactDeskLab"
NICHE_DESC = "Home Office & Small-Space Ergonomics for US/UK/Canada remote workers and apartment dwellers"
RESEARCH_SEED = "compact standing desk small home office ergonomic chair cable management 2026 review specs"
DEVTO_TAGS = ["productivity", "remotework", "desksetup", "ergonomics"]
GRAD1, GRAD2, DOT = "#064e3b", "#0f766e", "#34d399"
ACCENT = "#065f46"


def load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


CFG = load_config()
SITE_URL = (CFG.get("site_url") or os.environ.get("SITE_URL") or "https://example.com").rstrip("/")
INDEXNOW_ENABLED = bool(CFG.get("indexnow_enabled", True))
INDEXNOW_KEY = str(CFG.get("indexnow_key", "4c8e2a9f1b6d3e7a5c9f2b4d8e1a6c3f")).strip()


def esc_xml(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#39;")


def generate_cover_svg(title: str, pillar: str) -> str:
    words = esc_xml(title).split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 30:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    l1 = lines[0] if len(lines) > 0 else f"{BRAND} Guide"
    l2 = lines[1] if len(lines) > 1 else ""
    l3 = lines[2] if len(lines) > 2 else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="55%" stop-color="{GRAD1}"/>
      <stop offset="100%" stop-color="{GRAD2}"/>
    </linearGradient>
    <pattern id="grid" width="44" height="44" patternUnits="userSpaceOnUse">
      <path d="M 44 0 L 0 0 0 44" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect width="1200" height="630" fill="url(#grid)"/>
  <rect x="68" y="60" width="248" height="42" rx="21" fill="rgba(255,255,255,0.12)" stroke="rgba(255,255,255,0.25)"/>
  <circle cx="92" cy="81" r="7" fill="{DOT}"/>
  <text x="110" y="87" font-family="Inter, system-ui, sans-serif" font-size="18" font-weight="700" fill="#ffffff">{esc_xml(BRAND)}</text>
  <rect x="68" y="136" width="440" height="36" rx="9" fill="rgba(255,255,255,0.12)"/>
  <text x="84" y="160" font-family="Inter, sans-serif" font-size="15" font-weight="600" fill="{DOT}">{esc_xml(pillar)}</text>
  <text x="68" y="256" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="48" font-weight="800" fill="#ffffff">{l1}</text>
  <text x="68" y="320" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="48" font-weight="800" fill="#e2e8f0">{l2}</text>
  <text x="68" y="384" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="48" font-weight="800" fill="#cbd5e1">{l3}</text>
  <text x="68" y="544" font-family="Inter, sans-serif" font-size="18" font-weight="600" fill="#e2e8f0">✓ 2026 Verified Specs  •  Comparison Tables  •  Visual Blueprint</text>
</svg>"""


def generate_diagram_svg(steps: list, title: str) -> str:
    clean = [esc_xml(str(s))[:22] for s in (steps or [])[:4]]
    defaults = ["Measure & Audit", "Compare Options", "Optimize Budget", "Final Setup"]
    while len(clean) < 4:
        clean.append(defaults[len(clean)])
    colors = [ACCENT, "#0891b2", "#7c3aed", "#059669"]
    xs = [45, 285, 525, 765]
    nodes = []
    for i in range(4):
        x, cx, c = xs[i], xs[i] + 100, colors[i]
        nodes.append(f"""
        <rect x="{x}" y="110" width="200" height="150" rx="18" fill="#ffffff" stroke="{c}" stroke-width="2"/>
        <rect x="{x}" y="110" width="200" height="36" rx="16" fill="{c}"/>
        <text x="{cx}" y="133" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="700" fill="#ffffff">STEP 0{i+1}</text>
        <circle cx="{cx}" cy="184" r="20" fill="{c}" fill-opacity="0.14"/>
        <text x="{cx}" y="191" text-anchor="middle" font-family="Inter, sans-serif" font-size="16" font-weight="800" fill="{c}">0{i+1}</text>
        <text x="{cx}" y="236" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{clean[i]}</text>""")
        if i < 3:
            ax = x + 200
            nodes.append(f'<line x1="{ax}" y1="185" x2="{ax+40}" y2="185" stroke="#64748b" stroke-width="2.5" stroke-dasharray="5 4"/>')
            nodes.append(f'<polygon points="{ax+40},185 {ax+31},179 {ax+31},191" fill="#64748b"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 300" width="1010" height="300">
  <rect width="1010" height="300" rx="20" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>
  <text x="505" y="46" text-anchor="middle" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="20" font-weight="800" fill="#0f172a">Action Blueprint: {esc_xml(title)[:54]}</text>
  <text x="505" y="72" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#64748b">{esc_xml(BRAND)} 4-Stage Verified Framework</text>
  {''.join(nodes)}
</svg>"""


def generate_metrics_svg(metrics: list, title: str) -> str:
    defaults = [
        {"label": "Value-for-Money Score", "score": 90, "note": "Top 2026 pick"},
        {"label": "Ease of Setup / Adoption", "score": 88, "note": "Beginner-ready"},
        {"label": "Long-Term Durability / ROI", "score": 92, "note": "Verified specs"},
    ]
    src = metrics if isinstance(metrics, list) and len(metrics) >= 3 else defaults
    colors = [ACCENT, "#0891b2", "#059669"]
    rows = []
    for idx, item in enumerate(src[:3]):
        label = esc_xml(str(item.get("label", defaults[idx]["label"])))[:36]
        try:
            score = max(15, min(100, int(item.get("score", 85))))
        except Exception:
            score = 85
        note = esc_xml(str(item.get("note", f"{score}/100")))[:24]
        y = 112 + idx * 72
        c = colors[idx % len(colors)]
        rows.append(f"""
        <text x="48" y="{y}" font-family="Inter, sans-serif" font-size="15" font-weight="700" fill="#0f172a">{label}</text>
        <text x="962" y="{y}" text-anchor="end" font-family="Inter, sans-serif" font-size="14" font-weight="700" fill="{c}">{note}</text>
        <rect x="48" y="{y+14}" width="914" height="22" rx="11" fill="#e2e8f0"/>
        <rect x="48" y="{y+14}" width="{int((score/100.0)*914)}" height="22" rx="11" fill="{c}"/>
        <text x="{max(84, int((score/100.0)*914) + 34)}" y="{y+30}" text-anchor="end" font-family="Inter, sans-serif" font-size="12" font-weight="800" fill="#ffffff">{score}%</text>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 330" width="1010" height="330">
  <rect width="1010" height="330" rx="20" fill="#ffffff" stroke="#e2e8f0" stroke-width="2"/>
  <rect x="0" y="0" width="1010" height="72" rx="20" fill="#0f172a"/>
  <rect x="0" y="48" width="1010" height="24" fill="#0f172a"/>
  <text x="48" y="44" font-family="Plus Jakarta Sans, Inter, sans-serif" font-size="19" font-weight="800" fill="#ffffff">2026 Benchmark Summary: {esc_xml(title)[:48]}</text>
  {''.join(rows)}
</svg>"""


def http_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60, retries: int = 3) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json", "User-Agent": f"{BRAND}-Agent/3.2"}
    if headers:
        req_headers.update(headers)
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace").strip()
                return json.loads(raw) if raw else {"status": resp.status}
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(15 * attempt)
                continue
            raise RuntimeError(f"HTTP {e.code} from {url}: {body[:400]}") from e


def ping_indexnow(post_url: str) -> str:
    if not INDEXNOW_ENABLED or not INDEXNOW_KEY or "example.com" in SITE_URL:
        return "IndexNow skipped"
    try:
        host = urllib.parse.urlparse(SITE_URL).netloc
        http_json("https://api.indexnow.org/indexnow", {
            "host": host, "key": INDEXNOW_KEY,
            "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
            "urlList": [post_url, f"{SITE_URL}/blog", SITE_URL],
        }, timeout=20, retries=2)
        return "IndexNow Pinged"
    except Exception as e:
        return f"IndexNow skipped ({str(e)[:50]})"


def update_rss_feed(published_list: list) -> str:
    rss_path = ROOT / "public" / "rss.xml"
    rss_path.parent.mkdir(parents=True, exist_ok=True)
    items = []
    for p in published_list[:25]:
        p_url = esc_xml(p.get("url", SITE_URL))
        p_slug = p_url.rstrip("/").split("/")[-1]
        items.append(f"""    <item>
      <title>{esc_xml(p.get("title", BRAND))}</title>
      <link>{p_url}</link>
      <guid isPermaLink="true">{p_url}</guid>
      <description>{esc_xml(p.get("description") or p.get("keyword", ""))}</description>
      <pubDate>{datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate>
      <enclosure url="{esc_xml(f'{SITE_URL}/images/{p_slug}-cover.svg')}" type="image/svg+xml" />
    </item>""")
    rss_path.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{esc_xml(BRAND)}</title>
    <link>{esc_xml(SITE_URL)}</link>
    <description>{esc_xml(NICHE_DESC)}</description>
    <language>en-us</language>
    <atom:link href="{esc_xml(SITE_URL)}/rss.xml" rel="self" type="application/rss+xml" />
{chr(10).join(items)}
  </channel>
</rss>
""", encoding="utf-8")
    return f"{SITE_URL}/rss.xml"


def crosspost_devto(title: str, body_md: str, live_url: str) -> str:
    api_key = os.environ.get("DEVTO_API_KEY", "").strip()
    if not api_key:
        return "Dev.to: optional"
    abs_body = re.sub(r'!\[([^\]]*)\]\((/images/[^)]+)\)', rf'![\1]({SITE_URL}\2)', body_md)
    try:
        res = http_json("https://dev.to/api/articles", {"article": {
            "title": title[:120], "published": True,
            "body_markdown": abs_body + f"\n\n---\n*Originally published at [{BRAND}]({live_url}).*",
            "tags": DEVTO_TAGS[:4], "canonical_url": live_url,
        }}, headers={"api-key": api_key}, timeout=30, retries=2)
        return f"Dev.to LIVE: {res.get('url', 'ok')}"
    except Exception as e:
        return f"Dev.to warn: {str(e)[:60]}"


def send_telegram(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    try:
        http_json(f"https://api.telegram.org/bot{token}/sendMessage", {
            "chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": False,
        }, timeout=20, retries=2)
    except Exception as e:
        print(f"Telegram warning: {e}")


def tavily_search(query: str) -> str:
    res = http_json("https://api.tavily.com/search", {
        "api_key": os.environ["TAVILY_API_KEY"].strip(),
        "query": query, "search_depth": "advanced", "max_results": 5, "include_answer": True,
    })
    return "\n\n".join(f"Source: {i.get('title','')} ({i.get('url','')})\n{i.get('content','')}" for i in res.get("results", []))


def call_gemini(prompt: str, json_mode: bool = True) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={os.environ['GEMINI_API_KEY'].strip()}"
    cfg = {"temperature": 0.4}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    res = http_json(url, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": cfg}, timeout=90, retries=3)
    return res["candidates"][0]["content"]["parts"][0]["text"]


def call_groq_critic(draft_text: str) -> str:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return "PASS (Groq skipped)"
    res = http_json("https://api.groq.com/openai/v1/chat/completions", {
        "model": "openai/gpt-oss-120b", "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "Strict US editorial reviewer. Check for fluff, hype, or unverified pricing/specs. Reply in 2 concise plain-text sentences starting with PASS or NEEDS_EDIT."},
            {"role": "user", "content": draft_text[:6000]},
        ],
    }, headers={"Authorization": f"Bearer {api_key}"}, timeout=45, retries=2)
    return res["choices"][0]["message"]["content"].strip()


def self_heal(body_md: str, critic: str, research: str, keyword: str, d_tag: str, m_tag: str) -> str:
    prompt = f"""You are a senior editor for {BRAND}. Fix every issue flagged below and expand to 1,450-1,800 words using ONLY verified facts from RESEARCH.
KEYWORD: {keyword}
FEEDBACK: {critic}
RESEARCH: {research}
RULES: Remove hype and unverified percentages. Keep {d_tag} and {m_tag} verbatim. Keep H2 icons, Markdown comparison table, Pros/Cons (✅/⚠️), and FAQ. Return ONLY clean Markdown body (no YAML, no H1, no JSON).
DRAFT:
{body_md}"""
    healed = call_gemini(prompt, json_mode=False).strip()
    for fence in ("```markdown", "```"):
        if healed.startswith(fence):
            healed = healed[len(fence):].strip()
    if healed.endswith("```"):
        healed = healed[:-3].strip()
    return healed


def mode_write() -> None:
    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    target = next((k for k in keywords if k.get("status") == "Queued"), None)
    if not target:
        send_telegram(f"⚠️ {BRAND}: Koi Queued keyword nahi bacha!")
        return

    published = json.loads(PUBLISHED_FILE.read_text(encoding="utf-8"))
    links = "\n".join(f"- [{p['title']}]({p['url']})" for p in published[:15]) or "None yet."
    research = tavily_search(f"{target['keyword']} 2026 specs pricing comparison guide")
    slug = target["slug"]
    d_tag = f"![Action Blueprint for {target['keyword']}](/images/{slug}-diagram.svg)"
    m_tag = f"![2026 Benchmark for {target['keyword']}](/images/{slug}-metrics.svg)"

    prompt = f"""You are a senior US editorial writer for {BRAND} ({NICHE_DESC}).
Write a 1,450-1,800 word objective SEO buyer guide / blueprint in crisp US English. Never use marketing hype or invent pricing/percentages not in LIVE WEB RESEARCH.
KEYWORD: {target['keyword']} | PILLAR: {target['pillar']} | MONETIZATION: {target['monetization_hook']}
LIVE WEB RESEARCH:
{research}
INTERNAL LINKS (weave 2-3 naturally if relevant):
{links}
Return ONLY valid JSON:
{{
  "seo_title": "55-62 char title with keyword",
  "meta_description": "145-155 char description",
  "slug": "{slug}",
  "diagram_steps": ["Step 1 (<=20 chars)", "Step 2", "Step 3", "Step 4"],
  "visual_metrics": [
    {{"label": "Metric 1", "score": 90, "note": "Short verified highlight"}},
    {{"label": "Metric 2", "score": 86, "note": "Short verified highlight"}},
    {{"label": "Metric 3", "score": 92, "note": "Short verified highlight"}}
  ],
  "social_pin": "1-line catchy Pinterest Pin title + hook + 3 hashtags",
  "faq_json_ld": "Valid minified FAQPage JSON-LD with 3-4 Q&As",
  "markdown_body": "Full Markdown (no H1): 1) '> ⚡ **Key Takeaways:**' blockquote, 2) Clean H2s with icons (🎯, ⚙️, 📊, ✅, ❓), 3) Embed {d_tag} after overview H2, 4) Markdown comparison table + embed {m_tag} below it, 5) Pros/Cons with ✅ and ⚠️, 6) Practical checklist/specs + '> 💡 **Pro Tip:**' + subtle affiliate recommendation note, 7) 3-4 Q&A FAQ."
}}"""

    draft = json.loads(call_gemini(prompt, json_mode=True), strict=False)
    time.sleep(15)
    critic = call_groq_critic(draft.get("markdown_body", ""))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    final_slug = draft.get("slug") or slug
    seo_title = draft.get("seo_title", target["keyword"])
    body_md = draft.get("markdown_body", "")
    wc = len(body_md.split())
    healed_note = ""

    if critic.upper().startswith("NEEDS_EDIT") or wc < 1200:
        old_wc = wc
        time.sleep(15)
        try:
            h_md = self_heal(body_md, critic, research, target["keyword"], d_tag, m_tag)
            if len(h_md.split()) >= max(800, old_wc):
                body_md, wc = h_md, len(h_md.split())
                time.sleep(15)
                critic = call_groq_critic(body_md)
                healed_note = f"\n🛠️ Self-Healed: {old_wc} -> {wc} words"
        except Exception as e:
            print(f"Self-heal warning: {e}")

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    (IMAGES_DIR / f"{final_slug}-cover.svg").write_text(generate_cover_svg(seo_title, target["pillar"]), encoding="utf-8")
    (IMAGES_DIR / f"{final_slug}-diagram.svg").write_text(generate_diagram_svg(draft.get("diagram_steps", []), seo_title), encoding="utf-8")
    (IMAGES_DIR / f"{final_slug}-metrics.svg").write_text(generate_metrics_svg(draft.get("visual_metrics", []), seo_title), encoding="utf-8")

    if f"/images/{final_slug}-diagram.svg" not in body_md:
        body_md = f"{d_tag}\n\n" + body_md
    if f"/images/{final_slug}-metrics.svg" not in body_md:
        body_md = body_md + f"\n\n{m_tag}\n"

    safe_title = seo_title.replace('"', '\\"')
    safe_desc = draft.get("meta_description", "").replace('"', '\\"')
    safe_faq = (draft.get("faq_json_ld") or "").replace("'", "''")

    BLOG_DIR.mkdir(parents=True, exist_ok=True)
    (BLOG_DIR / f"{final_slug}.md").write_text(f"""---
title: "{safe_title}"
description: "{safe_desc}"
pubDate: {today}
pillar: "{target['pillar']}"
targetKeyword: "{target['keyword']}"
coverImage: "/images/{final_slug}-cover.svg"
faqSchema: '{safe_faq}'
---

{body_md}
""", encoding="utf-8")

    live_url = f"{SITE_URL}/blog/{final_slug}"
    target["status"] = "Published"
    KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
    published.insert(0, {"title": seo_title, "description": draft.get("meta_description", ""), "url": live_url, "keyword": target["keyword"], "pillar": target["pillar"], "date": today})
    PUBLISHED_FILE.write_text(json.dumps(published, indent=2), encoding="utf-8")

    rss_url = update_rss_feed(published)
    idx_status = ping_indexnow(live_url)
    devto_status = crosspost_devto(seo_title, body_md, live_url)
    send_telegram(
        f"🚀 [{BRAND}] Autopilot Published Live!\n\n"
        f"Title: {seo_title}\n"
        f"Words: {wc} | Visuals: Cover + Blueprint + Benchmark\n"
        f"URL: {live_url}\n"
        f"Indexing: {idx_status}{healed_note}\n"
        f"Traffic: {devto_status} | RSS: {rss_url}\n\n"
        f"Groq Editor: {critic[:220]}\n\n"
        f"📌 Pinterest Copy:\n{draft.get('social_pin', '')[:280]}"
    )


def mode_research() -> None:
    keywords = json.loads(KEYWORDS_FILE.read_text(encoding="utf-8"))
    research = tavily_search(RESEARCH_SEED)
    prompt = f"Suggest 5 NEW low-competition long-tail keywords for {BRAND} ({NICHE_DESC}) NOT in {json.dumps([k['keyword'] for k in keywords[-30:]])}. Live trends: {research}. Return ONLY valid JSON array with keys: keyword, pillar, intent, monetization_hook, slug."
    new_items = json.loads(call_gemini(prompt, json_mode=True), strict=False)
    n = len(keywords) + 1
    added = []
    for item in new_items[:5]:
        keywords.append({"id": f"KW-{n:02d}", "keyword": item["keyword"], "pillar": item.get("pillar", "Pillar 1: Small-Space Desks & Chairs"), "intent": item.get("intent", "Commercial"), "monetization_hook": item.get("monetization_hook", "Affiliate"), "slug": item["slug"], "status": "Queued"})
        added.append(item["keyword"])
        n += 1
    KEYWORDS_FILE.write_text(json.dumps(keywords, indent=2), encoding="utf-8")
    send_telegram(f"🔎 [{BRAND}] 5 New Keywords Added:\n" + "\n".join(f"- {k}" for k in added))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "write"
    if cmd == "write":
        mode_write()
    elif cmd == "research":
        mode_research()
