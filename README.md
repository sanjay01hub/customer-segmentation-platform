# AI Customer Segmentation Platform

A web app for small shops and students. Upload a sales file (or any CSV/Excel file) and get plain-language reports: who your best customers are, who is about to leave, what sells fast or slow, what to reorder, and a sales forecast. Works in **English and Tamil**.

**Live demo:** https://customer-segmentation-platform.onrender.com
(Free hosting: the first load can take about a minute to wake up.)

## What it does

| Feature | What you get |
|---|---|
| **Customer segments (RFM)** | Every customer gets a 1 to 5 score for Recency, Frequency and Monetary value, then falls into one of 8 groups: Champions, Loyal customers, Potential loyalists, New customers, Need attention, About to sleep, At-risk, Lost. Each group has advice and a ready-to-send WhatsApp/SMS message. Searchable, sortable customer table and CSV download. |
| **Predictions** | A 3-month sales forecast and a churn model that lists customers likely to stop buying. Models are tested on the file's own recent data and the page shows the accuracy, so weak results are labelled as weak. |
| **Fast and slow products** | Finds products that sell quickly or are stuck, with the likely reason and an idea to sell each one. |
| **Demand and best time** | Best months, weekdays and hours to sell, plus a simple next-month forecast per product. |
| **Who buys what** | Estimates which products suit children, men, women or older people from product names. |
| **Any-file report** | Upload any CSV/Excel file (sales, marks, attendance...) and get a data quality check, charts, findings and next steps. |
| **Stock check** | Shows what is out of stock, running low, overstocked or not selling, and how much to reorder. |
| **Grow my business** | A practical 4-week plan for a shop, based on its type, goal and area. |
| **Accessibility and mobile** | Phone-friendly layout, a text-size button (A+), skip link, print/PDF and WhatsApp share buttons. |

## Built with

- **Backend:** Python, Flask, Flask-Login, Flask-SQLAlchemy
- **Data and ML:** pandas, NumPy, scikit-learn (logistic regression, gradient boosting)
- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Database:** SQLite locally, any SQL database through `DATABASE_URL`
- **Hosting:** Render
- **Test data:** UCI Online Retail dataset

## How the predictions work

- **Forecast:** sales are added up by month (or week for short files). Several simple methods are tried, each one is checked by hiding the latest periods and predicting them, and the most accurate is used.
- **Churn:** a customer counts as having left if they did not buy in the next period (set from the file's own buying rhythm). Features are days since last purchase, purchase count, spend, usual gap and recent activity. The model is trained on an earlier date and tested on a later one it has not seen. Customers who stopped buying long ago are counted as "already lost" and are not scored.

## Run it on your computer

```bash
git clone https://github.com/sanjay01hub/customer-segmentation-platform.git
cd customer-segmentation-platform
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

Optional settings go in a `.env` file (never commit it):

```
SECRET_KEY=change-this-to-a-long-random-text
DATABASE_URL=sqlite:///app.db
```

## Sales file format

| Needed | Better results with |
|---|---|
| Quantity, unit price (or amount), date | CustomerID, Description or StockCode, InvoiceNo, Country, a Stock column |

Common names such as Qty, Price, OrderDate, SKU and Product are recognised. CSV and XLSX are best; the first 30 MB are accepted.

## Project layout

```
app.py              routes and login
segmentation.py     loading, cleaning and RFM scoring
analytics.py        overview, products, demand, audience, health score
insights.py         advice and messages for each customer group
predict.py          sales forecast and churn model
datareport.py       report for any file
stockreport.py      stock check
grow.py             business growth plan
translate.py        English to Tamil
templates/, static/ pages and styles
```

## How it started

The project began as a Python script (`segmentation_starter.py`) that clusters the UCI Online Retail data with RFM and K-Means. The script is still in the repository.

- **Dataset:** [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online-retail), about 540,000 transactions from a UK online store (2010 to 2011).
- **Steps:** clean the data (remove missing customer IDs, duplicates and cancelled orders), calculate Recency, Frequency and Monetary value, scale the features, choose k with the elbow method and silhouette score (best k = 3), cluster with K-Means and name each segment.

| Segment | Customers | Avg. recency (days) | Avg. orders | Avg. spend |
|---|---|---|---|---|
| Champions | 458 | 19.6 | 17.7 | 11,787 |
| Loyal customers | 2,797 | 45.1 | 3.2 | 1,077 |
| At-risk / Lost | 1,083 | 245.9 | 1.5 | 439 |

![Segment sizes](segment_sizes.png)
![K selection](k_selection.png)

The web app replaced the 3 K-Means groups with RFM scores and 8 named segments, because the rules are easier to explain to a shop owner.

To run the starter script:

```bash
pip install pandas scikit-learn matplotlib openpyxl
python segmentation_starter.py
```

It expects the dataset at `data/online+retail/Online Retail.xlsx`.

## Roadmap

- [x] Flask web app with login and file upload
- [x] Interactive charts (Chart.js)
- [x] SQL database for analysis history
- [x] Live deployment on Render
- [x] Sales forecast and churn prediction
- [x] English and Tamil
- [ ] LLM-generated marketing insights (advice today is rule-based)
- [ ] Real age and gender data for "Who buys what"

## Limits to know about

- Everything is worked out from the uploaded file only. The models cannot know about price changes, festivals, competitors or stock-outs.
- "Who buys what" is a guess from product names, not real age or gender data.
- Predictions are only as good as the data. Small or very short files get a "not enough data" message instead of a number.
- The Tamil text should be reviewed by a native speaker.

## Author

**Sanjay K**, B.E. Computer Science and Engineering, K. Ramakrishnan College of Technology
[LinkedIn](https://www.linkedin.com/in/sanjay-k-52a1a0341) · [GitHub](https://github.com/sanjay01hub)
