# BrightMart Sales Analytics — Take-home Assignment

**Level:** Fresher / entry level  **Time allowed:** 4 days  **Expected effort:** about 8–12 hours

---

## What you have to do

You've just joined the data team at **BrightMart**, a (fictional) retail company with customers across seven Indian cities. Management wants a simple, always-available **sales report for 2025**. The raw data is three CSV files, and some of it is messy.

Your job is to turn those files into a **live web page that anyone can open in a browser**. You'll do it in six steps:

1. **Python & NumPy basics.** Write a few small helper functions (email validation, text cleaning, statistics).
2. **Clean and analyse the data with pandas.** Remove duplicates, fix missing values and messy text, join the tables, and calculate revenue, KPIs and summaries.
3. **Answer business questions with SQL.** Load the clean data into a SQLite database, write 9 queries (plus 1 bonus), and run basic INSERT / UPDATE / DELETE statements.
4. **Visualise the data.** Create 4 charts with Matplotlib (Seaborn is optional).
5. **Generate a report from a template.** Fill the HTML template we provide with your numbers, tables, charts and written insights.
6. **Build and host a web app.** Serve the report and a small JSON API with Flask, and **deploy it on a free hosting platform** so it has a public URL.

We have already written the structure: file names, function names, and what each function must return. You fill in the parts marked `# TODO`. Automated tests tell you whether each part works.

> **What you submit:** a GitHub repository link, the **public URL** of your hosted app, and a short `NOTES.md`. See [Submission](#submission).

**You don't need prior deployment experience.** Step-by-step hosting instructions are in [Part 6](#part-6--web-app--hosting-15-pts).

---

## Project structure

```
assignment/
├── data/                     customers.csv, products.csv, orders.csv   (do not edit)
├── src/
│   ├── python_basics.py      PART 1  – Python & NumPy
│   ├── analysis.py           PART 2  – pandas cleaning & analysis
│   ├── database.py           PART 3  – SQLite loading & query runner
│   ├── charts.py             PART 4  – Matplotlib charts
│   └── report.py             PART 5  – fill the HTML template
├── sql/
│   ├── queries.sql           PART 3A – SELECT questions
│   └── crud.sql              PART 3B – INSERT / UPDATE / DELETE
├── templates/
│   └── report_template.html  PROVIDED – Jinja2 report template (do not change variable names)
├── app/
│   └── app.py                PART 6  – Flask web app
├── tests/                    self-check tests (do not edit)
├── notebooks/                optional – your EDA notebook (bonus)
├── reports/                  generated report + charts go here
├── requirements.txt
├── Procfile                  start command for hosting platforms
└── pytest.ini
```

## Getting started

Requires **Python 3.9 or newer**.

```bash
# 1. Create your own GitHub repo with these files and clone it, then:
cd assignment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Run the tests. Almost everything fails at first; that's expected.
pytest

# 3. Work part by part, re-running that part's tests:
pytest tests/test_python_basics.py -v
```

**Commit as you go.** We look at your Git history. Small commits with clear messages (for example, "Clean orders: drop duplicates, fill missing quantity") are much better than one big commit at the end.

## The data

| File | Rows | Columns |
|---|---|---|
| `customers.csv` | 200 | customer_id, customer_name, email, city, segment, signup_date |
| `products.csv` | 25 | product_id, product_name, category, unit_price (₹) |
| `orders.csv` | 1,525 | order_id, order_date, customer_id, product_id, quantity, discount, status |

**Business rules (use them everywhere):**
- `revenue = quantity × unit_price × (1 − discount)`
- A **valid sale** is an order with status `Delivered` or `Shipped`. `Cancelled` and `Returned` orders earn no revenue.

The data has deliberate quality problems. Finding and handling them is part of the task. The docstrings tell you exactly what to fix.

---

## Part 1 — Python & NumPy (10 pts)
**File:** `src/python_basics.py` **Tests:** `tests/test_python_basics.py`

- **1A, core Python:** `is_valid_email`, `normalize_city`, `count_by_key`, `chunk_list`.
- **1B, NumPy:** `array_stats` (ignores NaN), `min_max_scale`, `moving_average`. Use NumPy operations, not Python loops.

## Part 2 — pandas: cleaning & analysis (20 pts)
**File:** `src/analysis.py` **Tests:** `tests/test_analysis.py` **Try it:** `python -m src.analysis`

1. `load_data`: read the three CSVs.
2. `clean_customers` and `clean_orders`: fix the data problems. Return copies and never change the input.
3. `build_sales_table`: merge the tables and add `revenue` and `month`.
4. Summaries: `compute_kpis`, `monthly_revenue`, `top_products`, `category_summary`, `top_customers`.

The column names and order in each docstring matter. The report and the web app use them.

## Part 3 — SQL (20 pts)
**Files:** `src/database.py`, `sql/queries.sql`, `sql/crud.sql` **Tests:** `tests/test_database.py` **Try it:** `python -m src.database`

- In `database.py`, implement `create_database` (load the **cleaned** data into SQLite) and `run_query`.
- **3A. `queries.sql`** has 9 questions covering GROUP BY, JOINs, dates, LEFT JOIN, HAVING and a **subquery**. Q10 is a bonus with window functions.
- **3B. `crud.sql`** has 4 tasks: INSERT a product, UPDATE a price, INSERT a customer, DELETE cancelled orders.

Your SQL total revenue (Q2) must match your pandas `total_revenue`. The tests check this, so if they disagree, one of them has a bug.

## Part 4 — Visualization (10 pts)
**File:** `src/charts.py` **Tests:** `pytest tests/test_report_and_app.py -k charts` **Try it:** `python -m src.charts`

Make 4 charts: a **line** chart (monthly revenue), a **bar** chart (category revenue), a **histogram** (order values) and a **horizontal bar** chart (top 10 customers). Each needs a title, labelled axes with units, and readable labels. Matplotlib is required and Seaborn is allowed.

## Part 5 — Report from a template (15 pts)
**File:** `src/report.py` **Template:** `templates/report_template.html` (provided) **Try it:** `python -m src.report` → open `reports/sales_report.html`

- `build_report_context` collects every variable the template needs. The list is at the top of the template file.
- `generate_insights` returns at least **3 insights computed from the data**, not hard-coded sentences.
- `render_report` renders the template with Jinja2 and saves a single self-contained HTML file (charts embedded as base64).
- Set `PREPARED_BY` to your name.

## Part 6 — Web app & hosting (15 pts)
**File:** `app/app.py` **Tests:** `pytest tests/test_report_and_app.py -v`

### 6A. Build the app
Implement the endpoints listed at the top of `app/app.py`: `/` (the report), `/api/kpis`, `/api/top-products?n=5` (with input validation) and `/api/monthly-revenue`. `/health` is done for you as an example.

```bash
flask --app app.app run --debug      # then open http://127.0.0.1:5000
```

### 6B. Host it (deploy)
Deploy to **any free platform** and make sure the public URL works. Two common options:

**Option 1: Render (render.com)**
1. Push your code to GitHub, including the `data/` folder.
2. On Render, create a **New → Web Service** and connect your GitHub repo.
3. **Root directory:** `assignment` (if your repo has this folder) or leave it empty.
4. **Build command:** `pip install -r requirements.txt`
5. **Start command:** `gunicorn app.app:app`
6. Choose the free instance type and deploy. Your URL looks like `https://<name>.onrender.com`.
7. Free instances sleep when idle, so the first visit can take up to a minute. That's fine.

**Option 2: PythonAnywhere (pythonanywhere.com)**
1. Create a free account, open a **Bash console**, and `git clone` your repo.
2. Create a virtualenv and `pip install -r requirements.txt`.
3. On the **Web** tab, add a new web app → *Manual configuration*, and set the virtualenv path.
4. Edit the WSGI file so it adds your project folder to `sys.path` and does `from app.app import app as application`.
5. Reload the web app. Your URL is `https://<username>.pythonanywhere.com`.

Railway, Fly.io, Koyeb and similar platforms are fine too. Document what you used in `NOTES.md`.

**Before you submit, check:** `<your-url>/health` returns `{"status": "ok"}` and `<your-url>/` shows the full report with charts.

---

## Bonus (optional, up to +10 pts)
Pick any. Quality beats quantity.
- SQL Q10 (window functions).
- `notebooks/eda.ipynb`: a short exploratory notebook with your own extra findings.
- A `Dockerfile` that runs the app.
- A "Download as PDF" option for the report.
- A GitHub Actions workflow that runs `pytest` on every push.

## Submission
Send us:
1. **GitHub repository link** (public, or give us access).
2. **Live app URL.**
3. **`NOTES.md`** in the repo root (about half a page) containing:
   - how to run your project locally
   - where and how you deployed it
   - any assumptions you made and any problems you hit
   - what you'd improve with more time
   - roughly how long you spent
4. Your generated `reports/sales_report.html` committed to the repo.

## How you'll be evaluated

| Area | Points |
|---|---|
| Part 1: Python & NumPy | 10 |
| Part 2: pandas cleaning & analysis | 20 |
| Part 3: SQL queries + CRUD | 20 |
| Part 4: Visualization | 10 |
| Part 5: Report from template | 15 |
| Part 6: Web app + live deployment | 15 |
| Code quality, Git history, NOTES.md | 10 |
| **Total** | **100** (+10 bonus) |

Passing tests is necessary but not enough. We also read your code: is it clear, does it avoid repetition, and does it use pandas and NumPy properly rather than loops? Expect a short follow-up call where you walk us through your solution.

## Rules
- Do not edit the files in `tests/` or `data/`, or the variable names in the template.
- You may use documentation, Stack Overflow and AI assistants. **You must understand and be able to explain every line you submit.** We will ask.
- If something is unclear, make a reasonable assumption and write it in `NOTES.md`.

Good luck!
