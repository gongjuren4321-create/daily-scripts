#!/usr/bin/env python3
"""
港股行情 + 新闻每日汇总邮件
用法：
  python main.py              # 拉取数据并发送邮件
  python main.py --preview    # 只生成 HTML，不发邮件（在浏览器打开预览）
"""
from __future__ import annotations

import argparse
import sys
import webbrowser
from datetime import datetime
from pathlib import Path

import config
from fetcher import fetch_all
from mailer import build_subject, send_email
from renderer import render_html


def main() -> None:
    parser = argparse.ArgumentParser(description="港股日报邮件")
    parser.add_argument("--preview", action="store_true", help="生成 HTML 预览，不发送邮件")
    args = parser.parse_args()

    print(f"[{datetime.now():%H:%M:%S}] 拉取数据中…")
    hsi, results = fetch_all(config.STOCKS, config.MAX_NEWS_PER_STOCK, config.HSI_TICKER)

    print(f"[{datetime.now():%H:%M:%S}] 恒生指数：{hsi.price} ({hsi.change_pct_str})")
    for q, news in results:
        print(f"  {q.name:<8} {q.ticker:<10} {q.price} {q.change_pct_str}  新闻 {len(news)} 条")

    html = render_html(hsi, results)

    if args.preview:
        out = Path("preview.html")
        out.write_text(html, encoding="utf-8")
        print(f"预览文件已生成：{out.resolve()}")
        webbrowser.open(out.resolve().as_uri())
        return

    # ── 检查配置 ──────────────────────────────────────────────
    if "your@gmail.com" in config.SENDER_EMAIL:
        print("\n⚠️  请先在 config.py 中填写真实的邮件账号和密码，再运行发送。")
        print("提示：如需预览效果，使用 --preview 参数。")
        sys.exit(1)

    subject = build_subject()
    print(f"[{datetime.now():%H:%M:%S}] 发送邮件：{subject} → {config.RECIPIENTS}")
    send_email(
        html_body=html,
        subject=subject,
        sender=config.SENDER_EMAIL,
        password=config.SENDER_PASSWORD,
        recipients=config.RECIPIENTS,
        smtp_host=config.SMTP_HOST,
        smtp_port=config.SMTP_PORT,
    )
    print(f"[{datetime.now():%H:%M:%S}] 邮件发送成功 ✓")


if __name__ == "__main__":
    main()
