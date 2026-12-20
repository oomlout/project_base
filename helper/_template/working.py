from html import escape


def action(text):
    if not text.strip() or len(text.splitlines()) != 1 or not text.isprintable():
        raise ValueError("Provide one printable line")
    size = min(28, 240 / len(text))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 160">
    <rect x="12" y="30" width="296" height="100" rx="18" fill="#c8f7dc"/>
    <text x="160" y="86" font-family="sans-serif" font-weight="bold" text-anchor="middle"
          font-size="{size}" fill="#2d3748">{escape(text)}</text></svg>"""


def preview(result):
    return result
