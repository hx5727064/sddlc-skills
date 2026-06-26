"""Sanitize unicode chars that break GBK console"""
import sys
sys.path.insert(0, r'C:\Users\黄旭\Documents\软件开发项目流程梳理\demo')

path = r'C:\Users\黄旭\Documents\软件开发项目流程梳理\demo\demo_crew.py'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace ALL common Unicode symbols that GBK can't handle
replacements = {
    '\u2705': '[OK]', '\u274c': '[NO]', '\u26a0': '[WARN]',
    '\u2714': '[OK]', '\u2716': '[BAD]',
    '\u2192': '->', '\u2190': '<-', '\u2191': '^', '\u2193': 'v',
    '\u2022': '*', '\u2026': '...',
    '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"',
    '\u2014': '--', '\u2013': '-',
    '\u00a0': ' ', '\u00b7': '*',
    '\u25cf': '*', '\u25cb': 'o', '\u2605': '*', '\u2606': '*',
    '\u2728': '*', '\u2b50': '*',
    '\ufe0f': '',  # variation selector
    '\u00a9': '(c)', '\u00ae': '(r)',
    '\u2122': '(tm)',
    '\u25b6': '>', '\u25c0': '<',
    '\u25bc': 'v', '\u25b2': '^',
    # box-drawing that might fail
    '\u2500': '-', '\u2502': '|', '\u250c': '+', '\u2510': '+',
    '\u2514': '+', '\u2518': '+', '\u251c': '+', '\u2524': '+',
    '\u252c': '+', '\u2534': '+', '\u253c': '+',
    '\u2550': '=', '\u2551': '|', '\u2554': '+', '\u2557': '+',
    '\u255a': '+', '\u255d': '+', '\u2560': '+', '\u2563': '+',
    '\u2566': '+', '\u2569': '+', '\u256c': '+',
    '\u2588': '#', '\u2584': '_', '\u258c': '|', '\u2590': '|',
    '\u2591': '#', '\u2592': '#', '\u2593': '#',
}

for old, new in replacements.items():
    content = content.replace(old, new)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

# Verify
import unicodedata
problematic = set()
for ch in content:
    cp = ord(ch)
    if cp > 127:
        cat = unicodedata.category(ch)
        # CJK chars are OK
        if not ('\u4e00' <= ch <= '\u9fff' or '\u3000' <= ch <= '\u303f' or '\uff00' <= ch <= '\uffef'):
            # Check if this specific char can be encoded in GBK
            try:
                ch.encode('gbk')
            except:
                problematic.add((hex(cp), ch))

if problematic:
    print(f"Still problematic: {len(problematic)}")
    for cp, ch in sorted(problematic):
        print(f"  {cp} = {repr(ch)}")
else:
    print("All good! No more problematic unicode chars.")
