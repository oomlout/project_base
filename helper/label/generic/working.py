from html import escape
from oomp_labels import digest_for, printed_codes


def action(text, part_id=None):
    if not text.strip() or len(text.splitlines()) != 1 or not text.isprintable():
        raise ValueError("Provide one printable line")
    identity = text if part_id is None else part_id
    code = digest_for(identity)[:6].upper()
    words = printed_codes(dict(id=identity))[1].replace("_", " ")
    size = min(28, 240 / len(text))
    word_size = min(14, 300 / len(words))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 160">
    <rect x="12" y="30" width="296" height="100" rx="5" fill="white" stroke="black" stroke-width="2"/>
    <text x="160" y="77" font-family="sans-serif" font-weight="bold" text-anchor="middle"
          font-size="{size}">{escape(text)}</text>
    <path d="M22 96H298" stroke="black"/>
    <g font-family="Consolas, monospace">
    <text id="bip39" x="22" y="117" font-size="{word_size}">{words}</text>
    <text id="md5-6" x="298" y="117" text-anchor="end" font-size="14" font-weight="bold">{code}</text>
    </g></svg>"""


def preview(result):
    return result
