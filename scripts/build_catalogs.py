"""Build the two fixed-revision metadata catalogs from local Markdown files.

Usage: python3 scripts/build_catalogs.py --vida PATH_TO_EXTRACTED_MD --hanba PATH_TO_TWEETS_MD
"""

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDA = "https://github.com/superpilot69/vida-open-archive/blob/8b39b16f5db7fd1a253f9337362f3dcb9b864025/archive/vida_articles_extract/extracted.md"
HANBA = "https://github.com/zhulin025/dotyyds1234-skill/blob/cab8a24810e8b3f69dcd1c05b838e280dd89f9d5/憨巴龙王推特存档_dotyyds1234_202312_202605.md"
VIDA_SHA = "8f8a1f7c93ee27238bc1974b820162a74a0ed018"
HANBA_SHA = "89b69b49b3a0712e6fb4aeab8d071eb4cd5d3dff"

TOPICS = {
    "资金费与基差": ("资金费", "基差", "正溢价", "负溢价", "交割合约", "期现", "换月"),
    "套利": ("套利", "搬砖", "跨所", "对敲"),
    "容量与流动性": ("容量", "流动性", "深度", "滑点", "冲击成本", "成交量", "盘口"),
    "杠杆与风控": ("风险", "风控", "止损", "清算", "强平", "爆仓", "回撤", "保证金", "杠杆"),
    "仓位与退出": ("仓位", "套保", "对冲", "锁仓", "减仓", "出金", "止盈", "敞口"),
    "事件与复盘": ("公告", "复盘", "消息面", "消息驱动", "事件驱动", "新闻交易", "预期差"),
    "链上收益": ("挖矿", "质押", "年化", "借贷", "借币", "pendle", "defi", "apr", "apy"),
    "稳定币": ("稳定币", "脱锚", "脱铆", "usdc", "usdt", "usde", "usd1"),
    "打新与空投": ("打新", "空投", "白名单", "撸毛", "积分", "launchpad", "ico"),
    "量化与执行": ("程序", "脚本", "量化", "机器人", "api", "延迟", "自动化", "高频"),
    "期权": ("期权", "卖put", "买put", "隐含波动", "隐波", "卖call", "买call"),
    "创业与商业": ("创业", "轻资产", "供应商", "商业模式", "产品", "客户", "需求", "渠道"),
    "信息与学习": ("信息差", "技术差", "学习", "认知", "信息源", "培训", "研究"),
    "跨境与市场": ("跨境", "海外", "出海", "跨市场", "美股", "美联储", "汇率", "美元指数"),
    "比特币与以太坊": ("比特币", "以太坊", "btc", "eth", "以太币"),
    "心态与习惯": ("心态", "纪律", "耐心", "焦虑", "运气", "习惯", "自律", "睡眠"),
}

VIDA_HEADER = re.compile(r"^第\s*(\d+)\s*篇[:：]\s*(https://(?:www|zhuanlan)\.zhihu\.com/(?:answer|pin|p)/\d+)\s*$")
CREATED = re.compile(r"创建时间\s*[:：]\s*[（(]?\s*(\d{4}-\d{2}-\d{2})")
TWEET_HEADER = re.compile(r"^### .+? \(@([A-Za-z0-9_]+)\) - (\d{4}-\d{2}-\d{2})T")
TWEET_URL = re.compile(r"^\[Link to Tweet\]\((https://x\.com/dotyyds1234/status/\d+)\)\s*$")


def checked_lines(data, blob_sha):
    # A connector may omit the final LF or expose a CRLF blob as text with LF.
    normalized = data.replace(b"\r\n", b"\n")
    candidates = [normalized, normalized + b"\n"]
    candidates += [candidate.replace(b"\n", b"\r\n") for candidate in candidates]
    for candidate in candidates:
        header = b"blob " + str(len(candidate)).encode() + b"\0"
        if hashlib.sha1(header + candidate).hexdigest() == blob_sha:
            return candidate.decode("utf-8").replace("\r\n", "\n").split("\n")
    raise ValueError("输入与标注的固定提交不符。请使用相应 GitHub 原始 Markdown 文件。")


def tags(text):
    text = text.lower()
    scored = []
    for topic, terms in TOPICS.items():
        hits = sum(text.count(term) for term in terms)
        if hits:
            scored.append((topic, hits))
    return [topic for topic, _ in sorted(scored, key=lambda pair: -pair[1])[:4]]


def header_blocks(lines, pattern):
    markers = [(i, match.groups()) for i, line in enumerate(lines)
               for match in [pattern.match(line)] if match]
    for pos, (line_index, groups) in enumerate(markers):
        end = markers[pos + 1][0] if pos + 1 < len(markers) else len(lines)
        yield line_index + 1, groups, lines[line_index + 1:end]


def vida_catalog(lines):
    records = []
    for line, (_, url), block in header_blocks(lines, VIDA_HEADER):
        created = [m.group(1) for s in block for m in [CREATED.search(s)] if m]
        if len(created) > 1:
            raise ValueError(f"条目含多个创建时间：{url}")
        created_date = date.fromisoformat(created[0]).isoformat() if created else None
        content = " ".join(s for s in block if not (s.startswith(("## 第", "![")) or "创建时间" in s))
        records.append(dict(source_url=url, date=created_date, line=line, tags=tags(content)))
    return dict(source=VIDA, method="固定版 PDF 提取稿按「第 N 篇」和同一行的知乎原址定位。沿用提取稿对作品集的署名，未逐一回看现存知乎页面。跨页延续到下一篇标头，正文内的链接不算条目。日期取本条创建时间。原编号 1–566 缺 175、440，共 564 个唯一原址。line 是该标头在原始 Markdown 中从 1 起算的行号，可拼为 source#L{line}。标签按题目和正文关键词频次排名，至多四个，仅供检索。", records=records)


def hanba_catalog(lines):
    records = []
    for line, (author, created), block in header_blocks(lines, TWEET_HEADER):
        if author != "dotyyds1234":
            continue
        urls = [m.group(1) for s in block for m in [TWEET_URL.match(s)] if m]
        if len(urls) != 1:
            raise ValueError(f"署名与原帖链接不能一对一核对，行 {line}")
        content = " ".join(s for s in block if not s.startswith(("[Link to Tweet]", "*Replies:")))
        records.append(dict(source_url=urls[0], date=date.fromisoformat(created).isoformat(),
                            line=line, tags=tags(content)))
    return dict(source=HANBA, method="取固定 Markdown 内的原生帖子块，逐条按标题署名与结尾原帖链接的账号双重过滤。813 个帖子块保留 805 个，另 8 个为其他作者。日期取原时间戳的 UTC 日期。line 是标题在原始 Markdown 中从 1 起算的行号，可拼为 source#L{line}。正文关键词频次排名取前四个标签；没有可识别文字或关键词时标签为空。", records=records)


def write_catalog(name, catalog):
    records = catalog["records"]
    counts = Counter(r["source_url"] for r in records)
    if not records or any(value != 1 for value in counts.values()):
        raise ValueError(f"{name} 原帖索引为空或有重复")
    output = ROOT / ".agents" / "skills" / name / "references" / "catalog.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = ['{', '  "source": ' + json.dumps(catalog["source"], ensure_ascii=False) + ',',
             '  "method": ' + json.dumps(catalog["method"], ensure_ascii=False) + ',', '  "records": [']
    lines.extend("    " + json.dumps(record, ensure_ascii=False) + ("," if i < len(records)-1 else "")
                 for i, record in enumerate(records))
    lines.extend(["  ]", "}", ""])
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"{name}: {len(records)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vida", required=True, type=Path)
    parser.add_argument("--hanba", required=True, type=Path)
    args = parser.parse_args()
    vida = vida_catalog(checked_lines(args.vida.read_bytes(), VIDA_SHA))
    hanba = hanba_catalog(checked_lines(args.hanba.read_bytes(), HANBA_SHA))
    write_catalog("vida-perspective", vida)
    write_catalog("hanba-longwang", hanba)


if __name__ == "__main__":
    main()
