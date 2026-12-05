# Indian Startup Funding Analysis Dashboard

An interactive Streamlit dashboard for exploring Indian startup funding data (2015–2020) across overall market trends, individual startups, and investors.

**Live App:** https://indian-startup-analysis-by-prokash.streamlit.app/

---

## Features & Uses

### 1. Overall Analysis (Market Overview)
- **Key Metrics:** Total funding, maximum funding in a startup, average funding per startup, and total number of funded startups.
- **Month-on-Month Trend:** Track funding volume (`Total`) and deal frequency (`Count`) over time.
- **Sector Analysis:** Top 10 industry verticals visualized by total funding or deal count.
- **Type of Funding & City-wise Funding:** Compare top funding stages (`round`) and startup hubs (`city`).
- **Top Startups:** Switch between overall top 10 funded startups and year-wise top startups.
- **Top Investors:** Identify the most active/highest-investing investors (excluding undisclosed entries).
- **Funding Heatmap:** Year × Month heatmap highlighting seasonal funding activity.

### 2. StartUp Analysis (Company POV)
- View a startup's **Industry**, **Subindustry**, and **Location**.
- Inspect its **Funding Rounds** (`Date`, `round`, `investors`, `Amount in INR (Cr)`).
- Discover **Similar Companies** operating in the same industry vertical.

### 3. Investors Analysis (Investor POV)
- View an investor's **Most Recent Investments** and **Biggest Investments**.
- See **Generally Invests In** (top sectors and funding stages).
- Explore **Sectors**, **Stages**, and **Cities** invested in via pie charts.
- Track **YoY Investments** over time and find **Similar Investors**.

---

## Data Cleaning

> *Note: I am still in the learning phase, so the data cleaning pipeline in [`clean_data.py`](clean_data.py) was done with the help of AI.*

The following steps were applied to transform the raw `startup_funding.csv` dataset into the cleaned version:

- **Index & Columns:** Dropped the largely empty `Remarks` column, set `Sr No` as the DataFrame index, and renamed columns (`startup`, `vertical`, `subvertical`, `city`, `investors`, `round`, `amount`).
- **Date Parsing:** Fixed malformed date formats (e.g., `05/072018`, `12/05.2015`, `22/01//2015`) and converted `Date` to `datetime`.
- **Text & Encoding Cleanup:** Decoded literal UTF-8/byte escape sequences (e.g., `\xc2\xa0`, `\xe2\x80\x99`), stripped stray quotes/newlines, and collapsed duplicate startup names (e.g., `Big Basket` / `BigBasket`, `BigStylist.com` / `BigStylist`, `BYJU'S` / `Byju's`).
- **Standardization:** Unified city names (`Bengaluru` → `Bangalore`, `Gurugram` → `Gurgaon`, `New Delhi` → `Delhi`) and investment round labels (`Seed / Angle Funding` → `Seed / Angel`, `PrivateEquity` → `Private Equity`).
- **Investor Extraction:** Split comma-separated co-investors into individual rows (`explode`) so each investor can be analyzed independently.
- **Currency Conversion:** Cleaned numeric USD amounts and added `Amount in INR (Cr)`.

---

## Drawbacks & Limitations

1. **Many Null / Undisclosed Values:**
   - The raw dataset contains a large number of missing, `undisclosed`, `unknown`, and `N/A` funding amounts, as well as missing `SubVertical`, `Industry Vertical`, and `City` entries.
   - Undisclosed amounts are preserved as `NaN` rather than filled with `0`, so investors or rounds without disclosed figures display `"Undisclosed"` and are excluded from amount-based charts.
2. **Co-Investor Amount Attribution:**
   - Because comma-separated investors were exploded into separate rows (sharing the same `Sr No`), summing `amount` or `Amount in INR (Cr)` across all rows counts a multi-investor round once per co-investor unless deduplicated by `Sr No`.
3. **Missing Founders Information:**
   - The source dataset does not include founder names, so Company POV omits founder details.
4. **Static Historical Snapshot & Exchange Rate:**
   - Data covers **January 2015 – January 2020** only.
   - `Amount in INR (Cr)` uses a fixed conversion rate (`82.5 INR/USD`) rather than historical exchange rates at each funding date.

---

## Tech Stack

- **Python**
- **Streamlit**
- **Pandas**
- **Matplotlib**

---

## How to Run

1. **Activate the virtual environment and install dependencies:**
   ```powershell
   .venv\Scripts\pip install streamlit pandas matplotlib
   ```

2. **(Optional) Re-run the data cleaning script:**
   ```powershell
   .venv\Scripts\python clean_data.py
   ```

3. **Launch the Streamlit dashboard:**
   ```powershell
   .venv\Scripts\streamlit run startup.py
   ```

---

*Made by Prokash Ghosh*
