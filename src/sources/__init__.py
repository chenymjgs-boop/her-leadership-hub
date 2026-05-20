"""Source registry — every source returns a list of `RawItem`."""
from __future__ import annotations

import re
from typing import List

from .base import RawItem, Source
from .registry import ALL_SOURCES

# Cheap local pre-filter: only items whose title/summary mention at least one of
# these keywords are sent to the LLM. Prevents wasting tokens on non-DEI content
# from broad feeds (e.g. MIT Sloan's general feed).
# NOTE on word boundaries:
# Abbreviations (DEI, DEIB, LGBT, LGBTQ) need \b on BOTH sides — without them
# they match inside ordinary words ("editing", "media", etc.). The previous
# version included "EDI" without boundaries, causing massive false positives;
# we drop "EDI" entirely because it overwhelmingly means "Electronic Data
# Interchange" in business contexts. "race" needs \b on both sides too,
# otherwise it matches inside "embrace", "trace", etc.
# Chinese keywords don't need \b (Chinese has no word boundaries in this sense).
# Her Leadership Hub keyword filter — biased toward women / gender topics
_DEI_KEYWORDS = re.compile(
    r"""(
        # Core gender / women keywords
        gender | women | woman | feminis | female
        # Leadership / pipeline / boards
        | glass\ ceiling | women\ on\ boards | women\ in\ leadership
        | gender\ pay | pay\ gap | motherhood\ penalty | leaky\ pipeline
        | sponsorship | mentorship | inclusive\ leadership
        # Allies / partnership
        | male\ allies | HeForShe | fatherhood | paternity | shared\ parental
        | caring\ masculinit
        # ERG / belonging
        | \bERG\b | belonging | inclusion | inclusive
        # Harassment / discrimination
        | harassment | discrimination | parental | caregiv
        # Chinese keywords
        | 女性 | 妇女 | 女企业家 | 女CEO | 女性领导力 | 女性高管 | 女性董事
        | 玻璃天花板 | 母职 | 育儿 | 生育 | 照护 | 父职 | 陪产 | 男性育儿
        | 男性盟友 | 性别 | 性别平等 | 性别平权 | 性别差距 | 性别包容
        | 妇女权益 | 反性骚扰 | 职场性骚扰 | 怀孕歧视
        | 人才管道 | 晋升瓶颈 | 多元包容
        # ESG / disclosure
        | \bESG\b | human\ capital | CSRD | ESRS | 披露 | 港交所
    )""",
    re.IGNORECASE | re.VERBOSE,
)

# Exclusion patterns: false positives we want to drop even if a DEI keyword
# was matched. Tuned for noise we have actually observed in the wild.
_NOISE_PATTERNS = re.compile(
    r"""(
        \bprivate\s+equity\b           # finance, not DEI
      | \bequity\s+(market|fund|firm|investment|valuation|partner)
      | \b(commodity|brand)\s+equity\b
      | \bjob\s+posting\b | \bcareers?\b\s+@ | \bnow\s+hiring\b
      | \bIT\s+Consultant\b
      | \bgaza\b | \blebanon\b | \bukraine\b | \brussia\b | \bsudan\b
      | \bwar\s+casualt | \bdisplaced\s+(women|people)\b
      | \bproject\s+P\d{4,}                # World Bank project IDs
      | \bcrypto | \btoken\s+sale
      # Chinese-specific finance/policy/commerce false positives
      | 多元主体 | 货币多元 | 多元化\s*(投资|发展|融资|经营|供应)
      | 增值电信 | 海缆 | 车展 | 购车 | 会员 | 增程版 | 试点
      | 多元化\s*金融 | 资本\s*多元
      | 项目代号 | P\d{6}
    )""",
    re.IGNORECASE | re.VERBOSE,
)

# Staff-profile pages from competitor sites (Korn Ferry, Mercer etc) often
# slip in via Google News with no real content — just a person's bio.
# Title pattern: "FirstName LastName(s), <Title> ... - <CompanyName>"
# Always applied (even on whitelist-bypassed sources) so they're filtered out.
_STAFF_PROFILE_PATTERN = re.compile(
    r"""^
        [A-ZĞŞİÇÖÜÁÉÍÓÚ][a-zğşıçöüáéíóúA-Z]+        # First name token
        (?:\s+[A-ZĞŞİÇÖÜÁÉÍÓÚ][\w\.\-']+){1,3}      # 1-3 more name tokens
        \s*,\s*                                      # comma after name
        (?:Senior\s+|Associate\s+|Principal\s+|Global\s+|Vice\s+|Managing\s+|North\s+America\s+)*
        (?:Client\s+)?
        (?:Partner|Consultant|Principal|Director|Advisor|Lead|Manager|Officer|Head)
        .* - \s*(?:Korn\s+Ferry|Mercer|Catalyst|BCG|Deloitte|McKinsey|EY|KPMG|PwC|Aon)
    \s*$""",
    re.VERBOSE,
)


def _is_staff_profile(title: str) -> bool:
    """Detect competitor staff-bio pages (e.g., 'Kim Waller, Senior Client Partner - Korn Ferry')."""
    return bool(_STAFF_PROFILE_PATTERN.match(title.strip()))


def _is_dei_relevant(item: RawItem) -> bool:
    haystack = f"{item.title} {item.summary}"
    if _NOISE_PATTERNS.search(haystack):
        return False
    return bool(_DEI_KEYWORDS.search(haystack))


def fetch_all(lookback_days: int, max_per_source: int) -> List[RawItem]:
    """Run every registered source and return a flat de-duplicated list,
    filtered down to items that mention DEI-related keywords.

    DEI-specialist sources (is_competitor=True, or explicitly opted in via
    bypass_dei_filter=True) skip the keyword filter — every article they
    publish is presumptively in scope, since the source itself is curated.
    """
    seen: set[str] = set()
    items: List[RawItem] = []
    dropped = 0
    dropped_staff = 0
    for source in ALL_SOURCES:
        # Whitelist exemption: trust the source's own curation
        bypass = getattr(source, "bypass_dei_filter", False) or getattr(source, "is_competitor", False)
        try:
            for item in source.fetch(lookback_days=lookback_days, limit=max_per_source):
                if item.url in seen:
                    continue
                seen.add(item.url)
                # Always drop staff-profile pages, even from bypass sources
                if _is_staff_profile(item.title):
                    dropped_staff += 1
                    continue
                if not bypass and not _is_dei_relevant(item):
                    dropped += 1
                    continue
                items.append(item)
        except Exception as exc:  # noqa: BLE001 — never let one source kill the run
            from ..utils import get_logger

            get_logger(__name__).warning("Source %s failed: %s", source.name, exc)

    if dropped or dropped_staff:
        from ..utils import get_logger

        get_logger(__name__).info(
            "Pre-filter dropped %d non-DEI + %d staff-profile pages; kept %d",
            dropped,
            dropped_staff,
            len(items),
        )
    return items


__all__ = ["RawItem", "Source", "fetch_all", "ALL_SOURCES"]
