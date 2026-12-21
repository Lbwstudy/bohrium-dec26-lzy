# 覆盖与召回计算 (l15)

标准数据库集合：PubMed、Web of Science、Scopus、IEEE Xplore、arXiv、Embase。
偏倚说明：没有 PubMed/Embase 视为缺生物医学来源；没有 arXiv/IEEE 视为缺预印本与工程来源。
召回率 = 命中种子数 / 种子总数。匹配键：规范化 DOI（小写、去前缀）优先，否则标题去标点小写。
漏检种子逐条列出 id 与标题，便于补充检索词。
