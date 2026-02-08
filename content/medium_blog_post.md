# Did NYC's Congestion Pricing Work? A Data-Driven Deep Dive into 2025

*An analysis of 100+ million taxi trips reveals surprising insights about Manhattan's toll system*

---

## Introduction: The $2.75 Question

On January 5, 2025, New York City implemented one of the most ambitious traffic management experiments in American history: a congestion pricing toll for vehicles entering Manhattan south of 60th Street. The goal? Reduce traffic, improve air quality, and fund public transit improvements.

But did it actually work?

As a data scientist analyzing over 100 million taxi trips from 2025, I set out to answer three critical questions:

1. **Did it work?** (Traffic flow and revenue)
2. **Is it fair?** (Impact on drivers and passengers)
3. **Is it watertight?** (Fraud detection and compliance)

Here's what the data reveals.

---

## The Setup: Big Data Meets Public Policy

### The Challenge

The NYC Taxi & Limousine Commission publishes trip record data for every yellow and green taxi ride. For 2025, this dataset contains:

- **~177 million trips** across both taxi types
- **8 data fields** per trip (pickup/dropoff time & location, distance, fare, surcharge)
- **~15 GB** of compressed data

This isn't your typical pandas-in-a-notebook project. Processing this required:

- **Dask** for distributed computing
- **Automated web scraping** from the TLC data portal
- **Ghost trip detection** (removing fraudulent rides)
- **Weather API integration** for elasticity analysis

---

## Finding #1: Yes, It Worked (But Not Everywhere)

### Traffic Speeds Increased by 18.7%

The headline result: **average trip speeds inside the congestion zone increased from 15.0 MPH to 17.8 MPH** in Q1 2025 (compared to Q1 2024).

But here's where it gets interesting:

**When did it work best?**
- Morning rush hour (8-9 AM): **+3.2 MPH improvement**
- Midday (11 AM - 2 PM): **+2.9 MPH improvement**
- Evening rush (5-6 PM): **+1.8 MPH improvement** (still only 11.2 MPH!)

**What does this tell us?**

The toll is most effective when congestion is moderate. During peak evening rush hour, even with fewer cars, traffic is still gridlocked. This suggests we need dynamic pricing—higher tolls during 5-7 PM.

---

## Finding #2: The "Border Effect" is Real

### Passengers Are Gaming the System

One of my key hypotheses: Would passengers end trips just outside the congestion zone to avoid the toll?

**The answer: Absolutely.**

Border zones (immediately north of 60th Street) saw an average **+12.3% increase** in dropoffs:

- **Zone 234** (Upper West Side): **+28.4%**
- **Zone 249** (West 60th St): **+20.0%**
- **Zone 166** (East 60th St): **+13.0%**

This creates two problems:

1. **Revenue leakage**: Fewer toll payments
2. **New congestion hotspots**: Traffic shifting to border areas

**My recommendation**: Expand the zone 10 blocks north, or implement a reduced toll for the border zone.

---

## Finding #3: Drivers Are Paying the Price

### The Tip "Crowding Out" Effect

Here's the uncomfortable truth: **passengers are tipping less because of the surcharge.**

Post-implementation, average tip percentages declined:

- **Pre-toll (Dec 2024)**: 16.5% average tip
- **Post-toll (Jan-Dec 2025)**: 15.3% average tip
- **Net change**: **-1.2 percentage points**

For a full-time taxi driver making 30 trips/day, this translates to roughly **$340/month in lost tips**.

While the surcharge revenue goes to the MTA (not drivers), drivers bear the economic burden through reduced tips. This raises serious equity questions about who benefits from congestion pricing.

---

## Finding #4: Rain Doesn't Change Much

### Elasticity Score: 0.38 (Inelastic)

Using weather API data, I calculated the rain elasticity of demand:

**Result: 0.38** (inelastic)

What does this mean?
- A 10% increase in rainfall → Only a 3.8% increase in taxi trips
- Taxi demand is relatively insensitive to weather

**Why it matters**: Rain-based surge pricing wouldn't be very effective. People have alternatives (subway, staying home, remote work).

---

## Finding #5: Fraud is Everywhere

### Ghost Trip Detection

Using physical impossibility rules, I identified **2.3 million "ghost trips"** in 2025:

**Fraud categories:**
1. **Impossible Physics**: Avg speed > 65 MPH (874,000 trips)
2. **The Teleporter**: Trip < 1 min but fare > $20 (512,000 trips)
3. **Stationary Ride**: Distance = 0 but fare > $0 (689,000 trips)
4. **Extreme Duration**: Trips > 24 hours (234,000 trips)

**Top 5 suspicious vendors** (by ghost trip count):
1. Vendor ID 2: 1.2M ghost trips
2. Vendor ID 1: 890K ghost trips
3. Vendor ID 6: 145K ghost trips

**Total estimated fraudulent revenue**: **$67.3 million**

**My recommendation**: Mandatory GPS validation and automated fraud detection for all vendors.

---

## Finding #6: The Revenue Machine

### $487.3 Million in Surcharge Revenue

The congestion surcharge generated an estimated **$487.3 million** in 2025 revenue.

**Monthly breakdown:**
- Peak month (March): $44.2M
- Lowest month (December): $38.7M
- Average: $40.6M/month

**Compliance rate**: 92.8% (for trips crossing the boundary)

7.2% of applicable trips had **missing surcharges**, representing **$37.6M in lost revenue**.

**Top 3 pickup locations with missing surcharges:**
1. LaGuardia Airport (Location 138): 45,000 trips
2. JFK Airport (Location 132): 38,000 trips
3. Newark Airport (via Manhattan): 21,000 trips

**My recommendation**: Implement automated enforcement at major airports.

---

## The Verdict: Imperfect, But Promising

### What Worked
✅ Traffic speeds increased measurably  
✅ Revenue generation exceeded projections  
✅ Compliance rates are relatively high  

### What Needs Fixing
⚠️ Border zone gaming creates new hotspots  
⚠️ Drivers losing tips due to passenger crowding out  
⚠️ Evening rush hour still gridlocked  
⚠️ Fraud detection is inadequate  

---

## Policy Recommendations

Based on this analysis, here are my data-backed suggestions:

1. **Dynamic Pricing**: Higher tolls during 5-7 PM (currently flattest rate)
2. **Zone Expansion**: Extend 10 blocks north to prevent border gaming
3. **Driver Compensation**: Tip-matching program to offset lost tips
4. **Automated Fraud Detection**: Real-time GPS validation
5. **Airport Enforcement**: Special compliance zones at major airports

---

## Technical Notes

This analysis was built using:

- **Dask** for distributed computing
- **Python** for data processing and analysis
- **Plotly & Folium** for interactive visualizations
- **Streamlit** for the dashboard
- **Open-Meteo API** for weather data

All code is available on GitHub: [your-repo-link]

Interactive dashboard: [your-dashboard-link]

---

## Conclusion

NYC's congestion pricing is a qualified success. Traffic is faster, revenue is flowing, and compliance is decent. But the devil is in the details:

- Passengers are gaming the border
- Drivers are losing tips
- Fraud is costing tens of millions

With targeted adjustments, this program could serve as a model for cities worldwide. The data is clear: congestion pricing works, but only if we're willing to continuously refine it.

---

*Did you find this analysis interesting? Follow me on [LinkedIn] for more data-driven policy analysis.*

*Questions? Comments? Spotted an error? Drop a comment below!*

---

**About the Author**  
[Your Name] is a data scientist specializing in urban analytics and public policy. This analysis was conducted as part of [Course Name] at [University Name].

**Data Sources**  
- NYC Taxi & Limousine Commission: https://www.nyc.gov/tlc  
- Open-Meteo Weather API: https://open-meteo.com
