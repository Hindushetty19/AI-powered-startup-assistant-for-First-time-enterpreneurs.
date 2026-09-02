"""
Server-side port of the matching & viability logic that originally lived in
index.html (`tokenize`, `scoreIdeas`, `computeViability`). Keeping this on
the backend means the frontend can stop trusting client-side math and just
call POST /api/ideas/match/ and /api/ideas/<id>/viability/ instead.
"""
import re
from decimal import Decimal

RURAL_RE = re.compile(r'village|rural|gaon|dehat|farm|khet|tehsil|panchayat', re.I)
URBAN_RE = re.compile(r'city|urban|metro|town|nagar|market', re.I)

RURAL_CATEGORIES = {'Food & Agro', 'Retail & Commerce', 'Green Tech', 'Construction & Civil'}
URBAN_CATEGORIES = {'Education & Coaching', 'Technical & Auto', 'Digital & Creative', 'Beauty & Wellness'}

TOKEN_SPLIT_RE = re.compile(r'[,\s/._-]+')


def tokenize(text):
    if not text:
        return []
    return [w for w in TOKEN_SPLIT_RE.split(text.lower()) if len(w) > 1]


def parse_budget(value):
    if not value:
        return 0
    cleaned = re.sub(r'[^\d.]', '', str(value))
    try:
        return float(cleaned)
    except ValueError:
        return 0


def score_idea(idea, budget, user_words, location):
    """idea: a BusinessIdea instance. budget: float. user_words: set of tokens.
    Returns an integer 0-100 match score, same weighting as the JS version
    (budget up to 40, tags up to 40, location up to 20)."""
    idea_min = idea.min_budget
    idea_max = idea.max_budget

    # --- budget fit (0-40) ---
    if budget > 0:
        if idea_min <= budget <= idea_max * 1.5:
            budget_score = 40
        elif budget < idea_min:
            budget_score = max(8, round((budget / idea_min) * 35))
        else:
            budget_score = 34
    else:
        budget_score = 20

    # --- tag / skill-interest overlap (0-40) ---
    tags = idea.tags or []
    tag_score = 0
    for t in tags:
        if t in user_words:
            tag_score += 12
    if tag_score == 0:
        for t in tags:
            for w in user_words:
                if (len(w) > 3 and w in t) or (len(t) > 3 and t in w):
                    tag_score += 6
    tag_score = min(40, tag_score)

    # --- location fit (0-20) ---
    loc = (location or '').lower()
    is_rural = bool(RURAL_RE.search(loc))
    is_urban = bool(URBAN_RE.search(loc))
    loc_score = 12
    if is_rural and idea.category in RURAL_CATEGORIES:
        loc_score = 20
    if is_urban and idea.category in URBAN_CATEGORIES:
        loc_score = 20

    return budget_score + tag_score + loc_score


def rank_ideas(queryset, skills='', interests='', budget_raw='', location=''):
    """Returns a list of (idea, score) tuples sorted best-first."""
    budget = parse_budget(budget_raw)
    user_words = set(tokenize(skills)) | set(tokenize(interests))

    scored = [(idea, score_idea(idea, budget, user_words, location)) for idea in queryset]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored


def compute_viability(idea, budget_raw='', location=''):
    """Direct port of computeViability(idea, inputs) from index.html."""
    budget = parse_budget(budget_raw) or idea.min_budget
    score = idea.demand - (idea.competition * 0.32)

    if idea.min_budget <= budget <= idea.max_budget * 1.5:
        score += 14
    elif budget < idea.min_budget:
        deficit_ratio = (idea.min_budget - budget) / idea.min_budget
        score -= min(22, round(deficit_ratio * 24))
    else:
        score += 8

    loc = (location or '').lower()
    is_rural = bool(RURAL_RE.search(loc))
    is_urban = bool(URBAN_RE.search(loc))
    if is_rural and idea.category in RURAL_CATEGORIES:
        score += 6
    if is_urban and idea.category in URBAN_CATEGORIES:
        score += 6

    final_score = max(45, min(96, round(score)))

    selling_price = float(idea.unit_selling_price)
    unit_cost = float(idea.unit_cost)
    margin_potential = round(((selling_price - unit_cost) / selling_price) * 100) if selling_price else 0

    if final_score >= 80:
        rating = 'High Viability'
    elif final_score >= 65:
        rating = 'Moderate Viability'
    else:
        rating = 'Caution & Validation Needed'

    return {
        'total': final_score,
        'demandScore': min(98, round(idea.demand * 1.1)),
        'competitionIndex': round(idea.competition),
        'budgetFitScore': min(95, max(40, round(90 if budget >= idea.min_budget else (budget / idea.min_budget) * 85))),
        'marginPotential': margin_potential,
        'rating': rating,
    }
