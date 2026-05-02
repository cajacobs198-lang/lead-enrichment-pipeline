from enrichment.dedupe import root_domain, canonical_key, name_slug


def test_root_domain_strips_subdomain_and_case():
    assert root_domain("www.Stripe.COM") == "stripe.com"
    assert root_domain("https://api.stripe.com/foo".replace("https://", "")) == "stripe.com"


def test_canonical_key_combines_country():
    assert canonical_key("www.stripe.com", "US") == "stripe.com|us"
    assert canonical_key("stripe.com", None) == "stripe.com|"


def test_name_slug_normalizes_suffixes():
    assert name_slug("Acme, Inc.") == name_slug("ACME Inc")
    assert name_slug("OpenAI LLC") == "openai"
