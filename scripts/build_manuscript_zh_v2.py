# -*- coding: utf-8 -*-
"""Build Manuscript_zh_v2_中国安全科学学报.md from v1 by applying gate-B P1 (9 items),
P2 items and the two recorded observations. Prints hashes and abstract length stats.
"""
import hashlib
import io
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

BASE = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-LFS教育梯度"
SRC = BASE + r"\Manuscript_zh_v1_中国安全科学学报.md"
DST = BASE + r"\Manuscript_zh_v2_中国安全科学学报.md"

t = io.open(SRC, encoding="utf-8").read()
applied = []


def rep(tag, old, new):
    global t
    n = t.count(old)
    assert n == 1, (tag, n, old[:70])
    t = t.replace(old, new)
    applied.append(tag)


rep("header", "> 中文投稿稿 v1（《中国安全科学学报》格式源稿）", "> 中文投稿稿 v2（《中国安全科学学报》格式源稿）")

cn_new = (
    "【目的】描述欧洲自报工伤的受教育程度、就业身份与非典型工时梯度。"
    "【方法】基于Eurostat欧盟劳动力调查2007、2013与2020年三轮工伤专项模块，"
    "以15—64岁男女合计为主口径，同国配对比较ED0-2对ED5-8、SAL对SELF、USU对NVR的差异，"
    "采用国家整群bootstrap、Wilson区间与符号检验，并做旗标敏感性与ESAW对照。"
    "【结果】2020年21个教育配对国低教育报告工伤比例全部高于高等教育（21/21，100%），"
    "中位差2.1个百分点，中位比2.449。"
    "三年USU高于NVR的国家比例为100%、96.00%与96.15%（2020年25/26国，中位差1.15个百分点）。"
    "EU27合计三年雇员高于自雇者，同国配对仅7/19（36.84%）国家雇员高于自雇者。"
    "2020年LFS自报百分比为ESAW非致死率换算值的2.434倍。"
    "【结论】受教育程度与通常非典型工时梯度在可得配对国中方向一致，"
    "2020年教育单元全部带b或bu断点旗标，跨波收窄仅作探索性描述，就业身份在合计与国家分布间方向相反。"
)
cn_old = re.search(r"## 摘要\n\n(.*?)\n\n\*\*关键词", t, re.S).group(1)
rep("cn_abstract", cn_old, cn_new)

rep(
    "cn_keywords",
    "**关键词：** 安全工程，职业伤害，受教育程度，就业身份，非典型工时，欧洲劳动力调查",
    "**关键词：** 职业伤害，安全工程，受教育程度，就业身份，非典型工时，欧洲劳动力调查",
)

en_new = (
    "**Purpose:** To describe educational, employment-status and atypical-working-time gradients in self-reported "
    "work-related injuries in Europe, and to compare self-reported and administrative magnitudes. "
    "**Methods:** Three public summary tables from the 2007, 2013 and 2020 EU Labour Force Survey (EU-LFS) ad hoc "
    "modules (hsw_ac1, hsw_ac8 and hsw_ac11) were analysed for persons aged 15–64 and both sexes combined. "
    "Within-country paired contrasts compared low (ED0-2) with high (ED5-8) education, employees (SAL) with the "
    "self-employed (SELF), and usually (USU) with never (NVR) atypical working time. Median differences and ratios "
    "were reported with country-cluster bootstrap intervals (10,000 resamples, seed 20261226), Wilson intervals and "
    "exact two-sided sign tests. Flag sensitivity, sex stratification, age sensitivity and a country-level comparison "
    "with the European Statistics on Accidents at Work (ESAW) non-fatal incidence rate were performed. "
    "**Results:** In 2020 all 21 paired countries had a higher self-reported injury percentage among low-educated than "
    "high-educated persons (21/21, 100%, Wilson 95% interval 0.845–1.000), with a median difference of 2.1 percentage "
    "points (IQR 1.1–2.5, bootstrap 1.1–2.4) and a median ratio of 2.449 (1.913–2.750); the direction was also "
    "23/23 and 21/21 in 2007 and 2013. The share of countries with USU above NVR was 100%, 96.00% and 96.15% across "
    "the three waves (25/26 and a median difference of 1.15 percentage points in 2020). The EU27 aggregate showed "
    "higher values for employees in all three waves, whereas only 7/19 paired countries (36.84%) had employees above "
    "the self-employed. In 2020 the median ratio of the LFS self-reported percentage to the implied ESAW non-fatal "
    "percentage was 2.434 (IQR 1.365–4.367). "
    "**Conclusions:** Educational and usual atypical-working-time gradients were directionally consistent among "
    "available paired countries, although all 2020 education cells carried b or bu break-in-series flags and "
    "cross-wave narrowing is exploratory; employment-status direction differed between the EU27 aggregate and the "
    "country distribution."
)
en_old = re.search(r"## Abstract\n\n(.*?)\n\n\*\*Keywords", t, re.S).group(1)
rep("en_abstract", en_old, en_new)

rep(
    "en_keywords",
    "**Keywords:** Safety engineering; Occupational injury; Educational attainment; Employment status; Atypical working time; European Labour Force Survey",
    "**Keywords:** Occupational injury; Safety engineering; Educational attainment; Employment status; Atypical working time; European Labour Force Survey",
)

rep(
    "P1-1_coverage_1_1",
    "国家覆盖方面，hsw_ac1的TOTAL（性别合计，15—64岁）在2007年覆盖30国（缺瑞士与土耳其）、2013年29国（缺德国、荷兰与冰岛）、2020年30国（缺英国与土耳其）。教育配对定义为同一年同一国家的ED0-2与ED5-8同时非空，配对国数为23、21与21国。2020年缺任一教育分组的11个国家为保加利亚、爱沙尼亚、克罗地亚、拉脱维亚、立陶宛、马耳他、罗马尼亚、斯洛文尼亚、斯洛伐克、英国与土耳其，其中爱沙尼亚、拉脱维亚与斯洛文尼亚仅有ED5-8，马耳他与罗马尼亚仅有ED0-2。hsw_ac8的SAL与SELF配对国数为24、24与19国，hsw_ac11的USU与NVR配对国数为25、25与26国。",
    "国家覆盖方面，hsw_ac1的TOTAL（性别合计，15—64岁）在2007年覆盖30国（缺瑞士与土耳其）、2013年29国（缺德国、荷兰与冰岛）、2020年30国（缺英国与土耳其，二者在2020年表内无数据）。教育配对定义为同一年同一国家的ED0-2与ED5-8同时非空，三轮配对国数为23、21与21国。以2020年为例，TOTAL覆盖的30国中9国缺ED0-2或ED5-8任一教育分组，为保加利亚、爱沙尼亚、克罗地亚、拉脱维亚、立陶宛、马耳他、罗马尼亚、斯洛文尼亚与斯洛伐克，其中爱沙尼亚、拉脱维亚与斯洛文尼亚仅有ED5-8，马耳他与罗马尼亚仅有ED0-2，保加利亚、克罗地亚、立陶宛与斯洛伐克两组均缺。其余21国的ED0-2、ED3_4与ED5-8均齐备并构成教育配对，30减9等于21，未做插补。按32国全口径，2020年缺任一教育分组的国家共11国，另含不在2020年TOTAL覆盖内的英国与土耳其。hsw_ac8的SAL与SELF配对国数为24、24与19国，hsw_ac11的USU与NVR配对国数为25、25与26国。",
)

rep(
    "P1-3_tie_rule_1_2",
    "方向一致性另用精确双侧符号检验，按二项分布枚举并截断在1。",
    "方向一致性另用精确双侧符号检验，按二项分布枚举并截断在1，持平国家不进入符号检验，有效n为非持平配对数并在相关正文与表注同时报告。",
)

rep(
    "P2-4_strobe_13c_1_3",
    "本文是Eurostat公开汇总统计的描述性生态分析，按STROBE声明报告[17]。样本覆盖、旗标、缺失与排除在1.1节与2.1节报告。",
    "本文是Eurostat公开汇总统计的描述性生态分析，按STROBE声明报告[17]。研究以国家年为分析单元，不存在个体层面的纳入与排除流程，故不绘制受试者流程图（STROBE 13c）。样本覆盖、旗标、缺失与排除在1.1节与2.1节报告。",
)

rep(
    "P1-1_coverage_2_1",
    "2020年11国缺ED0-2或ED5-8任一教育分组。",
    "2020年TOTAL覆盖的30国中9国缺ED0-2或ED5-8任一教育分组，配对国21个。另有英国与土耳其不在2020年TOTAL覆盖，按32国全口径共11国缺组，未做插补。",
)

rep(
    "P1-8_total_ratio",
    "（ED0-2为4.4%、3.7%与3.0%，ED5-8为1.9%、1.8%与1.5%，中位比2.316、2.056与2.000）",
    "（ED0-2为4.4%、3.7%与3.0%，ED5-8为1.9%、1.8%与1.5%，合计比值2.316、2.056与2.000）",
)

rep(
    "P1-3_cross_ties",
    "15国收窄、2国扩大、2国持平，收窄占比78.95%（Wilson 0.5667至0.9149），符号检验p=0.00235。",
    "15国收窄、2国扩大、2国持平，收窄占比78.95%（Wilson 0.5667至0.9149），符号检验基于非持平的17国（15对2），p=0.00235。",
)

rep(
    "P2-2_table1_note",
    "ED3_4次序成立指ED0-2不低于ED3_4且ED3_4不低于ED5-8的国家数。",
    "ED3_4次序成立指ED0-2不低于ED3_4且ED3_4不低于ED5-8的国家数。b表示时间序列断点，d表示定义不同，u表示低可靠性，bu与du为组合旗标。数据来源：Eurostat hsw_ac1。",
)

rep(
    "P2-3_table2_note",
    "注：配对国为两波均可计算ED0-2与ED5-8绝对差的国家。变化为后一波国家绝对差减前一波国家绝对差。无旗标子集限定2007年ED0-2与ED5-8均不带b、d、u旗标。破折号表示该行不报告对应统计量。2020年21个教育配对国的教育单元全部带b或bu旗标。",
    "注：配对国为两波均可计算ED0-2与ED5-8绝对差的国家。变化为后一波国家绝对差减前一波国家绝对差。符号检验剔除持平国家，有效n为非持平配对数，2007至2020年有效n=17，其余两段持平国均为0。无旗标子集限定2007年ED0-2与ED5-8均不带b、d、u旗标，两行仅10国，为避免小样本重抽样不稳定仅报告中位变化与收窄计数，不报告bootstrap区间。破折号表示该行不报告对应统计量。2020年21个教育配对国的教育单元全部带b或bu旗标。数据来源：Eurostat hsw_ac1。",
)

rep(
    "P1-7_age_15_74",
    "15—74岁在2007与2013年无可配对值，2020年22国中22/22方向一致，中位差2.0个百分点。",
    "15—74岁在2007与2013年无可配对值，2020年22国中22/22方向一致，中位差2.0个百分点。15—74岁配对较主口径多出的1国为斯洛文尼亚，其ED0-2在15—64岁口径缺失而在15—74岁口径为1.7%，ED5-8为0.7%，故配对数由21增至22。",
)

rep(
    "table3_source",
    "注：主口径为性别合计与15—64岁，本表按男、女、15—34岁与15—74岁分层重算ED0-2对ED5-8的国家配对结果。",
    "注：主口径为性别合计与15—64岁，本表按男、女、15—34岁与15—74岁分层重算ED0-2对ED5-8的国家配对结果。数据来源：Eurostat hsw_ac1。",
)

rep(
    "P1-2_sal_emp",
    "SAL对EMP的配对差接近0，2007年30国中13国（p=0.2632），2013年18国（中位差0.1，p=0.00149），2020年9国（中位差0.0，p=1.0）。",
    "SAL对EMP的配对差接近0，三年配对国均为30国，SAL高于EMP的国家数依次为13/30、18/30与9/30，中位差依次为0.0、0.1与0.0个百分点，符号检验p依次为0.2632、0.00149与1.0。三年持平国分别为10、9与12国，剔除持平后的有效n为20、21与18。",
)

rep(
    "P1-3_pairwise_ties",
    "两两比较中，2020年USU高于SMT为17/24（70.83%，中位差0.9，p=0.0347），SMT高于NVR为17/23（73.91%，中位差0.5，p=0.0169），NVR小于SMT小于USU完整次序成立11/23（47.83%），2007与2013年完整次序分别为12/23（52.17%）与16/23（69.57%）。USU对NVR的方向一致性在三年均在96%以上，是三轮数据中方向最稳健的梯度，完整三层次序仅在部分国家成立。",
    "两两比较中，2020年USU高于SMT为17/24（70.83%，1国持平，中位差0.9，符号检验有效n=23，p=0.0347），SMT高于NVR为17/23（73.91%，1国持平，中位差0.5，符号检验有效n=22，p=0.0169），NVR小于SMT小于USU完整次序成立11/23（47.83%），2007与2013年完整次序分别为12/23（52.17%）与16/23（69.57%）。USU对NVR的方向一致性在三年均在96%以上，是三轮数据中方向一致性最高的梯度，完整次序仅在部分国家成立。",
)

rep(
    "table4_note",
    "无旗标中位差为剔除任一侧带旗标国家后的结果。",
    "无旗标中位差为剔除任一侧带旗标国家后的结果。符号检验剔除持平国家，有效n为非持平配对数。2020年USU对SMT配对24国中17国前者高、1国持平（有效n=23），SMT对NVR配对23国中17国前者高、1国持平（有效n=22）。SAL对EMP三年配对国均为30国，SAL高于EMP的国家为13/30、18/30与9/30，持平国依次为10、9与12国（有效n分别为20、21与18）。数据来源：Eurostat hsw_ac8与hsw_ac11。",
)

rep(
    "table5_source",
    "两组对照只作量级与排序参考。\n\n## 3 讨论",
    "两组对照只作量级与排序参考。数据来源：Eurostat hsw_ac1与hsw_n2_01。\n\n## 3 讨论",
)

rep(
    "P1-4_discussion",
    "第一，受教育程度梯度稳定存在。2020年21个可配对国家的低教育报告工伤比例全部高于高等教育，21/21方向一致，中位差2.1个百分点，中位比2.449，2007与2013年同样达到100%方向一致。第二，通常非典型工时梯度最稳健。",
    "第一，受教育程度梯度在可得配对国中方向一致。2020年21个可配对国家的低教育报告工伤比例全部高于高等教育，21/21方向一致，中位差2.1个百分点，中位比2.449，2007与2013年同样达到100%方向一致。但2020年21个教育配对国的教育单元全部带b或bu断点旗标，横断面方向一致不等于跨波稳定。第二，通常非典型工时梯度方向一致性最高。",
)

rep(
    "P2-6_reporting_implication",
    "可检验含义是，若低报差异主导，则LFS自报口径与ESAW行政口径的比值应随教育水平系统变化，自报与行政口径的相关应明显低于1。",
    "可检验含义是，若低报差异主导，则LFS自报口径与ESAW行政口径的比值应随教育水平系统变化，自报与行政口径的相关应明显低于1。进一步可按教育程度与就业身份交叉比较同国自报与行政口径的比值，若比值随教育程度升高而系统性升高，报告倾向解释将获得支持，本文公开汇总表不含该交叉分层，留待个体或登记数据检验。",
)

rep(
    "P1-9_china_relevance",
    "自报口径与ESAW行政通报口径的量级差异要求欧洲工伤监测在比较国家时明确报告口径，并推进报告制度的统一。",
    "自报口径与ESAW行政通报口径的量级差异要求欧洲工伤监测在比较国家时明确报告口径，并推进报告制度的统一。就中国而言，生产安全事故统计与工伤认定在报告主体、覆盖范围与统计口径上同样存在差异，本文的配对与旗标披露做法可提供方法参照：跨地区或跨年份比较事故指标时应同时报告覆盖地区数、定义变更与报告口径，并在合计指标之外给出地区分布。该参照只涉及统计口径，不将欧洲数值外推至中国。",
)

rep(
    "P1-4_conclusion",
    "1) 欧洲EU-LFS自报工伤在2020年的21个教育可配对国中全部为低教育高于高等教育（21/21，100%），中位差2.1个百分点，中位比2.449，2007与2013年同样100%方向一致，受教育程度梯度稳定存在。2) 通常非典型工时高于从不非典型工时的国家比例三年为100%、96.00%与96.15%，中位差1.15至1.3个百分点，是三轮数据中方向最稳健的梯度。",
    "1) 欧洲EU-LFS自报工伤在2020年的21个教育可配对国中全部为低教育高于高等教育（21/21，100%），中位差2.1个百分点，中位比2.449，2007与2013年同样100%方向一致，受教育程度梯度在可得配对国中方向一致，2020年教育单元全部带b或bu断点旗标，跨波变化仅作探索性描述。2) 通常非典型工时高于从不非典型工时的国家比例三年为100%、96.00%与96.15%，中位差1.15至1.3个百分点，是三轮数据中方向一致性最高的梯度。",
)

rep(
    "P1-5_data_availability",
    "**数据与代码可用性：** 原始数据可从Eurostat数据库公开获取（DOI见参考文献[13-16]），本文使用的派生面板、分析计划、分析脚本与结果文件存于作者项目目录，可向通信作者索取。",
    "**数据与代码可用性：** 原始数据可从Eurostat数据库公开获取（DOI见参考文献[13-16]）。本文使用的派生面板、数据字典、分析计划、分析脚本、随机种子与结果文件已公开存于 https://github.com/wangchengxuanjunhui/eu-lfs-work-injury-gradients ，图件与图注、STROBE清单、数字对账与门禁记录同步在该仓库。",
)

rep(
    "P2-2_caption1",
    "**Figure 1** 2020年21个可配对国家低教育（ED0-2）与高等教育（ED5-8）自报工伤比例的配对比较。Each pair shows ED0-2 and ED5-8 self-reported work-related injury percentages for one country, ordered by the absolute difference. Flags b/bu indicate break in time series in 2020.",
    "**Figure 1** 2020年21个可配对国家低教育（ED0-2）与高等教育（ED5-8）自报工伤比例的配对比较。Each pair shows ED0-2 and ED5-8 self-reported work-related injury percentages for one country, ordered by the absolute difference. Flags b/bu indicate break in time series in 2020. Data source: Eurostat hsw_ac1.",
)

rep(
    "P2-2_caption2",
    "**Figure 2** 三轮受教育程度梯度的国家配对中位差与2007至2020年跨波变化。Panel a shows median absolute differences with interquartile ranges in 2007, 2013 and 2020. Panel b shows paired changes in the absolute difference between 2007 and 2020 for the 19 paired countries.",
    "**Figure 2** 三轮受教育程度梯度的国家配对中位差与2007至2020年跨波变化。Panel a shows median absolute differences with interquartile ranges in 2007, 2013 and 2020. Panel b shows paired changes in the absolute difference between 2007 and 2020 for the 19 paired countries. Flags b/bu in the 2020 education cells indicate break in time series. Data source: Eurostat hsw_ac1.",
)

rep(
    "P2-2_caption3",
    "**Figure 3** 就业身份、非典型工时与ESAW国家层对照。Panel a compares EU27 aggregate differences with country-paired median differences for SAL vs SELF and USU vs NVR across three waves. Panel b shows the country-level relation between LFS self-reported total percentages and ESAW non-fatal incidence rates in 2013 and 2020.",
    "**Figure 3** 就业身份、非典型工时与ESAW国家层对照。Panel a compares EU27 aggregate differences with country-paired median differences for SAL vs SELF and USU vs NVR across three waves. Panel b shows the country-level relation between LFS self-reported total percentages and ESAW non-fatal incidence rates in 2013 and 2020. Flags b in the 2020 ESAW data indicate break in time series. Data source: Eurostat hsw_ac1, hsw_ac8, hsw_ac11 and hsw_n2_01.",
)

# No banned punctuation / AI words introduced
assert "——" not in t and "；" not in t
io.open(DST, "w", encoding="utf-8", newline="\n").write(t)

# Update figure_captions.md to match v2 captions verbatim
cap_path = BASE + r"\figures\figure_captions.md"
cap = io.open(cap_path, encoding="utf-8").read()
cap = cap.replace(
    "# 图注（与 Manuscript_zh_v1_中国安全科学学报.md 逐字一致）",
    "# 图注（与 Manuscript_zh_v2_中国安全科学学报.md 逐字一致）",
)
caps = re.findall(r"\*\*Figure [123]\*\* .*", t)
assert len(caps) == 3
lines = cap.splitlines()
for i, prefix in enumerate(["**Figure 1**", "**Figure 2**", "**Figure 3**"]):
    idx = [j for j, l in enumerate(lines) if l.startswith(prefix)]
    assert len(idx) == 1
    lines[idx[0]] = caps[i]
io.open(cap_path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

cn = re.search(r"## 摘要\n\n(.*?)\n\n\*\*关键词", t, re.S).group(1)
en = re.search(r"## Abstract\n\n(.*?)\n\n\*\*Keywords", t, re.S).group(1)
meta = {
    "source": "Manuscript_zh_v1_中国安全科学学报.md",
    "output": "Manuscript_zh_v2_中国安全科学学报.md",
    "applied_fixes": applied,
    "count": len(applied),
    "bytes": len(t.encode("utf-8")),
    "chars": len(t),
    "sha256": hashlib.sha256(t.encode("utf-8")).hexdigest(),
    "chinese_abstract_chars": len(cn),
    "chinese_abstract_cjk": sum(1 for c in cn if "\u4e00" <= c <= "\u9fff"),
    "english_abstract_words": len(en.split()),
    "figure_captions_synced": True,
}
io.open(
    r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round015_lfs\build_manuscript_zh_v2_check.json",
    "w", encoding="utf-8", newline="\n"
).write(json.dumps(meta, ensure_ascii=False, indent=1))
print(json.dumps(meta, ensure_ascii=False, indent=1))
