# 名人 Skill

用 Vida、孙宇晨、憨巴龙王和熬鹰资本的公开记录分析一个具体问题。每套技能都有独立入口和语料卡。回答可以追到当事人在什么时候说过什么，也能对照后来发生了什么。

## 在 Antigravity 中使用

以本仓库根目录打开项目。在新对话输入下列命令之一，空格后写问题，也可以用中文点名人物。

| 命令 | 可以直接问的问题 |
| --- | --- |
| `/vida-perspective` | 根据公开复盘，Vida 在仍认为标的高估时为什么会退出？列出事前和事后记录。 |
| `/justin-sun-perspective` | 孙宇晨最初怎样描述稳定币转账？对照 TRON 的上线月份和钱包后来实际收取的费用。 |
| `/hanba-longwang` | 一笔现货和永续合约的对冲，方向上近乎中性，为什么仍可能亏在退出或分账户强平？ |
| `/aoying-capital` | ETH 已经拉升，怎么分辨踏空资金真在买补涨，还是一个没人接的冷门币？用河马案例给出触发和放弃条件。 |

也可以在同一个问题里点名两人，请他们各引用一条最接近的历史案例，再比较判断会在哪个条件下分歧。新场景的答案属于模型推演。每个技能目录都可以带着自己的 `references/` 单独使用。[Antigravity 技能说明](https://antigravity.google/docs/skills)

## 阅读语料

| 人物 | 技能 | 有日期、释义及核验方式的案例 | 更多来源 |
| --- | --- | --- | --- |
| Vida | [决策框架](.agents/skills/vida-perspective/SKILL.md) | [知乎、X、Telegram「投机之路」](.agents/skills/vida-perspective/references/corpus.json) | [知乎归档定位目录](.agents/skills/vida-perspective/references/catalog.json) |
| 孙宇晨 | [决策框架](.agents/skills/justin-sun-perspective/SKILL.md) | [署名信、演讲、访谈、产品承诺与事后对照](.agents/skills/justin-sun-perspective/references/corpus.json) | 第三方编目的[英文材料线索](https://github.com/0xquqi/sun-skill/blob/f34609682095665e37d283bd6fdf6e0c2fceb492/research/english-source-catalog.md)可用于进一步选题 |
| 憨巴龙王 | [决策框架](.agents/skills/hanba-longwang/SKILL.md) | [X、微博历史整理、多人对谈纪要](.agents/skills/hanba-longwang/references/corpus.json) | [本人署名的 X 归档定位目录](.agents/skills/hanba-longwang/references/catalog.json) |
| 熬鹰资本（@thankUcrypto） | [决策框架](.agents/skills/aoying-capital/SKILL.md) | [X、微博、访谈、币安直播与 WLFI 案例](.agents/skills/aoying-capital/references/corpus.json) | [四源定位目录](.agents/skills/aoying-capital/references/catalog.json) · [检索范围与缺口](.agents/skills/aoying-capital/references/sources.md) |

四套框架及案例释义由本项目编写。原来的 [16 条种子材料及第三方技能入口](research/seed-index.json) 保留了首次检索时的版本与出处。扩充后的 `corpus.json` 是使用和更新的入口，卡片 ID 可直接用于追问。大目录只存原帖定位、日期及检索标签，需要解释一条具体言论时，请打开相应行号阅读上下文。

本机 Antigravity 补查了「投机之路」中开仓到退出的连续记录，找到孙宇晨 2020 年的署名公开信，并从龙王的固定推文归档定位了他对自愿锁仓承诺的质疑。公开信最初只在搜索摘要中出现，入库前已复核原发全文和署名。[Vida 事前记录](https://vida.ceda.is/posts/240) · [退出复盘](https://vida.ceda.is/posts/241) · [孙宇晨公开信](https://medium.com/%40BitTorrent/an-open-letter-to-anyone-who-cares-to-read-d068ee5a3ce3) · [龙王归档行](https://github.com/zhulin025/dotyyds1234-skill/blob/cab8a24810e8b3f69dcd1c05b838e280dd89f9d5/憨巴龙王推特存档_dotyyds1234_202312_202605.md#L1549-L1558)

## 本地检索

在仓库根目录运行，使用 Python 3 标准库。

```sh
python3 scripts/corpus.py --person 憨巴龙王 基差
python3 scripts/corpus.py S18
python3 scripts/corpus.py --catalog --person Vida 创业
python3 scripts/corpus.py --person 熬鹰 WLFI
python3 scripts/corpus.py --catalog --person 熬鹰 RAVE 直播
python3 scripts/corpus.py --check
```

Vida 知乎归档可定位 564 个唯一原址，数字中包括回答、专栏和想法。憨巴龙王的 X 归档有 813 个帖子标题，其中 805 个的署名和原帖地址都对应本人。两份目录根据固定 Git 提交生成，标签由关键词匹配得出，适合发现待阅读的帖子。下载目录 `source` 指向的两个 Markdown 原文件后，可运行 `python3 scripts/build_catalogs.py --vida <知乎提取稿> --hanba <推文归档>` 复算。脚本会核对文件的 Git blob 指纹。

## 怎样判断证据

熬鹰的索引覆盖 3,420 条 X、943 条微博、56 场直播与 3 篇访谈。要复算，下载[固定版本 data 目录](https://github.com/suoha888/Trader-Archives/tree/8c9a19aa9e86333c0647ec37471aca2592c7554a/thankucrypto/data)中的 `thankucrypto_{tweets,weibo,binance_lives,articles_full}.json` 四个文件，运行 `python3 scripts/build_aoying_catalog.py <下载目录> <输出文件>`。索引只定位材料，不证明收益或账户归属。

每张卡的 `source_url` 指向已知原址，`evidence_url` 指向实际读到的证据。核验方式包括原发页（`original`）、存档（`archive`）、可回溯的嵌入或引述（`embedded`）及节目说明或纪要（`show-notes`）。人物的说法、项目方公告和第三方核验可以并列阅读。涉及盈亏、自述动机、用户数量时，材料只能支持发言者确实作过相应表述。

新增语料时，在对应技能的 `references/corpus.json` 追加一个新 ID、日期、自己的简短释义、已读证据链接与核验方式。保留旧 ID；遇到后续反转，把前后两篇关联起来。正文访问受限时可登记存档或可定位的转述，注明它实际保留了什么。引文与媒体仍归各自权利人。
