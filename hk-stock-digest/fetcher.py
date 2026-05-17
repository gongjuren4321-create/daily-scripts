"""
行情与新闻数据拉取
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import yfinance as yf


@dataclass
class Quote:
    ticker: str
    name: str
    price: Optional[float]
    change: Optional[float]       # 绝对变动
    change_pct: Optional[float]   # 百分比变动
    volume: Optional[int]
    market_cap: Optional[float]
    currency: str = "HKD"
    as_of: datetime = field(default_factory=datetime.now)

    @property
    def change_pct_str(self) -> str:
        if self.change_pct is None:
            return "N/A"
        sign = "▲" if self.change_pct >= 0 else "▼"
        return f"{sign} {abs(self.change_pct):.2f}%"

    @property
    def color(self) -> str:
        if self.change_pct is None:
            return "#888"
        return "#c0392b" if self.change_pct < 0 else "#27ae60"


@dataclass
class NewsItem:
    title: str
    url: str
    publisher: str
    published: Optional[datetime]


def fetch_quote(ticker: str, name: str) -> Quote:
    t = yf.Ticker(ticker)
    info = t.fast_info

    price = getattr(info, "last_price", None)
    prev_close = getattr(info, "previous_close", None)

    change = None
    change_pct = None
    if price is not None and prev_close:
        change = price - prev_close
        change_pct = change / prev_close * 100

    volume = getattr(info, "three_month_average_volume", None)
    try:
        volume = getattr(info, "last_volume", volume)
    except Exception:
        pass

    market_cap = getattr(info, "market_cap", None)
    currency = getattr(info, "currency", "HKD") or "HKD"

    return Quote(
        ticker=ticker,
        name=name,
        price=price,
        change=change,
        change_pct=change_pct,
        volume=volume,
        market_cap=market_cap,
        currency=currency,
    )


def fetch_news(ticker: str, max_items: int = 3) -> list[NewsItem]:
    t = yf.Ticker(ticker)
    items: list[NewsItem] = []
    try:
        raw = t.news or []
    except Exception:
        return items

    for article in raw[:max_items]:
        # yfinance 返回结构在不同版本略有差异，做兼容处理
        content = article.get("content", {})
        title = (
            content.get("title")
            or article.get("title")
            or ""
        )
        url = (
            content.get("canonicalUrl", {}).get("url")
            or content.get("clickThroughUrl", {}).get("url")
            or article.get("link")
            or "#"
        )
        publisher = (
            content.get("provider", {}).get("displayName")
            or article.get("publisher")
            or "Unknown"
        )
        pub_ts = article.get("providerPublishTime") or content.get("pubDate")
        published = None
        if pub_ts:
            try:
                if isinstance(pub_ts, (int, float)):
                    published = datetime.fromtimestamp(pub_ts)
                else:
                    published = datetime.fromisoformat(str(pub_ts)[:19])
            except Exception:
                pass

        if title:
            items.append(NewsItem(title=title, url=url, publisher=publisher, published=published))

    return items


def fetch_hsi(ticker: str = "^HSI") -> Quote:
    return fetch_quote(ticker, "恒生指数")


def fetch_all(stocks: list[tuple[str, str]], max_news: int, hsi_ticker: str) -> tuple[Quote, list[tuple[Quote, list[NewsItem]]]]:
    hsi = fetch_hsi(hsi_ticker)
    results: list[tuple[Quote, list[NewsItem]]] = []
    for t, name in stocks:
        quote = fetch_quote(t, name)
        news = fetch_news(t, max_news)
        results.append((quote, news))
        time.sleep(0.3)   # 避免请求过快
    return hsi, results
