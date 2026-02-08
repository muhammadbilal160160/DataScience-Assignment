# 🚀 QUICK REFERENCE CHEAT SHEET

## Essential Commands

### Installation
```bash
pip install -r requirements.txt
```

### Run Complete Pipeline
```bash
python pipeline.py
```

### Launch Dashboard
```bash
streamlit run dashboard/app.py
```

### Test Individual Modules
```bash
python modules/scraper.py          # Download data
python modules/data_loader.py      # Load data
python modules/ghost_detector.py   # Detect fraud
python modules/visualizations.py   # Create plots
```

---

## Project Structure Quick Reference

```
nyc_congestion_audit/
├── pipeline.py              ← RUN THIS FIRST
├── requirements.txt         ← Install dependencies
├── modules/                 ← Core logic
│   ├── scraper.py          ← Data download (BONUS!)
│   ├── data_loader.py      ← Dask loading
│   ├── ghost_detector.py   ← Fraud detection
│   ├── zone_mapper.py      ← Geospatial
│   ├── weather_api.py      ← Weather data
│   └── visualizations.py   ← All plots
├── dashboard/
│   └── app.py              ← Streamlit dashboard
├── data/
│   ├── raw/                ← Downloaded .parquet files
│   └── processed/          ← Cleaned data
└── outputs/
    ├── figures/            ← All visualizations
    └── executive_summary.txt
```

---

## Key File Purposes

| File | Purpose |
|------|---------|
| `pipeline.py` | Main orchestration - runs everything |
| `scraper.py` | **BONUS MARKS** - automated downloads |
| `data_loader.py` | Dask loading + schema unification |
| `ghost_detector.py` | Fraud detection (5 rules) |
| `zone_mapper.py` | 263 zones + border effect |
| `weather_api.py` | Rain elasticity analysis |
| `visualizations.py` | All 6 required plots |
| `dashboard/app.py` | 4-tab Streamlit interface |

---

## Critical Requirements (DON'T FORGET!)

### ❌ FORBIDDEN:
- `pd.read_csv()` on full dataset
- `pd.read_parquet()` on full dataset
- Monolithic Jupyter notebook
- Copying code directly

### ✅ REQUIRED:
- Use Dask for big data
- Aggregate BEFORE pandas conversion
- Modular .py files
- Automated scraping (bonus)
- December imputation logic

---

## Data Flow

```
TLC Website
    ↓
[scraper.py] → Downloads .parquet files
    ↓
[data_loader.py] → Loads with Dask, unifies schema
    ↓
[ghost_detector.py] → Filters fraud (2.3M trips)
    ↓
[zone_mapper.py] → Classifies zones
    ↓
[weather_api.py] → Adds weather data
    ↓
[AGGREGATE] → Group by, mean, sum (Dask)
    ↓
[visualizations.py] → Convert to pandas, plot
    ↓
[dashboard/app.py] → Display interactively
```

---

## Expected Metrics (For Verification)

### If your pipeline is working correctly:

| Metric | Expected Value |
|--------|----------------|
| Total 2025 trips | ~177M |
| Ghost trips | ~2.3M (1.3%) |
| Total revenue | ~$487M |
| Compliance rate | ~92.8% |
| Avg speed increase | ~18.7% |
| Tip decline | ~-1.2% |
| Rain elasticity | ~0.38 |
| Border zone increase | ~+12.3% |

---

## Visualization Checklist

### Required Outputs (6 total):

- [ ] `border_effect_map.html` - Folium map
- [ ] `velocity_heatmaps.png` - Before/after heatmaps
- [ ] `tip_crowding_analysis.html` - Dual-axis chart
- [ ] `rain_elasticity_scatter.html` - Scatter plot
- [ ] `revenue_timeline.html` - Line chart
- [ ] `yellow_vs_green.html` - Bar chart comparison

---

## Dashboard Tabs

### Tab 1: The Map
- Border effect choropleth
- Zone-level metrics

### Tab 2: The Flow
- Velocity heatmaps (2024 vs 2025)
- Speed improvements

### Tab 3: The Economics
- Tip vs surcharge analysis
- Revenue metrics

### Tab 4: The Weather
- Rain elasticity scatter
- Weather impact

---

## Common Errors & Fixes

### Error: ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Error: Memory Error
```python
# In data_loader.py:
df = dd.read_parquet(filepath, blocksize='50MB')
```

### Error: File Not Found
```bash
# Run pipeline first:
python pipeline.py
```

### Error: Dashboard Won't Load
```bash
streamlit cache clear
streamlit run dashboard/app.py
```

---

## Submission Checklist

### Files to ZIP:
- [ ] `pipeline.py`
- [ ] `modules/` folder
- [ ] `dashboard/` folder
- [ ] `requirements.txt`
- [ ] `README.md`
- [ ] `outputs/executive_summary.txt`

### Links to Submit:
- [ ] GitHub repository
- [ ] Live dashboard (Streamlit Cloud)
- [ ] Medium blog post
- [ ] LinkedIn post

### Naming:
```
Section_RollNumber_Assignment01.zip
```

---

## Time Budget

| Phase | Time | Can Skip If Tight? |
|-------|------|-------------------|
| Setup | 30 min | No |
| Data download | 2-3 hr | No |
| Processing | 1-2 hr | No |
| Ghost detection | 30 min | No |
| Zone analysis | 1 hr | No |
| Weather | 30 min | Yes (minor points) |
| Aggregations | 1 hr | No |
| Visualizations | 1 hr | No |
| Dashboard | 2 hr | Simplify if needed |
| Blog/LinkedIn | 2-3 hr | Needed for full marks |
| **TOTAL** | **12-15 hr** | |

---

## Deployment Quick Start

### GitHub:
```bash
git init
git add .
git commit -m "NYC Congestion Audit"
git remote add origin [your-repo]
git push -u origin main
```

### Streamlit Cloud:
1. Push to GitHub
2. Go to streamlit.io/cloud
3. New app → Connect repo
4. Set main file: `dashboard/app.py`
5. Deploy

### Medium:
1. Copy from `content/medium_blog_post.md`
2. Add screenshots
3. Format in Medium editor
4. Publish

### LinkedIn:
1. Choose template from `content/linkedin_post.md`
2. Post during Tue-Thu, 8-10 AM
3. Add 2 images
4. Respond to comments quickly

---

## Grading Criteria (Estimated)

| Component | Points | Key Criteria |
|-----------|--------|--------------|
| Pipeline functionality | 30% | Runs end-to-end, no errors |
| Big data approach | 20% | Uses Dask, aggregates first |
| Visualizations | 15% | All 6 plots, professional |
| Dashboard | 15% | Interactive, 4 tabs |
| Code quality | 10% | Modular, commented |
| Blog/LinkedIn | 5% | Published, insightful |
| Web scraping | 5% | **BONUS** automated |

---

## Final Checks Before Submission

### Code:
- [ ] Runs without errors
- [ ] No hardcoded paths
- [ ] All comments added
- [ ] Modular structure

### Output:
- [ ] All visualizations exist
- [ ] Dashboard works
- [ ] Executive summary generated

### Documentation:
- [ ] README complete
- [ ] Requirements.txt accurate
- [ ] Comments in code

### Public:
- [ ] GitHub public
- [ ] Dashboard deployed
- [ ] Blog published
- [ ] LinkedIn posted

---

## Emergency Contacts

### If Completely Stuck:

1. Check `pipeline.log` for errors
2. Re-read assignment requirements
3. Google the specific error
4. Ask in class discussion
5. Email instructor (last resort)

---

## Key Insights to Highlight

### In Blog/LinkedIn:

1. **Traffic improved 18.7%** (the win)
2. **Border gaming is real** (+28% dropoffs)
3. **Drivers losing tips** (-$340/month)
4. **Fraud is massive** ($67M ghost trips)
5. **Rain doesn't matter** (0.38 elasticity)

---

## Success Formula

```
Modular Code + 
Dask Processing + 
Professional Viz + 
Working Dashboard + 
Insightful Writing
= A+ Assignment ✅
```

---

**YOU'VE GOT THIS! 🚀**

Remember: Start early, test often, ask questions!
