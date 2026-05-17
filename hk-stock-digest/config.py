# ─── 邮件与股票配置 ─────────────────────────────────────────────
# 修改此文件后运行 main.py 即可

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587

# 发件人（Gmail 账号）
SENDER_EMAIL = "gongjuren4321@gmail.com"
# Gmail 应用专用密码（账号设置 → 安全 → 两步验证 → 应用密码）
SENDER_PASSWORD = "xxxx xxxx xxxx xxxx"

# 收件人列表
RECIPIENTS = ["gongjuren4321@gmail.com"]

# 恒生指数权重前 10（按权重降序，代码使用 Yahoo Finance 格式）
STOCKS = [
    ("0700.HK", "腾讯控股"),
    ("9988.HK", "阿里巴巴"),
    ("0939.HK", "建设银行"),
    ("1398.HK", "工商银行"),
    ("3690.HK", "美团"),
    ("0005.HK", "汇丰控股"),
    ("2318.HK", "中国平安"),
    ("0941.HK", "中国移动"),
    ("1299.HK", "友邦保险"),
    ("2628.HK", "中国人寿"),
]

# 每只股票最多显示几条新闻
MAX_NEWS_PER_STOCK = 3

# 恒生指数 ticker
HSI_TICKER = "^HSI"
