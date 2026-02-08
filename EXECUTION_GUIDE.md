# 🚀 EXECUTION GUIDE - Step by Step

## ⏰ TIMELINE: Complete in 24 Hours

This guide breaks down the assignment into manageable chunks with time estimates.

---

## ✅ PRE-FLIGHT CHECKLIST (30 minutes)

### Step 1: Environment Setup

```bash
# Create project directory
mkdir nyc_congestion_audit
cd nyc_congestion_audit

# Copy all module files to correct locations
# (modules/, dashboard/, content/)

# Install dependencies
pip install -r requirements.txt
```

**Verify installation:**
```bash
python -c "import dask; import pandas; import streamlit; print('All imports successful!')"
```

### Step 2: Test Individual Modules

```bash
# Test scraper
python modules/scraper.py

# Test data loader
python modules/data_loader.py

# Test visualizations
python modules/visualizations.py
```

---

## 📥 PHASE 1: DATA ACQUISITION (2-3 hours)

### What happens:
- Downloads Yellow & Green taxi data for 2025, 2024 Q1, 2023 December
- ~30-50 GB of data
- Bonus marks for automated scraping!

### Execute:

```bash
# Option A: Run just the scraper
python modules/scraper.py

# Option B: Run full pipeline (includes scraping)
python pipeline.py
```

### Monitor progress:
- Watch console for download status
- Files saved to `data/raw/`
- Check for missing months

### Expected output:
```
✓ Downloaded: yellow_tripdata_2025-01.parquet
✓ Downloaded: yellow_tripdata_2025-02.parquet
...
✓ Downloaded: green_tripdata_2025-01.parquet
...
```

### ⚠️ Checkpoint:
- [ ] At least 20+ parquet files downloaded
- [ ] Total size ~30+ GB
- [ ] No error messages

---

## 🔧 PHASE 2: DATA PROCESSING (1-2 hours)

### What happens:
- Loads data with Dask (NO pandas!)
- Unifies schemas
- Filters ghost trips
- Classifies zones

### Execute:

```bash
# Pipeline handles this automatically
python pipeline.py
```

### Monitor progress:
- Watch for "PHASE 2" log messages
- RAM usage should stay <16GB
- Dask progress bars

### Expected output:
```
✓ Phase 2 Complete: Data loaded successfully
  Columns: ['pickup_time', 'dropoff_time', 'pickup_loc', ...]
  Partitions: 450
```

### ⚠️ Checkpoint:
- [ ] Data loaded successfully
- [ ] No memory errors
- [ ] Schema unification complete

---

## 🕵️ PHASE 3: GHOST DETECTION (30 minutes)

### What happens:
- Identifies fraudulent trips
- Creates audit log
- Calculates vendor fraud stats

### Expected output:
```
Ghost Trip Detection:
  Clean trips: 174,700,000
  Ghost trips: 2,300,000
  Removal rate: 1.3%
```

### ⚠️ Checkpoint:
- [ ] Ghost trips detected (~2M+)
- [ ] Audit log saved to `data/processed/`
- [ ] Vendor stats generated

---

## 🗺️ PHASE 4: ZONE ANALYSIS (1 hour)

### What happens:
- Maps 263 taxi zones
- Calculates border effect
- Analyzes compliance

### Expected output:
```
Surcharge Compliance Analysis:
  Boundary-Crossing Trips: 12,450,000
  With Surcharge: 11,555,600 (92.8%)
  Missing Surcharge: 894,400 (7.2%)
```

### ⚠️ Checkpoint:
- [ ] Zone classification complete
- [ ] Border effect calculated
- [ ] Compliance analysis done

---

## 🌧️ PHASE 5: WEATHER INTEGRATION (30 minutes)

### What happens:
- Fetches precipitation data
- Calculates rain elasticity
- Merges with trip data

### Expected output:
```
Rain Elasticity Analysis:
  Correlation coefficient: 0.42
  Elasticity: 0.38
  Interpretation: INELASTIC
```

### ⚠️ Checkpoint:
- [ ] Weather data fetched
- [ ] Elasticity calculated
- [ ] Wettest month identified

---

## 📊 PHASE 6: AGGREGATIONS (1 hour)

### What happens:
- Aggregates ALL data for visualization
- Creates heatmap data
- Calculates monthly metrics

### CRITICAL:
This is where you **aggregate BEFORE converting to pandas**!

### Expected output:
```
[5.1] Aggregating speed data for heatmaps...
[5.2] Aggregating tip and surcharge data...
[5.3] Calculating total surcharge revenue...
  Total 2025 Surcharge Revenue: $487.3 million
```

### ⚠️ Checkpoint:
- [ ] Heatmap data ready
- [ ] Monthly metrics calculated
- [ ] Revenue totals computed

---

## 🎨 PHASE 7: VISUALIZATIONS (1 hour)

### What happens:
- Generates all required plots
- Saves to `outputs/figures/`
- Creates maps and charts

### Expected files:
- `border_effect_map.html`
- `velocity_heatmaps.png`
- `tip_crowding_analysis.html`
- `rain_elasticity_scatter.html`
- `revenue_timeline.html`
- `yellow_vs_green.html`

### ⚠️ Checkpoint:
- [ ] All 6 visualizations created
- [ ] Files in `outputs/figures/`
- [ ] No plotting errors

---

## 📱 PHASE 8: DASHBOARD (2 hours)

### Setup Dashboard:

```bash
# Test dashboard locally
streamlit run dashboard/app.py
```

### Should see:
- 4 tabs (Map, Flow, Economics, Weather)
- Interactive charts
- Metric cards with values

### Deploy to Streamlit Cloud:

1. Push code to GitHub
2. Go to https://streamlit.io/cloud
3. Connect GitHub repo
4. Deploy `dashboard/app.py`
5. Get public URL

### ⚠️ Checkpoint:
- [ ] Dashboard runs locally
- [ ] All tabs working
- [ ] Charts interactive
- [ ] Deployed to cloud (optional but recommended)

---

## ✍️ PHASE 9: CONTENT CREATION (2-3 hours)

### Medium Blog Post:

1. Copy template from `content/medium_blog_post.md`
2. Add your specific findings
3. Insert screenshots from dashboard
4. Add your personal insights
5. Publish on Medium

### LinkedIn Post:

1. Choose version from `content/linkedin_post.md`
2. Customize with your results
3. Add 1-2 images
4. Post during peak time (Tue-Thu, 8-10 AM)

### ⚠️ Checkpoint:
- [ ] Medium blog published
- [ ] LinkedIn post published
- [ ] Links saved

---

## 📦 PHASE 10: SUBMISSION (1 hour)

### Create ZIP File:

```bash
# Create submission package
zip -r Section_RollNumber_Assignment01.zip \
    pipeline.py \
    modules/ \
    dashboard/ \
    requirements.txt \
    README.md \
    outputs/executive_summary.txt
```

### Submission Checklist:

**Files in ZIP:**
- [ ] `pipeline.py` (main script)
- [ ] `modules/` folder (all .py files)
- [ ] `dashboard/` folder (`app.py`)
- [ ] `requirements.txt`
- [ ] `README.md`
- [ ] `outputs/executive_summary.txt`

**Links Document:**
Create a `LINKS.txt` file:
```
GitHub Repository: [your-link]
Live Dashboard: [your-streamlit-link]
Medium Blog: [your-medium-link]
LinkedIn Post: [your-linkedin-link]
```

### Submit:
- Upload ZIP to course portal
- Submit LINKS.txt
- Double-check deadline!

---

## 🆘 EMERGENCY TROUBLESHOOTING

### If Pipeline Crashes:

**Error: Memory Issues**
```python
# In data_loader.py, reduce partition size:
df = dd.read_parquet(filepath, blocksize='50MB')
```

**Error: Files Not Found**
```bash
# Check data directory:
ls -lh data/raw/
```

**Error: Import Errors**
```bash
# Reinstall dependencies:
pip install -r requirements.txt --force-reinstall
```

### If Dashboard Won't Load:

```bash
# Check Streamlit version:
pip show streamlit

# Clear cache:
streamlit cache clear

# Run with verbose logging:
streamlit run dashboard/app.py --logger.level=debug
```

### If Scraper Fails:

- Check internet connection
- Verify TLC website is up
- Try manual download of 1-2 files
- Use fallback: download manually from TLC website

---

## ⏱️ TIME MANAGEMENT TIPS

### If Running Out of Time:

**Priority 1 (Must Complete):**
- Pipeline running end-to-end
- Basic visualizations working
- Dashboard functional

**Priority 2 (Important):**
- Medium blog post
- LinkedIn post
- README complete

**Priority 3 (Nice to Have):**
- Perfect dashboard styling
- Advanced analytics
- Extra visualizations

### Parallel Tasks:

While pipeline runs (2-3 hours):
- Write Medium blog
- Prepare LinkedIn post
- Set up GitHub repo
- Create presentation slides

---

## 📞 HELP RESOURCES

### If Stuck:

1. **Check Logs:** `pipeline.log` has detailed error messages
2. **Google Error:** Most errors have Stack Overflow solutions
3. **Dask Docs:** https://docs.dask.org
4. **Streamlit Docs:** https://docs.streamlit.io
5. **Office Hours:** Ask instructor/TA

### Quick Fixes:

```bash
# Restart pipeline from specific phase:
python -c "from pipeline import CongestionPricingPipeline; p = CongestionPricingPipeline(); p.phase_X()"
```

---

## ✅ FINAL PRE-SUBMISSION CHECKLIST

**Code Quality:**
- [ ] All code commented
- [ ] Modular structure (no monolithic notebook)
- [ ] No hardcoded paths
- [ ] Requirements.txt complete
- [ ] README comprehensive

**Functionality:**
- [ ] Pipeline runs end-to-end
- [ ] No errors in console
- [ ] All visualizations generated
- [ ] Dashboard launches
- [ ] Aggregations before pandas conversion

**Deliverables:**
- [ ] ZIP file created correctly
- [ ] GitHub repo public
- [ ] Dashboard deployed
- [ ] Medium blog published
- [ ] LinkedIn post published
- [ ] Links document ready

**Academic Integrity:**
- [ ] Code is original (not copied)
- [ ] Properly attributed any external code
- [ ] Conceptual help documented
- [ ] No plagiarism in blog/post

---

## 🎯 SUCCESS CRITERIA

### Your submission should:

✅ Run without user intervention
✅ Process 100M+ rows using Dask
✅ Generate all required visualizations
✅ Deploy working dashboard
✅ Include professional documentation
✅ Demonstrate original thought

### Bonus Points For:

⭐ Automated web scraping (implemented!)
⭐ Advanced fraud detection
⭐ Creative visualizations
⭐ Insightful analysis
⭐ Public engagement (blog/LinkedIn)

---

## 🎊 YOU'RE READY!

Follow this guide step-by-step and you'll complete the assignment successfully.

**Good luck! 🚀**
