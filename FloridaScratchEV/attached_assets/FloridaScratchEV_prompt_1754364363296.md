Build a Python 3.12 Replit project called **FloridaScratchEV**.

**Dependencies**
- requests
- pandas
- beautifulsoup4 (only as a fallback if the JSON endpoint ever disappears)

`poetry add requests pandas beautifulsoup4` or use `pip install …`.

---

### 1 Data pull
1. Set  
   ```python
   TOP_URL = "https://floridalottery.com/api/rest/scratch-off?topRemaining=true"
   ```  
   (This is the same JSON payload the Top-Remaining-Prizes page hydrates.)
2. `fetch_json()` → `requests.get(TOP_URL, headers={"User-Agent": "Mozilla/5.0"}).json()`
3. `normalize(data)` → `pandas.json_normalize` keeping:  
   `gameId, name, price, topPrizesStart, topPrizesRemaining, totalTicketsStart, totalTicketsRemaining`.
4. Add columns  
   ```python
   df["remaining_ratio"] = df.topPrizesRemaining / df.topPrizesStart
   df["top_hit_prob"] = df.remaining_ratio / (df.totalTicketsRemaining / df.totalTicketsStart)
   ```
5. Cache the raw JSON plus timestamp in `scratch_data.sqlite` (SQLite + `df.to_sql`).

---

### 2 Knapsack optimiser
* Function `best_combo(df, budget)`  
  - Items = each row where `price <= budget`  
  - Weight = `price`, value = `top_hit_prob`  
  - Classic 0/1 dynamic‑programming knapsack to maximise cumulative `top_hit_prob` within budget  
  - Return list of `(count, name, price)` and expected combined probability.

---

### 3 CLI
```python
if __name__ == "__main__":
    budget = int(input("Budget ($): "))
    recs, prob = best_combo(df, budget)
    print(f"\nRecommended purchase for ${budget}:")
    for n, name, c in recs: print(f"  {n} × ${c}  {name}")
    print(f"\nTotal top‑prize hit probability (approx): {prob:.6%}")
```

---

### 4 Scheduler
Add a Replit **Cron job** that runs `python main.py --refresh` daily; on flag `--refresh` just call `fetch_json()` and update the cache.

---

#### Optional shortcut
If the public endpoint changes, switch to RapidAPI’s “florida‑lottery‑scratch‑off‑tickets‑data”; set `RAPIDAPI_KEY` in Secrets and replace `TOP_URL` with:

```python
TOP_URL = "https://florida-lottery-scratch-off-tickets-data.p.rapidapi.com/all"
headers = {"X-RapidAPI-Key": os.getenv("RAPIDAPI_KEY")}
```

---

**Run it**
1. Click “Run” to install deps (Replit auto‑detects `requirements.txt`).
2. Enter a budget, e.g. `60`.
3. Read your buy list and probability.
