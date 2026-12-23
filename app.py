"""Flask web interface. Run: python app.py, then open http://127.0.0.1:5000"""
from flask import Flask, Response, render_template, request

from generator import FRAMEWORKS, LandingPageGenerator, to_text

app = Flask(__name__)
FIELDS = ("benefit", "pain_point", "target", "features", "price", "trial_days",
          "guarantee_days", "support", "user_count", "rating", "testimonials", "offer")


@app.route("/", methods=["GET", "POST"])
def index():
    gen = LandingPageGenerator()
    form, page, variants, error = request.form, None, None, None
    if request.method == "POST":
        data = {k: form.get(k, "") for k in FIELDS}
        product = form.get("product", "")
        kind = form.get("page_type", "saas")
        tone = form.get("tone", "professional")
        try:
            if form.get("action") == "ab":
                variants = gen.ab_variants(product, kind, 4, tone=tone, **data)
            else:
                page = gen.generate(product, kind, form.get("framework", "benefit"), tone, **data)
                if form.get("action") == "download":
                    return Response(to_text(page), mimetype="text/plain",
                                    headers={"Content-Disposition": "attachment; filename=landing_page.txt"})
        except ValueError as exc:
            error = str(exc)
    return render_template("index.html", form=form, page=page, variants=variants, error=error,
                           types=gen.t["page_types"], tones=gen.t["tones"], frameworks=FRAMEWORKS)


if __name__ == "__main__":
    app.run(debug=False)
