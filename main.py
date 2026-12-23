"""Demo: generates all five page types, A/B variants and statistics."""
import json
from pathlib import Path

from generator import LandingPageGenerator, to_text

EXAMPLES = [
    ("TaskFlow Pro", "saas", "benefit", "professional",
     {"benefit": "double your team's productivity", "pain_point": "juggling multiple tools",
      "target": "project managers", "features": "Shared task board; Deadline reminders; Weekly reports"}),
    ("Organic Skincare Set", "ecommerce", "fab", "friendly",
     {"benefit": "care for your skin daily", "pain_point": "guessing what suits you",
      "features": "Cleanser; Serum; Moisturiser"}),
    ("Machine Learning Masterclass", "course", "aida", "inspiring",
     {"benefit": "build AI applications", "pain_point": "getting stuck in tutorials",
      "target": "aspiring data scientists", "features": "Python basics; Models; Deployment"}),
    ("GrowthDesk Consulting", "service", "pas", "trustworthy",
     {"benefit": "win more local customers", "pain_point": "guessing your marketing"}),
    ("FitLog", "app", "benefit", "exciting",
     {"benefit": "track your workouts", "pain_point": "forgetting your progress"}),
]

if __name__ == "__main__":
    out = Path(__file__).with_name("output")
    out.mkdir(exist_ok=True)
    gen = LandingPageGenerator(seed=42)
    for product, kind, framework, tone, data in EXAMPLES:
        page = gen.generate(product, kind, framework, tone, **data)
        print(to_text(page), "\n" + "=" * 60)
        (out / f"{kind}.json").write_text(json.dumps(page, indent=2, ensure_ascii=False), encoding="utf-8")

    print("\nA/B TEST VARIANTS")
    for v in gen.ab_variants("TaskFlow Pro", "saas", 4, **EXAMPLES[0][4]):
        print(f"  {v['variant']} ({v['framework']}): {v['headline']} | {v['cta']['button']} | {v['score']}/100")
    print("\nSTATISTICS:", gen.stats())
