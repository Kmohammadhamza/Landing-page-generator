# Project Report: AI Landing Page Generator (AI-CM-009)
Student code: DAS017904

## 1. Objective
Generate structured landing page copy for five business types from a few inputs: product, benefit, pain point and audience.

## 2. Design
Input -> text cleaning -> context -> template selection -> page sections -> copy score -> web page, text or JSON.

Templates are stored in `copy_templates.json`, so copy can be changed without editing code. No database is used. Each page type lists its own sections and CTA type.

## 3. NLP used
- Text cleaning and tokenization (NLTK if available, otherwise regex)
- Keyword extraction with stopword removal, to check that the headline mentions the benefit or pain point
- Flesch Reading Ease for readability (syllables are estimated)
- Rewording "your" to "their" or "our" so sentences read correctly

## 4. Copywriting frameworks
- **AIDA:** Attention, Interest, Desire, Action
- **PAS:** Problem, Agitation, Solution
- **FAB:** Feature, Advantage, Benefit

## 5. Conversion optimisation
The score adds points for headline length, speaking to "you", relevance, power words, a short action CTA, readability, real testimonials and no missing details. It is a heuristic checklist, not a trained model or a measured conversion rate. A/B variants use different frameworks; real visitor testing is needed to pick a winner.

## 6. Testing
Unit tests cover every page type, framework and tone combination, input errors, social proof rules, A/B variants and the web routes.

## 7. Limitations and future work
Template-based copy can sound repetitive and depends on well-phrased inputs. English only. Possible additions: a language model for rewriting, and tracking of real click-through data.
