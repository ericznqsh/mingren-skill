"""Search the local source cards or check their required fields and identifiers."""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


SKILLS = Path(__file__).resolve().parents[1] / ".agents" / "skills"
LEVELS = {"original", "archive", "embedded", "show-notes"}


def https_url(value):
    if not isinstance(value, str):
        return False
    parts = urlsplit(value)
    return parts.scheme == "https" and bool(parts.netloc)


def load_corpora():
    folders = sorted(path.parent for path in SKILLS.glob("*/SKILL.md"))
    if not folders:
        raise ValueError("找不到项目技能")
    seen = set()
    corpora = []
    for folder in folders:
        data = json.loads((folder / "references" / "corpus.json").read_text(encoding="utf-8"))
        person = data["person"]
        if not data["records"]:
            raise ValueError(f"{folder.name} 的语料库为空")
        for record in data["records"]:
            identifier = record["id"]
            if not identifier or identifier in seen:
                raise ValueError(f"{person} 的记录编号为空或重复：{identifier}")
            seen.add(identifier)
            try:
                date.fromisoformat(record["date"])
                for field in ("platform", "topic", "summary"):
                    if not isinstance(record[field], str) or not record[field].strip():
                        raise ValueError(f"{field} 为空")
                if record["verification"] not in LEVELS:
                    raise ValueError("未知核验方式")
                if not https_url(record["evidence_url"]):
                    raise ValueError("缺少可定位的证据链接")
                if record["source_url"] is not None and not https_url(record["source_url"]):
                    raise ValueError("原址格式错误")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"{person} {identifier}：{exc}") from exc
        corpora.append((person, folder.name, data["records"]))
    return corpora


def load_catalog(skill):
    path = SKILLS / skill / "references" / "catalog.json"
    if not path.exists():
        return None
    catalog = json.loads(path.read_text(encoding="utf-8"))
    if not https_url(catalog["source"]):
        raise ValueError(f"{skill} 缺少归档源")
    seen = set()
    for row in catalog["records"]:
        if "archive" in row and not https_url(catalog["sources"][row["archive"]]):
            raise ValueError(f"{skill} 缺少分来源归档地址")
        link = row["source_url"]
        if not https_url(link) or link in seen or row["line"] < 1:
            raise ValueError(f"{skill} 归档定位无效或重复：{link}")
        seen.add(link)
        if row["date"] is not None:
            date.fromisoformat(row["date"])
        if not isinstance(row["tags"], list):
            raise ValueError(f"{skill} 检索标签格式错误：{link}")
    return catalog


def main():
    cli = argparse.ArgumentParser(description="查询人物语料卡。多个关键词需同时匹配。")
    cli.add_argument("terms", nargs="*", help="关键词或语料 ID")
    cli.add_argument("--person", help="人物名或技能目录名")
    cli.add_argument("--check", action="store_true", help="校验全部语料并显示数量")
    cli.add_argument("--catalog", action="store_true", help="按标签、日期或原帖地址查归档目录")
    args = cli.parse_args()
    corpora = load_corpora()
    if args.check:
        for person, skill, records in corpora:
            catalog = load_catalog(skill)
            counts = f"，{len(catalog['records'])} 条归档定位" if catalog else ""
            print(f"{person}  {len(records)} 张语料卡{counts}")
        return
    terms = [term.casefold() for term in args.terms]
    found = False
    for person, skill, records in corpora:
        if args.person and args.person.casefold() not in f"{person} {skill}".casefold():
            continue
        if args.catalog:
            catalog = load_catalog(skill)
            if not catalog:
                continue
            for entry in catalog["records"]:
                label = " ".join(entry["tags"])
                searchable = f"{entry['date']} {label} {entry['source_url']}".casefold()
                if all(term in searchable for term in terms):
                    print(f"{person}  {entry['date'] or '日期待核'}  {label}\n  {entry['source_url']}")
                    archive = catalog.get("sources", {}).get(entry.get("archive"), catalog["source"])
                    print(f"  {archive}#L{entry['line']}")
                    found = True
            continue
        for row in records:
            searchable = " ".join(str(row[key]) for key in ("id", "date", "platform", "topic", "summary"))
            if all(term in searchable.casefold() for term in terms):
                print(f"{row['id']}  {person}  {row['date']}  {row['topic']}")
                print(f"  {row['summary']}\n  {row['evidence_url']}")
                found = True
    if not found:
        print("没有匹配的语料。", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, TypeError, ValueError) as error:
        sys.exit(f"语料检查失败：{error}")
