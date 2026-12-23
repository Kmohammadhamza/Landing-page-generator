"""AI Landing Page Generator (Task AI-CM-009).

Template and rule based copy generation. Facts such as testimonials, ratings,
user counts and prices are never invented: pass real ones in, or the page shows
a clearly marked [PLACEHOLDER].
"""
import json
import random
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from nlp_utils import clean, keywords, reading_ease, title_case

FRAMEWORKS = ("benefit", "aida", "pas", "fab", "social_proof")
POWER_WORDS = {"free", "new", "easy", "easier", "simple", "finally", "proven",
               "smarter", "boldest", "empowering", "reliable", "stop", "ready"}
ACTION_VERBS = {"start", "get", "buy", "order", "enroll", "book", "schedule",
                "download", "install", "join", "try"}


class LandingPageGenerator:
    def __init__(self, seed=None, template_file=None):
        path = Path(template_file or Path(__file__).with_name("copy_templates.json"))
        self.t = json.loads(path.read_text(encoding="utf-8"))
        self.rng = random.Random(seed)
        self.pages = []

    # ---------- input ----------
    def _context(self, product, page_type, tone, data):
        config = self.t["page_types"][page_type]
        product = clean(product)
        if not product:
            raise ValueError("Product name is required")

        def get(key, default):
            return clean(data.get(key) or "") or default

        benefit = get("benefit", "reach your goals")
        pain = get("pain_point", "wasting time")
        # lower-case only a leading capital, so names like "AI" stay as they are
        low = lambda s: s[0].lower() + s[1:] if len(s) > 1 and s[1].islower() else s
        benefit, pain = low(benefit), low(pain)
        target = get("target", config["target"])
        def person(text, possessive, pronoun):
            text = re.sub(r"\byour\b", possessive, text, flags=re.I)
            return re.sub(r"\byou\b", pronoun, text, flags=re.I)

        ctx = dict(self.t["tones"][tone])
        ctx.update({
            "benefit_their": person(benefit, "their", "them"), "pain_their": person(pain, "their", "them"),
            "benefit_our": person(benefit, "our", "us"), "pain_our": person(pain, "our", "us"),
        })
        ctx.update({
            "product": product, "category": get("category", config["category"]),
            "target": target, "Target": title_case(target),
            "benefit": benefit, "Benefit": title_case(benefit),
            "pain": pain, "Pain": title_case(pain),
            "count": get("user_count", ""),
            "price": get("price", "[PRICE]"),
            "trial_days": get("trial_days", "[NUMBER]"),
            "guarantee_days": get("guarantee_days", "[NUMBER]"),
            "support": get("support", "[SUPPORT EMAIL]"),
        })
        return ctx

    @staticmethod
    def _list(value, default):
        """Accept a list or a ';' / newline separated string."""
        if isinstance(value, str):
            value = re.split(r"[;\n]", value)
        items = [clean(v) for v in (value or []) if clean(v)]
        return items or default

    # ---------- sections ----------
    def headline(self, ctx, framework):
        # A "Join N users" headline is only allowed with a real user count.
        if framework == "social_proof" and not ctx["count"]:
            framework = "benefit"
        return self.rng.choice(self.t["headlines"][framework]).format(**ctx)

    def subheadline(self, ctx):
        text = self.rng.choice(self.t["subheadlines"]).format(**ctx)
        return re.sub(r"(?<=[.!?] )([a-z])", lambda m: m.group(1).upper(), text)

    def benefits(self, ctx, count=4):
        chosen = self.rng.sample(self.t["benefits"], count)
        return [{"icon": b["icon"], "title": b["title"], "text": b["text"].format(**ctx)}
                for b in chosen]

    def social_proof(self, ctx, data):
        real = self._list(data.get("testimonials"), [])
        templates = [s.format(**ctx) for s in self.rng.sample(self.t["testimonials"], 2)]
        stats = []
        if ctx["count"]:
            stats.append(f"👥 {ctx['count']} {ctx['target']}")
        if data.get("rating"):
            stats.append(f"⭐ {clean(data['rating'])}/5 average rating")
        return {"testimonials": real or templates, "is_template": not real,
                "stats": stats or ["[Add a real, verifiable number here]"]}

    def cta(self, ctx, cta_type):
        c = self.t["cta"][cta_type]
        return {"headline": self.rng.choice(c["headline"]).format(**ctx),
                "button": self.rng.choice(c["button"]),
                "subtext": c["subtext"].format(**ctx)}

    def faqs(self, ctx, button, count=5):
        chosen = self.rng.sample(self.t["faqs"], count)
        return [{"q": f["q"].format(**ctx), "a": f["a"].format(button=button, **ctx)}
                for f in chosen]

    def body_sections(self, ctx, framework, data):
        """Sections that depend on the page type (problem, pricing, etc.)."""
        features = self._list(data.get("features"),
                              ["[Feature 1]", "[Feature 2]", "[Feature 3]"])
        p, b, pain, t = ctx["product"], ctx["benefit"], ctx["pain"], ctx["target"]
        their = ctx["benefit_their"]
        return {
            "problem": {"title": "The Problem", "items": [
                f"{ctx['pain_their'].capitalize() if ctx['pain_their'].islower() else ctx['pain_their']} slows {t} down.",
                "It costs time and energy every week.",
                f"And it makes it harder to {b}."]},
            "solution": {"title": "The Solution", "items": [
                f"{p} is built to help you {b}."]},
            "features": {"title": "Features", "items": [
                f"{f}: helps you {b}." if framework == "fab" else f for f in features]},
            "curriculum": {"title": "What You Will Learn", "items": [
                f"Module {i}: {f}" for i, f in enumerate(features, 1)]},
            "process": {"title": "How It Works", "items": [
                "1. Tell us about your goal.", "2. Get a clear plan.",
                "3. We do the work and review results with you."]},
            "products": {"title": "What You Get", "items": features},
            "instructor": {"title": "Your Instructor", "items": [
                "[Instructor name, real experience and photo]"]},
            "screenshots": {"title": "See It in Action", "items": [
                "[Screenshot 1]", "[Screenshot 2]", "[Screenshot 3]"]},
            "pricing": {"title": "Pricing", "items": [f"Starts at {ctx['price']}"]},
            "offer": {"title": "Offer", "items": [
                f"{p} for {ctx['price']}", clean(data.get("offer") or "[Current offer and end date]")]},
        }

    def framework_story(self, ctx, framework):
        """The persuasion flow spelled out step by step."""
        p, b, pain, t = ctx["product"], ctx["benefit"], ctx["pain"], ctx["target"]
        stories = {
            "aida": [("Attention", f"Hey {t}, is {pain} holding you back?"),
                     ("Interest", f"{p} gives you a simpler way to work."),
                     ("Desire", f"Picture being able to {b}."),
                     ("Action", f"Take the first step with {p} today.")],
            "pas": [("Problem", f"{pain[0].upper() + pain[1:]} is a real headache."),
                    ("Agitation", f"Each week it continues, it gets harder to {b}."),
                    ("Solution", f"{p} helps you fix that.")],
            "fab": [("Feature", self._first_feature(ctx)),
                    ("Advantage", f"It removes the friction of {pain}."),
                    ("Benefit", f"So you can {b}.")],
        }
        return [{"step": s, "text": x} for s, x in stories.get(framework, [])]

    @staticmethod
    def _first_feature(ctx):
        return ctx.get("first_feature") or "[Your main feature]"

    # ---------- scoring ----------
    @staticmethod
    def _visible_text(page):
        parts = [page["cta"]["subtext"]]
        parts += [f["a"] for f in page["faqs"]]
        for name in page["order"]:
            parts += page["sections"].get(name, {}).get("items", [])
        return "\n".join(parts)

    def score(self, page):
        """Rule-based copy checklist out of 100. Not a measured conversion rate."""
        head, cta = page["headline"], page["cta"]
        words = head.split()
        hero = f"{head}. {page['subheadline']}"
        checks = [
            ("Headline is 4-12 words", 4 <= len(words) <= 12, 15),
            ("Headline or subheadline speaks to 'you'", bool(re.search(r"\byou(r)?\b", hero, re.I)), 10),
            ("Headline mentions the benefit or pain point",
             bool(set(keywords(head, 20)) & set(page["keywords"])), 15),
            ("Has a power word", bool({w.strip("?.,!:").lower() for w in words} & POWER_WORDS), 10),
            ("CTA starts with an action verb", cta["button"].split()[0].lower() in ACTION_VERBS, 10),
            ("CTA button is 4 words or fewer", len(cta["button"].split()) <= 4, 5),
            ("Copy is easy to read", reading_ease(page["subheadline"]) >= 50, 10),
            ("Has real testimonials", not page["social_proof"]["is_template"], 15),
            ("No [placeholders] left", not re.search(r"\[[A-Z]", self._visible_text(page)), 10),
        ]
        total = sum(pts for _, ok, pts in checks if ok)
        return total, [{"check": n, "passed": bool(ok), "points": p} for n, ok, p in checks]

    # ---------- public ----------
    def generate(self, product, page_type="saas", framework="benefit",
                 tone="professional", **data):
        for value, allowed, name in ((page_type, self.t["page_types"], "page_type"),
                                     (framework, FRAMEWORKS, "framework"),
                                     (tone, self.t["tones"], "tone")):
            if value not in allowed:
                raise ValueError(f"Unknown {name}: {value}. Choose from {', '.join(allowed)}")
        config = self.t["page_types"][page_type]
        ctx = self._context(product, page_type, tone, data)
        features = self._list(data.get("features"), [])
        ctx["first_feature"] = features[0] if features else ""
        cta = self.cta(ctx, config["cta_type"])
        sections = self.body_sections(ctx, framework, data)
        page = {
            "product": ctx["product"], "page_type": page_type,
            "page_label": config["label"], "framework": framework, "tone": tone,
            "order": config["sections"],
            "headline": self.headline(ctx, framework),
            "subheadline": self.subheadline(ctx),
            "story": self.framework_story(ctx, framework),
            "benefits": self.benefits(ctx),
            "social_proof": self.social_proof(ctx, data),
            "cta": cta,
            "faqs": self.faqs(ctx, cta["button"]),
            "sections": sections,
            "keywords": keywords(f"{ctx['benefit']} {ctx['pain']}", 20),
            "generated_at": datetime.now().isoformat(timespec="seconds"),
        }
        page["score"], page["score_details"] = self.score(page)
        self.pages.append(page)
        return page

    def ab_variants(self, product, page_type="saas", count=3, **data):
        """Variants that differ by framework, best score first."""
        tone = data.pop("tone", "professional")
        data.pop("framework", None)
        usable = [f for f in FRAMEWORKS if f != "social_proof" or data.get("user_count")]
        variants = []
        for i in range(max(2, min(int(count), len(usable)))):
            page = self.generate(product, page_type, usable[i], tone, **data)
            page["variant"] = chr(65 + i)
            variants.append(page)
        return sorted(variants, key=lambda v: v["score"], reverse=True)

    def stats(self):
        if not self.pages:
            return {"total_pages": 0}
        return {"total_pages": len(self.pages),
                "by_type": dict(Counter(p["page_type"] for p in self.pages)),
                "average_score": round(sum(p["score"] for p in self.pages) / len(self.pages), 1)}


def to_text(page):
    """Plain-text version of a page, in the page type's section order."""
    out = [f"LANDING PAGE: {page['product']} ({page['page_label']})",
           f"Framework: {page['framework']} | Tone: {page['tone']} | Copy score: {page['score']}/100"]
    for name in page["order"]:
        if name == "hero":
            out += ["\n== HERO ==", page["headline"], page["subheadline"],
                    f"[ {page['cta']['button']} ]"]
            out += [f"  {s['step']}: {s['text']}" for s in page["story"]]
        elif name == "benefits":
            out += ["\n== BENEFITS =="] + [f"{b['icon']} {b['title']}: {b['text']}" for b in page["benefits"]]
        elif name in ("testimonials", "social_proof"):
            proof = page["social_proof"]
            label = " (TEMPLATE - replace with real customer quotes)" if proof["is_template"] else ""
            out += [f"\n== SOCIAL PROOF{label} =="] + proof["testimonials"] + proof["stats"]
        elif name == "faq":
            out += ["\n== FAQ =="] + [f"Q: {f['q']}\nA: {f['a']}" for f in page["faqs"]]
        elif name == "cta":
            c = page["cta"]
            out += ["\n== CALL TO ACTION ==", c["headline"], f"[ {c['button']} ]", c["subtext"]]
        else:
            s = page["sections"][name]
            out += [f"\n== {s['title'].upper()} =="] + [f"- {i}" for i in s["items"]]
    return "\n".join(out)
