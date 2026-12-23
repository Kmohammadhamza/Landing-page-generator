# AI Landing Page Generator

Free Online AI & Data Science Internship, Task **AI-CM-009** (Data Alcott Systems, www.freeinternships.in). Student code: DAS017904

Generates landing page copy for SaaS, e-commerce, course, service and app products using templates, simple NLP and copywriting frameworks.

## Setup
    pip install -r requirements.txt
    python main.py                      # demo of all page types and A/B variants
    python app.py                       # web app at http://127.0.0.1:5000
    python -m unittest discover -s tests

NLTK is optional. Without it, a regex tokenizer is used.

## Features
- Headline, subheadline, benefits, social proof, CTA and FAQ generation
- Page-type sections: problem, solution, features, curriculum, pricing, process and more
- Frameworks: AIDA, PAS, FAB, benefit-driven, social proof
- Five tones, A/B variants, rule-based copy score, testimonial templates
- Flask web interface and text download; `main.py` also saves JSON

## Files
| File | Purpose |
|---|---|
| `generator.py` | Generation, scoring, A/B variants |
| `nlp_utils.py` | Cleaning, tokens, keywords, readability |
| `copy_templates.json` | All copy templates |
| `app.py`, `templates/index.html` | Web interface |
| `main.py` | Command-line demo |

## Input tips
Write the benefit as an action ("save time on reports") and the pain point as an "-ing" phrase ("juggling multiple tools").

## Honest social proof
Testimonials, ratings and user counts are never invented. Unfilled items appear as [PLACEHOLDERS]; replace them before publishing. The social proof headline is used only when a real user count is given.
