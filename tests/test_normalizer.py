from enrichment.normalizer import merge


def test_higher_trust_wins_on_disagreement():
    payloads = {
        "clearbit": {"name": "Stripe", "industry": "Payments", "employee_count": 8500},
        "apollo": {"name": "Stripe Inc", "industry": "Fintech", "employee_count": 7000},
    }
    c = merge("stripe.com", payloads)
    # clearbit has higher default trust than apollo
    assert c.name == "Stripe"
    assert c.industry == "Payments"
    assert c.employee_count == 8500
    assert c.provenance["name"].source == "clearbit"


def test_lower_trust_fills_gaps():
    payloads = {
        "clearbit": {"name": "Stripe"},
        "apollo": {"industry": "Fintech", "country": "US"},
    }
    c = merge("stripe.com", payloads)
    assert c.name == "Stripe"
    assert c.industry == "Fintech"
    assert c.provenance["industry"].source == "apollo"


def test_technologies_unioned():
    payloads = {
        "clearbit": {"technologies": ["Ruby", "Go"]},
        "pdl": {"technologies": ["Go", "React"]},
    }
    c = merge("stripe.com", payloads)
    assert set(c.technologies) == {"Ruby", "Go", "React"}


def test_empty_values_ignored():
    payloads = {
        "clearbit": {"name": "", "employee_count": 0},
        "apollo": {"name": "Stripe", "employee_count": 7000},
    }
    c = merge("stripe.com", payloads)
    assert c.name == "Stripe"
    assert c.employee_count == 7000
