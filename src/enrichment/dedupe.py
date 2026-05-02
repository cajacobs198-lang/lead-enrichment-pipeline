import re
import tldextract

_NON_ALNUM = re.compile(r"[^a-z0-9]")


def root_domain(domain: str) -> str:
    """Strip subdomain and lowercase. 'www.Stripe.COM' -> 'stripe.com'."""
    ext = tldextract.extract(domain.strip().lower())
    if not ext.domain or not ext.suffix:
        return domain.strip().lower()
    return f"{ext.domain}.{ext.suffix}"


def canonical_key(domain: str, country: str | None = None) -> str:
    """Stable dedupe key. Same root_domain + country always produces the same key.

    Examples:
        canonical_key('www.Stripe.com', 'US') -> 'stripe.com|us'
        canonical_key('Stripe Payments Europe Ltd', 'IE') will *not* dedupe
        with stripe.com unless caller normalizes the name to a domain first.
    """
    root = root_domain(domain)
    cc = (country or "").strip().lower()
    return f"{root}|{cc}"


def name_slug(name: str) -> str:
    """Fallback slug for fuzzy comparison when domain is missing.

    'Acme, Inc.' and 'ACME Inc' both -> 'acmeinc'. Use as a *secondary*
    signal only; primary dedupe is always domain-based.
    """
    n = name.lower()
    for stop in (" inc", " llc", " ltd", " gmbh", " co"):
        n = n.replace(stop, "")
    return _NON_ALNUM.sub("", n)
