"""Build a locator-only index from the four pinned public Trader-Archives exports."""

import argparse
import hashlib
import json
import re
from pathlib import Path


BASE = "https://github.com/suoha888/Trader-Archives/blob/8c9a19aa9e86333c0647ec37471aca2592c7554a/thankucrypto/"
BLOBS = {
    "tweets": "2afdb828af304a9cd8b5da9204a86d2fbbca78b4",
    "weibo": "7e3ae7c818f35cd031ce6e4ce123ec439604912b",
    "binance_lives": "8d47fb949b5b4522fcfe9112380532a50edfc00b",
    "articles_full": "05befbded17b592fa0683b49beb47bdd85a9ad9c",
}
INTERVIEWS = {
    "int-01": "01_okx_interview_20250624.md",
    "int-02": "02_binance_radio_20250718.md",
    "int-03": "03_okx_revisit_20251013.md",
}
TERMS = re.compile(r"(?<![a-z0-9])(?:BTC|ETH|BCH|BSV|DOGE|PEPE|MOODENG|PEOPLE|SNDK|MU|NVDA|WLFI|USD1|ZEC|RAVE|HYPE|ASTER|IBIT|SLERF|DXY|WLD|MA120|ADL)(?![a-z0-9])|大饼|以太|美光|英伟达|河马|补涨|突破|回撤|出金|止损|带单|滑点|资金费率|强平|爆仓|换手|存储|财报|清算|美股|主线|分批", re.I)


def build(directory):
    records = []
    sources = {}
    for kind, expected in BLOBS.items():
        filename = f"thankucrypto_{kind}.json"
        raw = (directory / filename).read_bytes()
        if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != expected:
            raise ValueError(f"{filename} 不是指定版本")
        data = json.loads(raw)
        if kind in ("tweets", "weibo"):
            sources[kind] = BASE + "data/" + filename
            lines = {match[1].decode(): number for number, line in enumerate(raw.splitlines(), 1)
                     if (match := re.match(rb'^    "id": "([^"]+)",', line))}
        for item in data["items"] if kind == "binance_lives" else data:
            date = (item.get("date") or item.get("date_cn"))[:10]
            key, line = kind, 1
            if kind == "tweets":
                line = lines[item["id"]]
                url = item["tweetUrl"]
                if url.casefold() != f"https://x.com/thankucrypto/status/{item['id']}":
                    raise ValueError(f"意外的推文归属：{url}")
                tags = ["X", item["domainName"], item["topicTitle"]]
            elif kind == "weibo":
                line = lines[item["id"]]
                url = f"{sources[kind]}#L{line}"
                tags = ["微博", item["category"], item["id"]]
                if item.get("dateApprox"):
                    tags.append("约" + date[:7])
                    date = None
            elif kind == "articles_full":
                key = item["id"]
                sources[key] = BASE + "docs/interviews/" + INTERVIEWS[key]
                url, tags = item["url"], ["访谈", item["source"], item["title"]]
            else:
                key = item["contentId"]
                sources[key] = BASE + item["doc_path"]
                url, tags = item["replay_page_url"], ["直播", *item["focus_symbols"]]
            tags.extend(term.upper() for term in TERMS.findall(item.get("text", "")))
            records.append(dict(date=date, source_url=url, archive=key, line=line, tags=list(dict.fromkeys(tags))))
    return dict(source=BASE + "README.md", sources=sources, records=records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="包含四份 thankucrypto_*.json 的目录")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    catalog = build(args.directory)
    args.output.write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")).replace(
        '},{"date":', '},\n{"date":') + "\n", encoding="utf-8")
