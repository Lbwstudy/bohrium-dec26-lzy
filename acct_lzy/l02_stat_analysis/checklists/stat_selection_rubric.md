# 统计检验选型与效应量报告规范 (l02)

## 检验路径
1. 正态性（Shapiro-Wilk, p > 0.05）+ 方差齐性（Levene, p > 0.05）-> 独立样本 t 检验 / 单因素 ANOVA；
2. 不满足前提 -> Mann-Whitney U / Kruskal-Wallis；
3. 多重比较 -> Benjamini-Hochberg FDR 或 Bonferroni 校正；
4. 必报指标：检验统计量、自由度、校正后 p 值、效应量（Cohen's d / η²）及 95% CI。
