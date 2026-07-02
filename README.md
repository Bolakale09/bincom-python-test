# Bincom Basic Programming Test — Django Solution

Django implementation of the Bincom election-results test, covering all three questions.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install django
python manage.py runserver
```

Then open http://127.0.0.1:8000/

The SQLite database (`db.sqlite3`) is already populated from `bincom_test.sql`
(the original MySQL dump was converted to SQLite for portability — see note below).
No migration or import step is required to see the data.

## Pages

| Question | URL | Description |
|---|---|---|
| Home | `/` | Landing page with links to all 3 tools |
| Q1 | `/polling-unit-result/` | Chained LGA → Ward → Polling Unit select boxes; displays that polling unit's result per party |
| Q2 | `/lga-summed-result/` | Select an LGA; shows the **summed total** of all its polling units' results, calculated live from `announced_pu_results` (per the instructions, this deliberately does NOT use the `announced_lga_results` table) |
| Q3 | `/new-polling-unit-result/` | Form to enter and save results for ALL parties for a (new or existing) polling unit, using chained AJAX select boxes |

## Notes

- Models use `managed = False` and point at the original table names/columns
  (`lga`, `ward`, `polling_unit`, `party`, `announced_pu_results`, `announced_lga_results`),
  so the schema matches the supplied dump exactly.
- The original dump is MySQL syntax; I converted it to SQLite for this solution
  since it's the simplest zero-config way to run and demo the project. If you need
  MySQL specifically (e.g. because the grader expects it), swap the `DATABASES`
  setting in `bincom_project/settings.py` to point at a MySQL server and re-import
  the original `bincom_test.sql` — the Django models/views/templates don't change.
- A few `date_entered` fields in the original dump contain invalid `0000-00-00`
  values (MySQL allows this, SQLite/Django don't) — those fields are `.defer()`'d
  in the relevant queries so they don't crash page loads.
- Chained select boxes: Q1 uses simple GET-param reloads; Q3 uses small AJAX calls
  (`/ajax/load-wards/`, `/ajax/load-polling-units/`) for a smoother UX, per the
  "very user friendly" hint in the test.
"# bincom-python-test" 
