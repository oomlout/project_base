"""Use fixed paper units and the same identifiers on the label and drawing."""

from html import escape
from oomp_labels import digest_for, printed_codes

# Character advances in 1/2048 em, Arial Narrow Bold, printable ASCII from space.
# This keeps offline SVG layout deterministic without installing a font engine.
ADVANCES = (
    467, 559, 797, 934, 934, 1493, 1212, 399, 559, 559, 653, 981, 467, 559, 467, 467,
    934, 934, 934, 934, 934, 934, 934, 934, 934, 934, 559, 559, 981, 981, 981, 1026,
    1638, 1212, 1212, 1212, 1212, 1120, 1026, 1307, 1212, 467, 934, 1212, 1026, 1399, 1212, 1307,
    1120, 1307, 1212, 1120, 1026, 1212, 1120, 1585, 1120, 1120, 1026, 559, 467, 559, 981, 934,
    559, 934, 1026, 934, 1026, 934, 559, 1026, 1026, 467, 467, 934, 467, 1493, 1026, 1026,
    1026, 1026, 653, 934, 559, 1026, 934, 1307, 934, 934, 840, 653, 471, 653, 981,
)


def width(text, size):
    return sum(ADVANCES[ord(c)-32] if " " <= c <= "~" else 2048 for c in text) * size / 2048


def fit(text, size, available=34.5):
    size = min(size, available / width(text, 1))
    if size < 1.65:
        raise ValueError("Shorten the text for a readable drawer label")
    return size


def identity(part_id, word_count=4):
    if word_count not in (3, 4):
        raise ValueError("Use three or four BIP39 words")
    code = digest_for(part_id)[:6].upper()
    phrase = printed_codes({"id": part_id})[1].split("_")
    return code, " ".join(phrase[:word_count])


def action(part_id, heading, package, primary, details, size="1_5x1", word_count=4):
    if len(details) > 3 or any(not isinstance(t, str) or not t.strip() or not t.isprintable()
                               for t in [heading, package, primary, *details]):
        raise ValueError("Use single printable lines and at most three details")
    code, phrase = identity(part_id, word_count)
    scale = {"1_5x1": 1, "3x2": 2}[size]
    w, h = 38.1*scale, 25.4*scale

    def text(key, value, y, height, *, right=False, white=False):
        start = 'x="36.3" text-anchor="end"' if right else 'x="1.8"'
        fill = ' fill="#ffffff"' if white else ""
        return f'<text id="{key}" {start} y="{y:g}" font-size="{height:g}"{fill}>{escape(value)}</text>'

    title_size = fit(heading, 2.55, 21.5)
    package_size = fit(package, 2.1, 34.5 - width(heading, title_size) - 1.2)
    word_size = fit(phrase, 2.85, 34.5 - width(code, 2.85) - 1.5)
    rows = "".join(text(f"detail-{i+1}", v, 15.4+i*2.7, fit(v, 2.15 if i else 2.3))
                   for i, v in enumerate(details))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}">
<title>{escape(primary)} · {phrase} · {code}</title>
<g transform="scale({scale})" font-family="Arial Narrow, sans-serif" font-weight="700" fill="#000000">
<rect width="38.1" height="25.4" fill="#ffffff"/>
<rect x="0.8" y="0.8" width="36.5" height="4.3" rx="0.5"/>
{text("component-type", heading, 3.95, title_size, white=True)}
{text("package", package, 3.9, package_size, right=True, white=True)}
{text("primary-1", primary, 11.5, fit(primary, 6.2))}
{rows}
<path d="M1.8 21.8H36.3" stroke="#000000" stroke-width="0.22"/>
{text("bip39", phrase, 24.2, word_size)}
{text("md5-6", code, 24.2, 2.85, right=True)}
</g></svg>"""


def preview(result):
    return result
