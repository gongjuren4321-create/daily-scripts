"""
将行情和新闻渲染为 HTML 邮件正文
"""
from __future__ import annotations

from datetime import datetime

from fetcher import NewsItem, Quote


def _fmt_price(q: Quote) -> str:
    if q.price is None:
        return "N/A"
    return f"{q.price:,.2f} {q.currency}"


def _fmt_volume(q: Quote) -> str:
    if q.volume is None:
        return "N/A"
    v = q.volume
    if v >= 1_000_000_00:
        return f"{v / 1_000_000_00:.2f} 亿"
    if v >= 1_000_000:
        return f"{v / 1_000_000:.2f} M"
    return f"{v:,}"


def _fmt_mktcap(q: Quote) -> str:
    if q.market_cap is None:
        return "N/A"
    m = q.market_cap
    if m >= 1e12:
        return f"{m / 1e12:.2f} T"
    if m >= 1e8:
        return f"{m / 1e8:.2f} 亿"
    return f"{m:,.0f}"


def _news_html(news: list[NewsItem]) -> str:
    if not news:
        return "<p style='color:#aaa;font-size:13px;'>暂无相关新闻</p>"
    items = []
    for n in news:
        pub = n.published.strftime("%m-%d %H:%M") if n.published else ""
        items.append(
            f'<li style="margin:4px 0;">'
            f'<a href="{n.url}" style="color:#2980b9;text-decoration:none;">{n.title}</a>'
            f'<span style="color:#aaa;font-size:12px;margin-left:8px;">{n.publisher} {pub}</span>'
            f"</li>"
        )
    return "<ul style='padding-left:18px;margin:6px 0;'>" + "".join(items) + "</ul>"


def render_html(
    hsi: Quote,
    results: list[tuple[Quote, list[NewsItem]]],
    generated_at: datetime | None = None,
) -> str:
    generated_at = generated_at or datetime.now()
    date_str = generated_at.strftime("%Y年%m月%d日 %H:%M")

    # ── 恒生指数卡片 ──────────────────────────────────────────
    hsi_sign = "▲" if (hsi.change_pct or 0) >= 0 else "▼"
    hsi_pct = f"{abs(hsi.change_pct):.2f}%" if hsi.change_pct is not None else "N/A"
    hsi_price = f"{hsi.price:,.2f}" if hsi.price else "N/A"
    hsi_color = hsi.color

    hsi_card = f"""
    <div style="background:#f0f4f8;border-radius:10px;padding:16px 24px;margin-bottom:24px;display:flex;align-items:center;gap:32px;">
      <div>
        <div style="font-size:13px;color:#666;">恒生指数</div>
        <div style="font-size:28px;font-weight:700;color:#222;">{hsi_price}</div>
      </div>
      <div style="font-size:22px;font-weight:600;color:{hsi_color};">{hsi_sign} {hsi_pct}</div>
      <div style="font-size:13px;color:#888;margin-left:auto;">数据时间：{date_str}</div>
    </div>
    """

    # ── 个股行情表 ────────────────────────────────────────────
    rows = []
    for q, _ in results:
        c = q.color
        rows.append(f"""
        <tr>
          <td style="padding:10px 12px;font-weight:600;">{q.name}</td>
          <td style="padding:10px 12px;color:#555;">{q.ticker}</td>
          <td style="padding:10px 12px;text-align:right;">{_fmt_price(q)}</td>
          <td style="padding:10px 12px;text-align:right;color:{c};font-weight:600;">{q.change_pct_str}</td>
          <td style="padding:10px 12px;text-align:right;color:#555;">{_fmt_volume(q)}</td>
          <td style="padding:10px 12px;text-align:right;color:#555;">{_fmt_mktcap(q)}</td>
        </tr>""")

    table = f"""
    <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:28px;">
      <thead>
        <tr style="background:#f7f9fb;color:#555;font-size:13px;">
          <th style="padding:10px 12px;text-align:left;border-bottom:2px solid #e2e8f0;">股票</th>
          <th style="padding:10px 12px;text-align:left;border-bottom:2px solid #e2e8f0;">代码</th>
          <th style="padding:10px 12px;text-align:right;border-bottom:2px solid #e2e8f0;">现价</th>
          <th style="padding:10px 12px;text-align:right;border-bottom:2px solid #e2e8f0;">涨跌幅</th>
          <th style="padding:10px 12px;text-align:right;border-bottom:2px solid #e2e8f0;">成交量</th>
          <th style="padding:10px 12px;text-align:right;border-bottom:2px solid #e2e8f0;">市值</th>
        </tr>
      </thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
    """

    # ── 新闻板块 ──────────────────────────────────────────────
    news_sections = []
    for q, news in results:
        news_sections.append(f"""
        <div style="margin-bottom:20px;">
          <h3 style="margin:0 0 8px;font-size:15px;color:#34495e;">{q.name} ({q.ticker})</h3>
          {_news_html(news)}
        </div>""")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>港股日报</title></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:720px;margin:0 auto;padding:24px;color:#222;">
  <h1 style="font-size:22px;color:#1a1a2e;margin-bottom:20px;">🇭🇰 港股日报｜{generated_at.strftime('%Y-%m-%d')}</h1>
  {hsi_card}

  <h2 style="font-size:16px;color:#34495e;margin-bottom:12px;">📊 恒指权重前十行情</h2>
  {table}

  <h2 style="font-size:16px;color:#34495e;margin-bottom:16px;">📰 个股最新新闻</h2>
  {"".join(news_sections)}

  <hr style="border:none;border-top:1px solid #eee;margin-top:32px;">
  <p style="font-size:12px;color:#aaa;text-align:center;">数据来源：Yahoo Finance｜生成时间：{date_str}</p>
</body>
</html>"""
    return html
