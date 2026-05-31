#!/usr/bin/env python3
"""
GitHub 周榜 Top 5 — 获取近一周星标增加最多的项目
用法：
  python main.py              # 打印结果到终端
  python main.py --preview    # 生成 HTML 预览并在浏览器打开
"""
from __future__ import annotations

import argparse
import webbrowser
from dataclasses import dataclass
from pathlib import Path

import requests
from bs4 import BeautifulSoup


TRENDING_URL = "https://github.com/trending?since=weekly"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


@dataclass
class Repo:
    name: str
    description: str
    url: str
    stars_this_week: str
    language: str


def fetch_trending(limit: int = 5) -> list[Repo]:
    resp = requests.get(TRENDING_URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    articles = soup.select("article.Box-row")

    repos: list[Repo] = []
    for article in articles[:limit]:
        # 仓库名称和链接
        h2 = article.select_one("h2 a")
        rel_path = h2["href"].strip() if h2 else ""
        name = rel_path.lstrip("/")
        url = f"https://github.com{rel_path}"

        # 描述
        p = article.select_one("p")
        description = p.get_text(strip=True) if p else ""

        # 编程语言
        lang_span = article.select_one("[itemprop='programmingLanguage']")
        language = lang_span.get_text(strip=True) if lang_span else "—"

        # 本周新增星标
        stars_span = article.select_one("span.d-inline-block.float-sm-right")
        stars_this_week = stars_span.get_text(strip=True) if stars_span else "N/A"

        repos.append(Repo(name=name, description=description, url=url,
                          stars_this_week=stars_this_week, language=language))

    return repos


def render_html(repos: list[Repo]) -> str:
    rows = ""
    for i, r in enumerate(repos, 1):
        rows += f"""
        <tr>
          <td style="text-align:center;font-weight:bold;">{i}</td>
          <td><a href="{r.url}" target="_blank">{r.name}</a></td>
          <td>{r.description or "—"}</td>
          <td style="text-align:center;">{r.language}</td>
          <td style="text-align:center;color:#e3b341;font-weight:bold;">{r.stars_this_week}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="utf-8">
  <title>GitHub Weekly Trending Top 5</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
           max-width: 900px; margin: 40px auto; padding: 0 20px; color: #24292f; }}
    h1 {{ font-size: 1.5rem; border-bottom: 1px solid #d0d7de; padding-bottom: 8px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 16px; }}
    th {{ background: #f6f8fa; padding: 8px 12px; text-align: left;
          border: 1px solid #d0d7de; font-size: 0.85rem; }}
    td {{ padding: 8px 12px; border: 1px solid #d0d7de; font-size: 0.9rem;
          vertical-align: top; }}
    tr:nth-child(even) td {{ background: #f6f8fa; }}
    a {{ color: #0969da; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>⭐ GitHub 近一周星标增加最多的 Top 5</h1>
  <table>
    <thead>
      <tr>
        <th>#</th><th>项目</th><th>描述</th><th>语言</th><th>本周新增 ⭐</th>
      </tr>
    </thead>
    <tbody>{rows}
    </tbody>
  </table>
</body>
</html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description="GitHub 周榜 Top 5")
    parser.add_argument("--preview", action="store_true", help="生成 HTML 预览，在浏览器打开")
    args = parser.parse_args()

    print("正在抓取 GitHub 周榜数据…")
    repos = fetch_trending(limit=5)

    print()
    for i, r in enumerate(repos, 1):
        print(f"{'─' * 60}")
        print(f"  #{i}  {r.name}  ⭐ {r.stars_this_week}")
        print(f"  {r.url}")
        print(f"  {r.description or '（暂无描述）'}")
    print(f"{'─' * 60}")

    if args.preview:
        html = render_html(repos)
        out = Path("preview.html")
        out.write_text(html, encoding="utf-8")
        print(f"预览文件已生成：{out.resolve()}")
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
