"""Daily: put the newest Substack essay in the first card. Changes nothing if the feed cannot be read."""
import email.utils, html, re, subprocess

PINNED = ["be1", "lost-on-purpose", "still-on-purpose", "here-and-now", "on-being-daddy"]
PAGE = "public/index.html"

feed = subprocess.run(["curl", "-sfL", "--max-time", "30", "https://typebe.substack.com/feed"],
                      check=True, capture_output=True, text=True).stdout
for item in re.findall(r"<item>(.*?)</item>", feed, re.S):
    url = re.search(r"<link>(.*?)</link>", item).group(1)
    slug = url.rsplit("/", 1)[1]
    if slug not in PINNED:
        break
else:
    raise SystemExit("no essay found")
assert re.fullmatch(r"https://typebe\.substack\.com/p/[a-z0-9-]+", url), url
img = html.unescape(re.search(r'<enclosure url="(.*?)"', item).group(1))
assert re.match(r"https://(substackcdn\.com|substack-post-media\.s3\.amazonaws\.com)/", img), img
title = html.unescape(re.search(r"<title><!\[CDATA\[(.*?)\]\]>", item, re.S).group(1)).strip()
title = re.sub("\\s*[\u2013\u2014]\\s*", ", ", title)
date = email.utils.parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", item).group(1)).strftime("%b %Y")

page = open(PAGE, encoding="utf-8").read()
card = re.search(r"<a [^>]*data-latest [^>]*>.*?</a>", page, re.S)
assert card, "latest card not found"
new = card.group(0)
if f'href="{url}"' in new:
    raise SystemExit(0)
new = re.sub(r'href="[^"]*"', lambda m: f'href="{url}"', new, count=1)
new = re.sub(r'src="[^"]*"', lambda m: f'src="{html.escape(img)}"', new, count=1)
parts = iter([html.escape(title), date + " \u2197"])
new, n = re.subn(r"(<span[^>]*>)[^<]*(</span>)", lambda m: m.group(1) + next(parts) + m.group(2), new)
assert n == 2
open(PAGE, "w", encoding="utf-8").write(page[:card.start()] + new + page[card.end():])
print("new essay:", title)
