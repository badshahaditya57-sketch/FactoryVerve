# FactoryVerve — evidence-based business case (14 Dec 2026)

**Status:** Commercial hypothesis for Pitch It Up, E-Summit IIT Patna. FactoryVerve has a **working software demonstration**, not paid customers, an industrial pilot or validated savings. Never present projections as observed customer outcomes.

## 1. Target wedge and customer

- **Early adopter:** small manufacturing business with 2–10 critical rotating assets (motors, conveyor drives, pumps), recurring breakdowns and limited maintenance instrumentation.
- **Buyer:** proprietor, plant manager or maintenance lead who can quantify machine downtime, lost output and repair frequency.
- **Problem:** unplanned stops, limited visibility, and difficulty turning raw measurements into prioritized maintenance tasks.
- **Product now:** synthetic sensor simulation, explainable anomalies, work orders, ROI what-if calculator.
- **Product not yet delivered:** installed physical sensors, actual field failure prediction, benchmarked alerts on the buyer's machines, or customer cost savings.

## 2. Evidence, provenance and limits

| Claim | Verifiable support | What NOT to conclude |
|---|---|---|
| India's manufacturing MSME sector is sizeable | Ministry of MSME dashboard shows **1,84,45,816** registered/UAP-inclusive manufacturing enterprises as of **11 August 2026**; https://dashboard.msme.gov.in/ | These are **not** 1.84 crore paying FactoryVerve customers or all sensor-ready factories. |
| Modern maintenance is associated with lower unplanned downtime | NIST / Thomas & Weiss (2021), U.S. manufacturer survey comparing maintenance approaches; https://www.nist.gov/publications/maintenance-costs-and-advanced-maintenance-techniques-manufacturing-machinery-survey | This is **not** an India-specific causal guarantee or FactoryVerve saving. |
| Laboratory test rigs support measurable fault-condition classification | UCI Condition Monitoring of Hydraulic Systems, 2,205 measured cycles; DOI 10.24432/C5CW21; https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems | A lab cooler-state classifier does **not** predict future motor breakdowns in an MSME factory. |

**TAM discipline:** Apply a bottom-up, verified serviceable market model after determining what proportion of local businesses actually own compatible machines, can install sensors, and will pay. Until then, describe the Udyam manufacturing figure only as broad ecosystem context.

## 3. Indicative pricing hypothesis — NOT validated

Proposed **Growth Pilot**: ₹1,999/month **per monitored machine**, an assumed one-time sensor kit of ₹2,500 per machine, and ₹6,000 illustrative deployment/setup cost per customer. These are planning inputs only. Installation, warranties, ongoing service support and taxes may substantially change actual economics.

Alternative options to test in interviews: ₹999/month basic alerts; ₹1,999/month multi-signal monitoring; bundled setup vs separate installation. The dashboard should let users change every key variable instead of promising a fixed ROI.

## 4. Transparent first-year customer example

| Input | Hypothetical value |
|---|---:|
| Monitored machines | 3 |
| Hours lost per event | 6 |
| Events annually across monitored machines | 8 |
| Estimated contribution lost per hour | ₹15,000 |
| Hypothetical share of loss avoided | 30% |
| Subscription / machine / month | ₹1,999 |
| One-time sensor cost / machine | ₹2,500 |
| One-time deployment & setup | ₹6,000 |

**Formulas:**
- Annual downtime exposure = hours/event × events/year × contribution loss/hour = **₹7,20,000**.
- Annual first-year subscription = machines × monthly fee × 12 = **₹71,964**.
- One-time sensor and setup = machines × kit cost + setup = **₹13,500**.
- Total customer first-year cost = **₹85,464**.
- Hypothetical avoided losses at 30% = **₹2,16,000**.
- Hypothetical net benefit = avoided loss − first-year cost = **₹1,30,536**.
- Break-even avoidance = cost / exposure = **11.87%**.
- Illustrative ROI on customer spending = net benefit / first-year cost = **152.74%**.

| Avoided loss assumption | Avoided cost | Net first-year customer value |
|---|---:|---:|
| 10% (downside) | ₹72,000 | **–₹13,464** |
| 20% (moderate) | ₹1,44,000 | **₹58,536** |
| 30% (base hypothesis) | ₹2,16,000 | **₹1,30,536** |
| 40% (upside) | ₹2,88,000 | **₹2,02,536** |

**These are hypothetical calculations, not evidence that the system avoids any breakdowns.** The model omits potential false alarms, technician response cost, downtime to install, data access, connectivity, sales costs, GST and liability. Do not use the ROI or subscription as proven until confirmed through interviews and a monitored pilot.

## 5. Business-model evaluation milestones

| Milestone | Minimum evidence | Current |
|---|---|---|
| Problem discovery | 10 documented conversations with owners/maintenance leads, with permission to summarize | Not done |
| Price validation | At least 5 explicit responses to price cards with numbers and objections | Not done |
| Technical pilot | Baseline vibration/temperature on 2–3 machines with real sensors and abnormal-condition tests | Not done |
| Diagnostics assessment | False alarms per machine-day, sensitivity on repeated controlled faults, calibration, stress tests | Not done |
| Economics | Real sensor BOM quotes, installation time, support hours, retention willingness, pilot downtime logs | Not done |
| Commercial proof | At least one written letter of interest, trial agreement or paid pilot | Not done |

## 6. Ten-question customer discovery script (record evidence, never invent answers)

1. Which three machines cause most disruption when they stop?
2. How many unexpected stops happened in the last 3 months, and where is that logged?
3. How long is an average stop, and how do you estimate lost contribution margin?
4. How do staff currently identify bearing wear, misalignment or overheating?
5. What sensors or PLCs exist, and who can approve retrofits?
6. Which connectivity, security and language requirements matter?
7. What warning is useful: minutes, hours or days? What false-alarm rate is acceptable?
8. Would a mobile/WhatsApp alert and maintenance task be more useful than a full dashboard?
9. Would you trial a monitoring kit at ₹999, ₹1,999 or ₹3,499/month per machine, plus installation? Why?
10. If a no-cost 2-week pilot generated useful warnings, who would authorize a paid continuation?

Capture: company type and location, interview date, decision-maker role, machine type, downtime evidence, price reaction, objections, permission to quote. Do not put personal phone numbers or names on public GitHub.

## 7. Pitch positioning

"We are building an affordable retrofit machine-health monitoring workflow for small Indian manufacturers. Our software prototype demonstrates sensor interpretation, fault scenarios and maintenance work orders. We've validated a **narrow laboratory classification task** on measured public data, but **real industrial predictive accuracy and savings remain unproven**. Our next step is paid-customer discovery and a monitored motor pilot."

This is a credible pre-pilot positioning; avoid statements such as "we prevent 30% of downtime" or "99.55% real-factory fault prediction".
