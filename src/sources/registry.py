"""Curated source list — Her Leadership Research Hub.

Focus: 女性领导力、女性成长、性别伙伴关系（含男性盟友）。

Strategy:
1) Direct publisher RSS where available (real article URLs, no GN redirect)
2) Google News RSS site-restricted for sources without usable RSS
3) HTML scraping for HTML-only sites with stable selectors

v2 source categories: research / corporate / policy / media / china_local / wechat

Competitor flag: 标记的竞品是面向客户提供「女性领导力培训 / 评测 / 认证」的供应商。
"""
from __future__ import annotations

from typing import List
from urllib.parse import quote_plus

from .base import HTMLListSource, RSSSource, Source


def gnews(query: str, lang: str = "en") -> str:
    if lang == "zh":
        params = "hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
    else:
        params = "hl=en-US&gl=US&ceid=US:en"
    return f"https://news.google.com/rss/search?q={quote_plus(query)}&{params}"


# ============================================================================
# RESEARCH · 学术研究 / 智库报告
# ============================================================================
RESEARCH: List[Source] = [
    RSSSource(
        name="HBR Women at Work (via Google News)",
        feed_url=gnews(
            '(women OR gender OR "glass ceiling" OR "motherhood penalty") site:hbr.org'
        ),
        category="research",
    ),
    RSSSource(
        name="MIT Sloan Management Review",
        feed_url="https://sloanreview.mit.edu/feed/",
        category="research",
    ),
    RSSSource(
        name="Stanford Social Innovation Review",
        feed_url="https://ssir.org/site/rss_2.0",
        category="research",
    ),
    RSSSource(
        name="Academy of Management Journal",
        feed_url="https://journals.aom.org/action/showFeed?type=etoc&feed=rss&jc=amj",
        category="research",
    ),
    RSSSource(
        name="Harvard Law Forum on Corporate Governance",
        feed_url="https://corpgov.law.harvard.edu/feed/",
        category="research",
    ),
    RSSSource(
        name="McKinsey Women in the Workplace (via Google News)",
        feed_url=gnews(
            '(women OR gender OR "women in the workplace") site:mckinsey.com'
        ),
        category="research",
    ),
]

# ============================================================================
# CORPORATE · 企业实践、培训、咨询（含竞品）
# ============================================================================
CORPORATE: List[Source] = [
    # === Direct RSS / GN — competitor specialists ===
    RSSSource(
        name="Catalyst (via Google News)",
        feed_url=gnews("site:catalyst.org"),
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Lean In (via Google News)",
        feed_url=gnews("site:leanin.org"),
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Seramount",
        feed_url="https://seramount.com/feed/",
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Paradigm IQ",
        feed_url="https://www.paradigmiq.com/feed/",
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="The Diversity Movement",
        feed_url="https://thediversitymovement.com/feed/",
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Global Diversity Practice",
        feed_url="https://globaldiversitypractice.com/feed/",
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="EDGE Certification (via Google News)",
        feed_url=gnews("site:edge-cert.org"),
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Korn Ferry Women / Diversity (via Google News)",
        feed_url=gnews(
            "(women OR gender OR diversity) "
            "(site:kornferry.com/insights OR site:kornferry.com/research)"
        ),
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Mercer When Women Thrive (via Google News)",
        feed_url=gnews(
            '("when women thrive" OR "women in leadership" OR "gender equity") site:mercer.com'
        ),
        category="corporate",
        is_competitor=True,
    ),
    RSSSource(
        name="Avtar Group 印度女性领导力咨询 (via Google News)",
        feed_url=gnews('site:avtarinc.com OR "Avtar Group"'),
        category="corporate",
        is_competitor=True,
    ),
    # === Male allies / gender partnership specialists ===
    RSSSource(
        name="Champions of Change Coalition",
        feed_url="https://championsofchangecoalition.org/feed/",
        category="corporate",
        is_competitor=False,
        bypass_dei_filter=True,
    ),
    RSSSource(
        name="HeForShe (UN Women) (via Google News)",
        feed_url=gnews('"HeForShe" women OR gender'),
        category="corporate",
    ),
    RSSSource(
        name="Promundo / Equimundo (via Google News)",
        feed_url=gnews('"Promundo" OR "Equimundo" OR "caring masculinities"'),
        category="corporate",
    ),
    RSSSource(
        name="30% Club (via Google News)",
        feed_url=gnews('"30% Club" women boards OR leadership'),
        category="corporate",
    ),
    RSSSource(
        name="BSR HERproject (via Google News)",
        feed_url=gnews('"HERproject" OR "BSR" women supply chain'),
        category="corporate",
    ),
]

# ============================================================================
# POLICY · 政策、监管、披露标准
# ============================================================================
POLICY: List[Source] = [
    RSSSource(
        name="UN News (en) — Gender",
        feed_url="https://news.un.org/feed/subscribe/en/news/all/rss.xml",
        category="policy",
    ),
    RSSSource(
        name="ILOSTAT Blog",
        feed_url="https://ilostat.ilo.org/feed/",
        category="policy",
    ),
    HTMLListSource(
        name="US EEOC Newsroom",
        list_url="https://www.eeoc.gov/newsroom",
        link_selector="article h2 a",
        title_selector=None,
        category="policy",
        bypass_dei_filter=True,
    ),
    HTMLListSource(
        name="EFRAG (ESRS / CSRD Gender Disclosure)",
        list_url="https://www.efrag.org/news",
        link_selector="article h3 a",
        title_selector=None,
        category="policy",
        bypass_dei_filter=True,
    ),
    RSSSource(
        name="UN Women (via Google News)",
        feed_url=gnews("site:unwomen.org"),
        category="policy",
        bypass_dei_filter=True,
    ),
    RSSSource(
        name="WEF Gender Gap (via Google News)",
        feed_url=gnews(
            '("gender gap" OR "gender parity" OR women) site:weforum.org'
        ),
        category="policy",
    ),
    RSSSource(
        name="World Bank Gender (via Google News)",
        feed_url=gnews('"gender equality" OR women site:worldbank.org'),
        category="policy",
    ),
    RSSSource(
        name="OECD Gender (via Google News)",
        feed_url=gnews(
            '("gender equality" OR women OR "gender gap") site:oecd.org'
        ),
        category="policy",
    ),
    RSSSource(
        name="WGEA Australia (via Google News)",
        feed_url=gnews('"gender pay gap" OR women site:wgea.gov.au'),
        category="policy",
    ),
    RSSSource(
        name="EU Women on Boards Directive (via Google News)",
        feed_url=gnews('"Women on Boards" directive OR EU OR Europe'),
        category="policy",
    ),
    RSSSource(
        name="HKEX Women on Boards (via Google News)",
        feed_url=gnews('"women on boards" OR "single gender" site:hkex.com.hk'),
        category="policy",
    ),
]

# ============================================================================
# MEDIA · 行业媒体、女性媒体
# ============================================================================
MEDIA: List[Source] = [
    RSSSource(
        name="HR Dive — Women / Gender (via Google News)",
        feed_url=gnews(
            '(women OR gender OR "gender pay gap" OR "motherhood penalty") site:hrdive.com'
        ),
        category="media",
    ),
    RSSSource(
        name="Fast Company Workplace Evolution",
        feed_url="https://www.fastcompany.com/section/workplace-evolution/rss",
        category="media",
    ),
    RSSSource(
        name="Forbes Women (via Google News)",
        feed_url=gnews(
            '(women OR "gender pay" OR "glass ceiling") site:forbes.com'
        ),
        category="media",
    ),
    RSSSource(
        name="Bloomberg Equality / Women (via Google News)",
        feed_url=gnews(
            '(women OR gender OR "women in finance") site:bloomberg.com'
        ),
        category="media",
    ),
    RSSSource(
        name="The Advocate",
        feed_url="https://www.advocate.com/rss.xml",
        category="media",
    ),
    RSSSource(
        name="Quartz",
        feed_url="https://qz.com/feed",
        category="media",
    ),
    RSSSource(
        name="HR Executive",
        feed_url="https://hrexecutive.com/feed/",
        category="media",
    ),
    RSSSource(
        name="TalentCulture",
        feed_url="https://talentculture.com/feed/",
        category="media",
    ),
]

# ============================================================================
# CHINA_LOCAL · 中文本土来源
# ============================================================================
CHINA: List[Source] = [
    RSSSource(
        name="36氪",
        feed_url="https://36kr.com/feed",
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="中国职场女性·综合（Google News 中文）",
        feed_url=gnews("职场 女性 OR 性别 OR 玻璃天花板 OR 母职 中国 企业", lang="zh"),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="中国女性高管 / 董事会（Google News 中文）",
        feed_url=gnews("女性 董事 OR 高管 OR 女CEO OR 女性领导力 中国", lang="zh"),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="中国女性创业 / 投资（Google News 中文）",
        feed_url=gnews("女性 创业 OR 女企业家 OR 女性投资人 中国", lang="zh"),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="中国育儿与照护职场（Google News 中文）",
        feed_url=gnews("生育 OR 育儿 OR 照护 职场 OR 企业 中国", lang="zh"),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="中国男性育儿 / 父职政策（Google News 中文）",
        feed_url=gnews("男性 育儿 OR 陪产假 OR 父职 OR 男性参与 中国", lang="zh"),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="妇女权益保障法 / 反性骚扰（Google News 中文）",
        feed_url=gnews(
            "妇女权益保障法 OR 反性骚扰 OR 职场性骚扰 中国",
            lang="zh",
        ),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="木兰汇 / 第一财经女性论坛（Google News 中文）",
        feed_url=gnews(
            '"木兰汇" OR "第一财经女性" OR "女性力量"',
            lang="zh",
        ),
        category="china_local",
        region="china",
    ),
    RSSSource(
        name="智联女性 / 前程无忧女性人才报告（Google News 中文）",
        feed_url=gnews(
            "智联 女性 OR 前程无忧 女性 OR 女性人才报告",
            lang="zh",
        ),
        category="china_local",
        region="china",
    ),
]

# ============================================================================
# WeChat (Layer 3 manual intake)
# Layer 1 (Wechat2RSS public) has 0 women-leadership accounts in coverage.
# Layer 2 self-host is Phase 3d.
# ============================================================================
from .wechat_manual import WechatManualIntakeSource  # noqa: E402

WECHAT: List[Source] = [
    WechatManualIntakeSource(),
]

ALL_SOURCES: List[Source] = (
    RESEARCH + CORPORATE + POLICY + MEDIA + CHINA + WECHAT
)
