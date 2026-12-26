# Agentic Maritime Decision Intelligence

### Strait of Hormuz | Maritime Risk, Simulation and Economic Decision Support

An end-to-end research-based decision intelligence platform
combining historical maritime analytics, predictive modeling,
Monte Carlo simulation, risk-aware economic optimization,
LangGraph orchestration and retrieval-augmented AI.

Developed as an extension of maritime supply chain research
at IIT Kharagpur.

## Business problem

Maritime disruptions create cascading schedule delays,
uncertain recovery requirements and financial exposure.

The platform helps decision-makers evaluate:

- Expected operational disruption
- Alternative schedule recovery policies
- Financial consequences of recovery decisions
- Budget and tail-risk feasibility
- Required management constraint adjustments
- Evidence-backed management recommendations

## Product demonstration

### Maritime Intelligence Dashboard

![Maritime Intelligence Dashboard](docs/images/dashboard-overview.png)

The operational overview presents source-attributed maritime
status, research dataset coverage and geographic intelligence.

The application distinguishes operational disruption from
formal legal closure and separates observed information
from hypothetical simulation results.

The screenshot represents a dated application demonstration,
not an independently verified live operational assessment.

## Key validated results

| Metric | Result |
|---|---:|
| Historical predictive dataset | 1,008 port calls |
| Predictive dataset vessels | 178 |
| Predictive dataset ports | 81 |
| Simulation network | 604 port calls |
| Simulation network vessels | 155 |
| Simulation network ports | 19 |
| Deterministic records independently replayed | 48,320 |
| Deterministic replay error | 0 hours |
| Predictive holdout MAE | 9.14 hours |
| MAE improvement over global median | 23.26% |
| Observed prediction interval coverage | 91.58% |
| Reference Monte Carlo replications | 5,000 |
| Reference stochastic call-policy outcomes | 15,100,000 |
| Maximum reference simulated delay reduction | 76.78% |
| Economic sensitivity configurations | 625 |
| Reference modeled cost reduction | 28.02% |
| Automated tests passed | 202 |

## Reference business case

Under the specified hypothetical disruption and
financial assumptions:

| Economic metric | Result |
|---|---:|
| Expected cost without recovery | USD 10,461.34 |
| Recommended policy expected cost | USD 7,530.12 |
| Expected modeled net benefit | USD 2,931.22 |
| Expected modeled cost reduction | 28.02% |
| Recovery expenditure | USD 2,000.00 |

Recommended policy: P3, proportional 25% recovery.

Financial values are normalized per assessed port-call
outcome and do not represent realized company savings.

## System architecture

```mermaid
flowchart TD
    A[Historical maritime data] --> B[Data validation]
    B --> C[Predictive intelligence]
    B --> D[Disruption simulation]
    D --> E[Stochastic risk analytics]
    E --> F[Economic policy optimization]
    C --> G[LangGraph orchestration]
    F --> G
    H[Research documentation] --> G
    I[Gemini language interpretation] --> G
    G --> J[Management decision workspace]
    J --> K[Independent human review]
```

## Management workspace

Two operating modes are available:

- Structured decision workspace without an LLM requirement.
- Natural-language AI management assistant using Gemini.

The system supports policy comparison, infeasibility
diagnostics, research evidence retrieval, analytical execution
traces and downloadable management decision briefs.

The language model interprets requests and supports
explanations. Numerical decisions are computed by
validated Python analytical tools.

## Technology stack

Python, Pandas, NumPy, SciPy, Scikit-learn, XGBoost,
Monte Carlo simulation, LangChain, LangGraph, Gemini,
Pydantic, Streamlit, Plotly and Pytest.

## Installation

Use Python 3.13.9 for the verified local environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

For the AI assistant, configure local credentials using
the provided `.env.example` template.

Never commit API keys.

## Launch the application

```bash
PYTHONPATH="$PWD" python -m streamlit run strait_of_hormuz_v2/app.py
```

## Technical documentation

- [Predictive intelligence](docs/predictive-intelligence.md)
- [Stochastic intelligence](docs/stochastic-intelligence.md)
- [Economic decision intelligence](docs/economic-decision-intelligence.md)
- [Agentic AI intelligence](docs/agentic-ai-intelligence.md)
- [Release verification](docs/release-verification.md)
- [Independent research verification](docs/verification-report.md)
- [Mathematical formulation](docs/mathematical-formulation.md)
- [Reproducibility](docs/reproducibility.md)
- [Research limitations](docs/limitations.md)

## Research boundaries

This platform is a research prototype, not a calibrated
geopolitical forecasting system.

Disruption probabilities, recovery effectiveness and
financial assumptions require further empirical validation.

Predictive dwell uncertainty remains separate from
incremental disruption simulation.

Economic optimization selects among five predefined
recovery policies. Warehouse release optimization
remains future research.

Operational feasibility, research approval and commercial
data-distribution permissions require independent review.

All operational recommendations require human approval.

---

# Original Research Documentation

The following section preserves the historical research
framework, methodology and deterministic experiments.

---

# 🌊 Vessel Schedule Recovery under Disruptions in the Strait of Hormuz

### From Problem Understanding to Data-Driven Schedule Recovery Experiments & Decision Support

**M.Tech Thesis | Operations Research and Data Analytics (ORDA)**  
**Indian Institute of Technology Kharagpur**

## 📌 Project Overview

The Strait of Hormuz is one of the world's most strategically important maritime chokepoints, playing a critical role in global energy transportation and international trade. Disruptions in this region can create significant challenges for maritime transportation networks, affecting vessel schedules, cargo movement, shipping costs, and supply-chain continuity.

This research focuses on **Vessel Schedule Recovery under Geopolitical Disruptions**, investigating how maritime disruptions can propagate across successive vessel port calls and how alternative recovery strategies can help mitigate schedule delays.

The project has evolved through two major phases:

- 🔍 **Problem Understanding & Research Framework:** Examined the geopolitical significance of the Strait of Hormuz, its impact on maritime trade, existing vessel schedule recovery approaches, and relevant research gaps. Based on this analysis, a broader Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP) framework was proposed.

- ⚙️ **Simulation & Decision-Support Development:** Developed a Python-based experimental framework using historical Maersk vessel port-call data. The study evaluates 16 hypothetical disruption scenarios across five recovery policies and analyses their impact on vessel schedule performance.

### 🎯 Current Research Focus

The completed computational study establishes a simulation-based foundation for analysing disruption-induced vessel delays and comparing schedule-recovery policies. An interactive Streamlit dashboard was also developed to support scenario exploration and decision comparison.

The broader research direction is to extend this work towards dynamic, optimization-based vessel schedule recovery under geopolitical and operational uncertainty.

## 🌍 2. Problem Background: Why the Strait of Hormuz?

The **Strait of Hormuz** is one of the world's most important maritime chokepoints, connecting the Persian Gulf with the Gulf of Oman and the Arabian Sea. Its strategic location makes it a critical passage for global energy transportation and international maritime trade.

### 🛢️ Importance in Global Trade

- Approximately **20 million barrels per day** of crude oil and petroleum products transit through the Strait, representing around 20% of global petroleum consumption.
- Approximately **20% of global LNG trade**, primarily originating from Qatar, passes through this corridor.
- Around **13% of global chemical trade** depends on this maritime route.
- At its narrowest point, the Strait is approximately **33 km wide**, making it a strategically sensitive maritime chokepoint.

### ⚠️ Impact of Geopolitical Disruptions

A disruption in the Strait can have consequences beyond the immediate restriction of vessel movements:

- **Maritime Traffic:** Reduced vessel transits can interrupt established shipping schedules and delay cargo movements.
- **Energy Supply:** Disruptions can affect the transportation of crude oil, LNG, LPG, and other energy products.
- **Shipping Costs:** Increased freight rates and war-risk insurance premiums can raise maritime transportation costs.
- **Supply-Chain Continuity:** Delayed shipments can affect import-dependent economies and interconnected supply chains.
- **Operational Uncertainty:** Changing security conditions and route accessibility make vessel scheduling and recovery decisions more difficult.

### 🇮🇳 Implications for India

India's dependence on energy imports makes disruptions in the Strait particularly relevant to its energy security.

According to the material presented in the mid-semester evaluation:

- Approximately **45% of India's crude oil imports** traditionally depended on the Strait of Hormuz.
- A significant share of India's LNG and LPG imports is transported through this corridor.
- Disruptions can increase the uncertainty surrounding energy supply, transportation costs, and import logistics.

### 💡 Research Motivation

These challenges motivate the need for a systematic approach to understanding maritime schedule disruptions and evaluating recovery decisions.

Rather than considering a disruption as an isolated delay, this research examines how its effects can propagate across successive vessel port calls and how alternative recovery policies can help restore schedule performance.

## 🚢 3. Understanding Vessel Schedule Disruption and Recovery

### ⏱️ How Does a Delay Propagate?

A vessel typically operates through a sequence of scheduled port calls. Under normal operating conditions, it follows its planned schedule, arriving at and departing from successive ports as expected.

However, when a disruption occurs, the vessel may experience a delay at one port. If no recovery action is taken, the remaining delay can carry forward to subsequent port calls, resulting in a **cascading schedule disruption**.

For example:

**Normal Schedule**

`Port A → Port B → Port C`

The vessel reaches each port according to its planned schedule.

**After a Disruption**

`Port A (+ Delay) → Port B (Late) → Port C (Still Late)`

An initial delay at Port A affects the arrival schedule at Port B and may continue to affect subsequent port calls.

### 🔄 Existing Vessel Schedule Recovery Strategies

The preliminary literature review identified several approaches used to manage vessel schedule disruptions:

| Recovery Strategy | Description |
|---|---|
| ⚡ Speed Adjustment | Modifying vessel speed to recover schedule time. |
| ⏭️ Port Skipping | Skipping selected port calls to reduce accumulated delays. |
| 🔁 Port Swapping | Changing the sequence of port visits. |
| 📦 Transshipment | Transferring cargo to alternative vessels or services. |
| 🗺️ Rerouting | Selecting alternative routes when the planned route is disrupted. |
| 📅 Dynamic Rescheduling | Revising vessel schedules as new information becomes available. |

### 🎯 Research Focus

The central research question is not simply how to measure the initial disruption, but how its impact spreads through a vessel's schedule and how recovery decisions can reduce the resulting delays.

This provides the foundation for studying vessel schedule recovery under changing geopolitical and operational conditions.

## 📚 4. Literature Review and Research Gap

The preliminary literature review examined existing research on vessel schedule disruptions, maritime schedule recovery, and seafarer-related operational challenges.

### 📖 Selected Studies Reviewed

| Study | Research Area | Methodology | Recovery / Response | Identified Gap |
|---|---|---|---|---|
| Watanabe et al. (2024) | Vessel schedule delays | AIS Data Analysis | Analysis of observed delay and recovery behaviour | Does not address geopolitical disruptions or optimize recovery decisions. |
| Kowatari & Shibasaki (2025) | Schedule disruptions in liner networks | Multi-Agent Simulation | Simulation of schedule recovery strategies | Geopolitical disruptions are not integrated. |
| Bhatia et al. (2025) | Crew fatigue, workload, and long working hours | Seafarer Survey and Qualitative Analysis | Workload, working/rest conditions, and crewing | Crew-related factors are not linked to vessel schedule recovery. |
| Yang et al. (2025) | Crew well-being and shore leave | Analytic Hierarchy Process (AHP) | Shore leave, work–life balance, and organizational support | Crew welfare is not integrated with vessel disruption and recovery. |

### 🔍 Research Gap Identified

The literature review highlighted several aspects that motivated the proposed research direction:

- **Geopolitical Disruption:** The need to examine vessel schedule recovery under evolving geopolitical disruptions rather than treating disruptions only as conventional operational delays.
- **Dynamic Route Accessibility:** The need to account for changing route availability due to physical, security, regulatory, and geopolitical conditions.
- **Operational and Economic Uncertainty:** The importance of considering fuel, delay, insurance, and risk-related costs when evaluating recovery decisions.
- **Repeated Recovery Decisions:** The need for a dynamic approach in which recovery decisions can be revised as new disruption information becomes available.

### 💡 Proposed Research Direction

These observations motivated the formulation of the **Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP)**.

The proposed framework aimed to move beyond conventional schedule recovery by incorporating evolving disruptions, changing route accessibility, alternative routes with limited capacity, and repeated recovery decisions under uncertainty.

This framework established the conceptual foundation for the subsequent simulation-based experimental work.

## 🧭 5. Proposed Research Framework: Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP)

Based on the identified research gaps, a broader research framework called the **Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP)** was proposed.

Unlike conventional vessel schedule recovery models, which generally consider a disruption as an event requiring a recovery response, the proposed framework considers that geopolitical disruptions can evolve over time and continuously influence route accessibility and recovery decisions.

### 🔄 Existing Recovery Models vs. Proposed DG-VSRP

| Existing Recovery Models | Proposed DG-VSRP |
|---|---|
| Disruption occurs | Disruption evolves over time |
| Route generally available | Route accessibility changes dynamically |
| Operational uncertainty | Geopolitical and operational uncertainty |
| Recovery cost | Fuel + Delay + Insurance + Risk |
| Alternative route | Alternative route with limited capacity |
| One recovery decision | Repeated decisions as new information becomes available |

### 🌐 Dynamic Route Accessibility

A central concept of the proposed framework is **Dynamic Accessibility**. An alternative route should not be considered available based only on its physical existence. Its accessibility depends on multiple interacting dimensions.

1. **🏗️ Physical Accessibility:** Can the vessel physically navigate through the alternative route?

2. **🛡️ Security Accessibility:** Is passage through the alternative route sufficiently safe under the prevailing security conditions?

3. **⚖️ Regulatory and Geopolitical Accessibility:** Is the vessel permitted to use the alternative route under the prevailing regulatory and geopolitical conditions?

4. **💰 Economic Accessibility:** Does the alternative route remain economically viable after considering insurance, delay, fuel, and rerouting costs?

### 📐 Accessibility Function

The proposed framework represents route accessibility through the following conceptual function:

\[
A(v,c,r,t)=f\left(G(v,c,r,t),P(r,t),S(r,t),E(v,c,r,t),Cap(r,t)\right)
\]

Where:

| Variable | Description |
|---|---|
| \(A\) | Overall route accessibility |
| \(v\) | Vessel |
| \(c\) | Cargo |
| \(r\) | Route |
| \(t\) | Time |
| \(G\) | Geopolitical and regulatory conditions |
| \(P\) | Physical accessibility |
| \(S\) | Security conditions |
| \(E\) | Economic feasibility |
| \(Cap\) | Available route capacity |

### 🎯 Overall Research Direction

The proposed DG-VSRP framework aims to support repeated vessel schedule recovery decisions as geopolitical conditions, route accessibility, and operational information change over time.

The framework provides the broader conceptual direction for the research. The subsequent computational phase focuses on a more controlled simulation study of disruption-induced delay propagation and recovery policies using historical vessel port-call sequences.

## 🗂️ 6. Data Requirements and Research Roadmap

The proposed Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP) requires information from multiple sources to represent maritime operations and evaluate recovery decisions under geopolitical disruptions.

### 📊 Identified Data Requirements

| Data Category | Required Information |
|---|---|
| 🚢 Vessel & Schedule Data | AIS data, planned vessel schedules, and historical port calls |
| ⚠️ Disruption Data | Disruption timelines, restrictions, corridor status, and incident-related information |
| 💰 Risk & Cost Data | Fuel consumption costs, delay costs, and war-risk insurance |
| 🌐 Maritime Network Data | Alternative routes, ports, pipelines, and associated capacities |
| ✅ Validation Data | Shipping industry expertise, port information, and operational validation |

### 🧭 Initial Research Roadmap

The mid-semester evaluation established the following progression from conceptual research towards computational implementation.

| Completed Activities | Planned Activities |
|---|---|
| Defined the Strait of Hormuz problem and its disruption context | Collect AIS and operational data |
| Reviewed relevant research papers | Develop disruption scenarios |
| Identified the research gap | Quantify route accessibility and risk |
| Developed the conceptual dynamic framework | Formulate and solve the DG-VSRP |
| Identified data requirements | Validate the framework using AIS data and sensitivity analysis |

### 🎯 Transition to the Computational Phase

The initial research phase established the problem definition, conceptual framework, literature foundation, and data requirements.

The subsequent phase focused on translating the research direction into a computational experiment. Due to the scope of the current study and the available historical port-call data, the end-semester work concentrated on controlled disruption scenarios, delay propagation, and comparative evaluation of recovery policies.

This marked the transition from **problem understanding and framework development to simulation-based experimentation and decision support**.

## 🚢 7. Dataset Description

To move from the conceptual research framework towards simulation-based experimentation, a historical vessel port-call dataset provided by **Maersk** was used.

The dataset captures vessel port-call records across multiple ports and vessels. These records were organised into vessel sequences to establish the links between consecutive port calls.

### 📊 Dataset Overview

The dataset used in the study contains:

| Dataset Attribute | Count |
|---|---:|
| 🚢 Total Port Calls | **604** |
| 🛳️ Unique Vessels | **155** |
| ⚓ Unique Ports | **19** |
| 🔗 Total Sequence Links | **449** |

### 🔗 Vessel Sequence Links

The 449 links were divided into two categories:

| Link Category | Description | Count |
|---|---|---:|
| Same-Port Links | Repeated calls at the same port | **178** |
| Inter-Port Transit Links | Trips between two different ports | **271** |
| **Total** | **All sequence links** | **449** |

These links provide the structure for representing vessel movement through successive port calls and tracking how delays can propagate along a vessel's sequence.

### 🎯 Role of the Dataset in the Research

The historical port-call data provides the foundation for the controlled simulation experiments developed in the next phase of the study.

It is used to:

- Establish vessel-wise port-call sequences.
- Represent relationships between successive port calls.
- Introduce hypothetical disruption shocks into selected links.
- Track delay propagation across subsequent calls.
- Compare the performance of different recovery policies.

**Important scope note:** The computational experiments use the historical port-call records as their underlying dataset. The disruption scenarios and recovery-policy outcomes are simulated; they should not be interpreted as observed real-world disruption and recovery events.

## ⚙️ 8. Experimental Design: Disruption Scenarios

To evaluate vessel schedule performance under different disruption conditions, a controlled experimental design was developed using two parameters:

1. **Disruption Shock Duration:** The number of hours of delay introduced into an affected inter-port link.
2. **Share of Inter-Port Links Affected:** The proportion of the 271 inter-port links exposed to the disruption shock.

### 1. Disruption Shock Magnitudes ⏱️

Four disruption durations were considered:

| Scenario Parameter | Shock Duration |
|---|---:|
| Shock Level 1 | 6 hours |
| Shock Level 2 | 12 hours |
| Shock Level 3 | 24 hours |
| Shock Level 4 | 48 hours |

These levels represent increasing disruption severity, allowing the study to examine how delay propagation changes as the initial shock becomes larger.

### 2. Disruption Coverage 🌐

The disruption was applied to different proportions of the 271 inter-port links in the dataset.

| Coverage Level | Share of Inter-Port Links Affected |
|---|---:|
| Coverage 1 | 10% |
| Coverage 2 | 25% |
| Coverage 3 | 50% |
| Coverage 4 | 100% |

This parameter represents the extent of network exposure to the hypothetical disruption.

### 3. Formation of the 16 Scenarios

The experimental design combines all four shock durations with all four disruption coverage levels.

\[
\text{Total Scenarios} = 4 \times 4 = 16
\]

| Shock Duration | 10% Coverage | 25% Coverage | 50% Coverage | 100% Coverage |
|---|---|---|---|---|
| 6 hours | Scenario 1 | Scenario 2 | Scenario 3 | Scenario 4 |
| 12 hours | Scenario 5 | Scenario 6 | Scenario 7 | Scenario 8 |
| 24 hours | Scenario 9 | Scenario 10 | Scenario 11 | Scenario 12 |
| 48 hours | Scenario 13 | Scenario 14 | Scenario 15 | Scenario 16 |

### 4. Total Experimental Runs

Each of the 16 disruption scenarios is evaluated using five recovery policies.

\[
16 \text{ scenarios} \times 5 \text{ policies} = 80 \text{ runs}
\]

The no-disruption baseline is maintained separately for comparison.

### 🎯 Purpose of the Experimental Design

The controlled design makes it possible to investigate:

- How increasing disruption duration affects vessel delays.
- How wider disruption coverage influences delay propagation.
- Whether recovery policies perform differently under mild and severe disruptions.
- Which recovery policy provides better schedule-delay outcomes across the tested scenarios.

**Implementation:** The deterministic 4 × 4 scenario-generation protocol was implemented in Python (Script 76).

## 🛠️ 9. Recovery Policies

After defining the disruption scenarios, the next step was to evaluate alternative recovery strategies.

Five recovery policies (P0–P4) were implemented. Each policy determines how much of the accumulated vessel delay can be reduced at a given port call.

### 📋 Overview of Recovery Policies

| Policy | Recovery Strategy | Recovery Allowance |
|---|---|---|
| **P0** | No Recovery | 0 hours |
| **P1** | Fixed Recovery – 6h | Up to 6 hours per sequence link |
| **P2** | Fixed Recovery – 12h | Up to 12 hours per sequence link |
| **P3** | Proportional Recovery – 25% | 25% of current delay, capped at 6 hours |
| **P4** | Proportional Recovery – 50% | 50% of current delay, capped at 12 hours |

### 1. P0 – No Recovery

- No recovery allowance is provided.
- All accumulated delay is carried forward to the vessel's next port call.
- Serves as the baseline policy for evaluating the benefits of recovery.

### 2. P1 – Fixed 6-Hour Recovery

- Provides a recovery allowance of up to 6 hours per sequence link.
- The actual recovery cannot exceed the accumulated delay.
- Any remaining delay is carried forward.

### 3. P2 – Fixed 12-Hour Recovery

- Provides a recovery allowance of up to 12 hours per sequence link.
- Represents a higher fixed recovery allowance than P1.
- Any delay remaining after recovery propagates to the next port call.

### 4. P3 – Proportional 25% Recovery

- Recovers 25% of the delay accumulated before recovery.
- The maximum recovery allowance is capped at 6 hours.
- Recovery therefore increases with the delay, subject to the cap.

### 5. P4 – Proportional 50% Recovery

- Recovers 50% of the delay accumulated before recovery.
- The maximum recovery allowance is capped at 12 hours.
- Represents the higher proportional recovery policy.

### 🔄 Common Recovery Logic

All five policies follow the same basic sequence:

1. Calculate the total delay arriving at the current port call.
2. Determine the recovery allowance based on the selected policy.
3. Ensure that recovery does not exceed the actual accumulated delay.
4. Carry the remaining delay forward to the vessel's next port call.

### 🎯 Objective of the Comparison

The purpose of evaluating these policies is to understand how fixed and proportional recovery allowances perform under different disruption magnitudes and coverage levels.

The comparison also helps identify whether a larger recovery allowance consistently produces better schedule-delay outcomes across the experimental scenarios.

**Implementation:** The five recovery policies were implemented as part of the Python-based delay propagation and recovery framework (Script 76).


## 🧮 10. Mathematical Model: Delay Propagation and Recovery

The experimental framework uses a **deterministic, vessel-wise recurrence model**. It is applied separately to each disruption scenario and recovery policy.

The model follows each vessel's sequence of port calls and calculates the remaining delay at every represented call.

### 1. Delay Propagation

For vessel \(v\) at port call \(i\), the delay before recovery is:

\[
D^{pre}_{i,v}=D^{post}_{i-1,v}+S_{i,v}
\]

Where:

- \(D^{pre}_{i,v}\): Total delay before recovery at the current port call.
- \(D^{post}_{i-1,v}\): Residual delay carried forward from the vessel's previous port call.
- \(S_{i,v}\): Disruption shock applied at the current port call.

**Interpretation:** The delay arriving at a port call consists of the delay remaining from the previous call plus any new disruption shock at the current call.

This allows delays to propagate through a vessel's sequence of port calls.

### 2. Recovery Allowance by Policy

The recovery allowance \(R_{i,v}\) depends on the selected recovery policy.

**P0 – No Recovery**

\[
R_{i,v}=0
\]

**P1 – Fixed 6-Hour Recovery**

\[
R_{i,v}=\min(D^{pre}_{i,v},6)
\]

**P2 – Fixed 12-Hour Recovery**

\[
R_{i,v}=\min(D^{pre}_{i,v},12)
\]

**P3 – Proportional 25% Recovery**

\[
R_{i,v}=\min(0.25D^{pre}_{i,v},6)
\]

**P4 – Proportional 50% Recovery**

\[
R_{i,v}=\min(0.50D^{pre}_{i,v},12)
\]

The `min` function ensures that the recovery allowance never exceeds the actual delay accumulated before recovery.

### 3. Remaining Delay After Recovery

After applying the selected recovery policy, the remaining delay is calculated as:

\[
D^{post}_{i,v}=
\max(0,D^{pre}_{i,v}-R_{i,v})
\]

Where:

- \(D^{post}_{i,v}\): Remaining delay after recovery at the current port call.
- \(D^{pre}_{i,v}\): Delay before recovery.
- \(R_{i,v}\): Recovery allowance provided by the selected policy.

The `max` function ensures that the remaining delay cannot become negative.

### 4. Delay Carry-Forward Mechanism

The remaining delay after recovery becomes the input delay for the vessel's next port call.

The model follows these rules:

- **First represented call:** Recovery is set to zero.
- **Arrival delay:** Equal to the remaining delay calculated for that call.
- **Departure delay:** Equal to the remaining delay calculated for that call.
- **Next call:** The residual departure delay is carried forward into the next port call.

Therefore, the recurrence captures the cumulative effect of disruption shocks and the reduction in delay provided by each recovery policy.

### 5. Model Boundary and Assumptions

An important distinction is that the recovery allowances are **hypothetical mathematical credits** used to compare alternative recovery policies.

The model does not specify:

- How additional vessel speed would be achieved.
- Which port-operation mechanisms would reduce delay.
- How schedule buffers would be used.
- Whether the assumed recovery allowances are physically feasible under actual operating conditions.

Consequently, the experiment evaluates the comparative effect of different recovery allowances on schedule delay. It does not establish that the corresponding recovery can be operationally achieved.

### 🎯 Purpose of the Mathematical Model

This recurrence provides a common computational structure for comparing all five recovery policies under the same disruption scenarios.

It makes it possible to study how different recovery allowances affect delay accumulation and residual delay across successive port calls.

**Implementation reference:** Python Script 76 – Recovery Recurrence.

## 💻 11. Computational Implementation

The mathematical formulation was translated into a Python-based experimental workflow using **Pandas and NumPy** for data processing, recurrence calculations, aggregation, and validation.

The implementation is divided into two main stages:

1. **Script 76:** Applies the five recovery policies to the disruption scenarios and generates call-level, vessel-level, and scenario-level outputs.
2. **Script 98:** Performs the final paired analysis of recovery outcomes against the no-disruption baseline and generates the final experimental results.

### 1. Input Data

Script 76 reads the validated call-level disruption results generated by the preceding disruption-scenario workflow:

`outputs/tables/75_call_level_disruption_results.csv`

The input contains information such as:

- Scenario identifiers and scenario parameters.
- Vessel identifiers and port-call sequence numbers.
- Port identifiers and transition types.
- Disruption shock values.
- Actual arrival and departure timestamps.
- Baseline simulated delay information.

Before running the recovery experiment, the script checks the expected scenario, vessel, and port-call counts, along with the uniqueness of scenario-call records.

### 2. Applying Recovery Policies — Script 76

The implementation processes each disruption scenario separately.

For every scenario:

1. Records are sorted by vessel identifier and port-call sequence.
2. The previous port call's residual delay is retrieved.
3. The current disruption shock is added to the carried-forward delay.
4. The selected recovery policy determines the recovery allowance.
5. Remaining delay is calculated after applying the recovery allowance.
6. The residual delay is carried forward to the vessel's next represented call.

The same process is repeated for all five recovery policies.

Recovery is applied at subsequent vessel sequence links, including same-port links. The first represented call receives no recovery allowance.

### 3. Generating Experimental Outputs

Script 76 generates outputs at three levels:

| Level | Purpose |
|---|---|
| Call-level | Records delay before recovery, recovery allowance, and simulated arrival and departure delays for each port call |
| Vessel-level | Aggregates delay outcomes for individual vessels under each scenario and policy |
| Scenario-level | Summarises overall delay and recovery outcomes for each scenario-policy combination |

The script also calculates descriptive delay reductions relative to the no-recovery policy within the same disruption scenario.

### 4. Validation of the Recovery Experiment

The implementation includes checks to verify that the mathematical recurrence is applied consistently.

Important checks include:

- Expected scenario, vessel, and port-call counts.
- Unique scenario-call identifiers.
- Correct delay propagation between consecutive port calls.
- Non-negative remaining delay.
- Recovery allowance not exceeding the delay available before recovery.
- Zero recovery at the first represented call.
- Consistency of the no-recovery baseline.
- Monotonicity checks for mathematically comparable recovery policies.

The script produces a validation report alongside the experimental output files.

### 5. Final Paired Analysis — Script 98

Script 98 consumes the validated call-level recovery results generated by Script 76.

Its main purpose is to calculate the incremental effect of each disruption scenario relative to the no-disruption simulated baseline.

The analysis follows these steps:

1. Reads the validated recovery output.
2. Extracts the no-disruption baseline call-level delays.
3. Matches baseline records to the corresponding disruption scenario records using simulation record identifiers.
4. Calculates incremental arrival and departure delays.
5. Compares each recovery policy against the no-recovery policy within the same disruption scenario.
6. Aggregates the results at call, vessel, and scenario-policy levels.
7. Runs final data-integrity and numerical validation checks.

The analysis also uses a common evaluation horizon across the complete scenario-policy design and identifies each vessel's last represented call.

### 6. Key Output Files

**Script 76 — Recovery experiment**

| Output file | Description |
|---|---|
| `76_recovery_policy_register.csv` | Definitions of the five recovery policies |
| `76_scenario_policy_factor_register.csv` | Scenario-policy combinations |
| `76_call_level_recovery_results.csv` | Call-level recovery outcomes |
| `76_vessel_level_recovery_results.csv` | Vessel-level delay summaries |
| `76_scenario_recovery_comparison_summary.csv` | Scenario-level recovery comparison |
| `76_policy_monotonicity_checks.csv` | Policy dominance validation |
| `76_validation_checks.csv` | Recovery experiment validation |

**Script 98 — Final analysis**

| Output file | Description |
|---|---|
| `98_final_call_level_paired_results.csv` | Baseline-paired call-level results |
| `98_final_vessel_level_results.csv` | Vessel-level final delay outcomes |
| `98_final_scenario_policy_results.csv` | Final scenario-policy performance metrics |
| `98_final_results_validation_checks.csv` | Final analysis validation |

### 🎯 Overall Computational Workflow

The complete experimental process can be represented as:

**Historical Port-Call Dataset → Disruption Scenario Generation → Script 76 Recovery Experiment → Script 98 Paired Analysis → Performance Comparison**

This workflow provides a reproducible computational structure for comparing the five hypothetical recovery policies across the sixteen disruption scenarios.

**Important:** The computational implementation evaluates abstract schedule-delay propagation and recovery allowances. It does not simulate actual vessel speed changes, fuel consumption, port capacity, or the physical feasibility of recovery operations.

## 📊 12. Performance Metrics and Evaluation Framework

To compare the five recovery policies consistently, the experiment uses a set of performance metrics calculated at call, vessel, and scenario-policy levels.

The final evaluation is performed using Script 98.

### 1. Baseline-Paired Delay Calculation

The first step is to distinguish disruption-induced delay from delay already present in the no-disruption simulated baseline.

For each port call:

\[
\Delta D^{arrival}_{i}
=
D^{scenario,arrival}_{i}
-
D^{baseline,arrival}_{i}
\]

\[
\Delta D^{departure}_{i}
=
D^{scenario,departure}_{i}
-
D^{baseline,departure}_{i}
\]

Where:

- \(D^{scenario}\): Simulated delay under a particular disruption scenario and recovery policy.
- \(D^{baseline}\): Simulated delay under the no-disruption baseline.
- \(\Delta D\): Incremental delay attributable to the simulated disruption and its recovery-policy treatment.

This paired comparison provides a common reference for evaluating the effects of different disruption scenarios and recovery policies.

### 2. Call-Level Performance Metrics

| Metric | Definition | Purpose |
|---|---|---|
| **M01 – Mean Incremental Arrival Delay** | Average incremental arrival delay across represented port calls | Measures the average additional arrival delay |
| **M02 – Mean Incremental Departure Delay** | Average incremental departure delay across represented port calls | Measures the average additional departure delay |
| **M05 – P90 Incremental Call Departure Delay** | 90th percentile of incremental departure delay across calls | Captures higher-end delay exposure |

The P90 metric is particularly useful because the mean alone may not adequately describe the distribution of delay across port calls.

### 3. Vessel-Level Performance Metrics

The analysis also evaluates the delay experienced by individual vessels across their represented sequences of port calls.

| Metric | Definition | Purpose |
|---|---|---|
| **M03A – Maximum Final Represented-Call Departure Delay** | Maximum incremental departure delay at the last represented call across vessels | Identifies the highest final-call delay among vessels |
| **M03B – Maximum Accumulated Signed Departure Delay per Vessel** | Maximum, across vessels, of the sum of signed incremental departure delays across their represented calls | Measures the highest accumulated call-level delay across vessels |
| **M04 – Mean Final Represented-Call Departure Delay** | Average incremental departure delay at each vessel's last represented call | Measures the average residual delay at the end of the represented vessel sequence |

**Important distinction:** The last represented call in the dataset is not necessarily the vessel's actual final voyage call. These metrics therefore describe the observed sequence available in the dataset, not the complete lifetime or voyage history of each vessel.

### 4. Recovery Benefit Metrics

Recovery benefit is calculated by comparing each recovery policy with the no-recovery policy under the same disruption scenario.

For each call:

\[
B_{i}=
\Delta D^{no\ recovery}_{i}
-
\Delta D^{policy}_{i}
\]

Where:

- \(\Delta D^{no\ recovery}_{i}\): Incremental departure delay under P0.
- \(\Delta D^{policy}_{i}\): Incremental departure delay under the selected recovery policy.
- \(B_i\): Paired recovery benefit in hours.

Two summary measures are generated:

- **M06 – Total Paired Recovery Benefit:** Sum of paired recovery benefits across all represented calls in a scenario-policy combination.
- **M06 – Mean Paired Recovery Benefit per Call:** Average paired recovery benefit across represented calls.

The analysis also records the total recovery credit applied by each policy.

These are delay-based comparison measures, not monetary savings or verified operational benefits.

### 5. Unrecovered Delay Metrics

The experiment also identifies calls and vessels that retain positive incremental departure delay.

| Metric | Definition |
|---|---|
| **M07A – Unrecovered Call Count** | Number of represented calls with positive incremental departure delay |
| **M07B – Unrecovered Vessel Count** | Number of vessels whose last represented call has positive incremental departure delay |

These metrics help distinguish between a policy that reduces average delay and one that eliminates residual delay across the represented vessel sequences.

### 6. Common Evaluation Horizon

Script 98 establishes a common evaluation horizon using the maximum simulated departure timestamp across the complete scenario-policy design.

The validation checks confirm that:

- All 604 represented call departures have valid simulated timestamps.
- All represented calls are completed by the common evaluation horizon.
- No represented calls or vessels are right-censored at that horizon.

However, the historical dataset may still truncate voyages beyond each vessel's last represented call. Therefore, the absence of censoring at the computational horizon does not establish that the complete real-world voyage has been observed.

### 🎯 Overall Evaluation Objective

The metrics collectively evaluate four dimensions:

1. **Average delay:** How much additional delay is experienced across port calls?
2. **Delay concentration:** How severe are the higher-end and maximum delay outcomes?
3. **Recovery effectiveness:** How much delay is reduced compared with no recovery?
4. **Residual disruption:** How many calls and vessels still experience positive incremental delay?

The final comparison is performed across the 16 disruption scenarios and five recovery policies, producing 80 scenario-policy result combinations. The no-disruption baseline is evaluated separately.

**Implementation reference:** Script 98 – Final Experiment Result Analysis.

## 📈 13. Experimental Results and Recovery Policy Comparison

The experimental results compare five recovery policies across 16 controlled disruption scenarios.

The primary comparison focuses on **average departure delay across all 16 scenarios**, measured in hours.

### 1. Average Departure Delay by Recovery Policy

| Recovery Policy | Average Departure Delay |
|---|---:|
| P0 – No Recovery | 36.84 hours |
| P1 – Fixed 6 hours | 23.20 hours |
| P2 – Fixed 12 hours | **15.11 hours** |
| P3 – Proportional 25% | 24.43 hours |
| P4 – Proportional 50% | 16.11 hours |

### 2. Comparative Performance

The no-recovery policy produces the highest average departure delay of 36.84 hours.

Introducing recovery allowances reduces the average delay under all four recovery policies.

The Fixed 12-hour policy achieves the lowest average delay, followed by the Proportional 50% policy.

The results indicate that, under the tested experimental design, the larger fixed recovery allowance performs better than the other evaluated alternatives on this metric.

### 3. Delay Reduction Relative to No Recovery

Using P0 as the reference:

\[
\text{Delay Reduction (\%)}
=
\frac{D_{P0}-D_{Pj}}{D_{P0}}\times100
\]

The approximate reductions are:

| Recovery Policy | Average Delay | Reduction vs. P0 |
|---|---:|---:|
| P0 – No Recovery | 36.84 h | 0% |
| P1 – Fixed 6 hours | 23.20 h | 37.0% |
| P2 – Fixed 12 hours | 15.11 h | **59.0%** |
| P3 – Proportional 25% | 24.43 h | 33.7% |
| P4 – Proportional 50% | 16.11 h | 56.3% |

### 4. Key Findings

**Finding 1 – Recovery allowances reduce simulated schedule delay**

All four recovery policies produce lower average departure delay than the no-recovery policy.

**Finding 2 – Fixed 12-hour recovery performs best on average**

P2 achieves an average departure delay of 15.11 hours, approximately 59% lower than the 36.84-hour no-recovery result.

**Finding 3 – Proportional 50% recovery is the second-best policy**

P4 produces an average delay of 16.11 hours, close to the Fixed 12-hour policy.

**Finding 4 – A higher recovery allowance does not automatically establish operational superiority**

The results compare mathematical recovery allowances under controlled scenarios. They do not establish the physical feasibility, financial cost, or operational practicality of delivering those allowances in real shipping operations.

### 🎯 Main Experimental Conclusion

Among the five tested recovery policies, **Fixed 12-hour Recovery (P2) is the best-performing policy in terms of average departure delay**.

It reduces the reported average delay from 36.84 hours to 15.11 hours, corresponding to an approximate reduction of 59%.

This is a result conditional on the historical port-call dataset, the 16 designed disruption scenarios, and the deterministic recovery formulation. It should not be interpreted as a measured 59% reduction in actual Strait of Hormuz vessel delays.


## 🔍 14. Computational Validation and Sensitivity Analysis

The computational evaluation includes two complementary components:

1. **Primary model validation:** Checking the consistency and completeness of the Script 76 recovery simulation outputs using Script 98.
2. **Bounded recovery sensitivity assessment:** Examining how the recovery results change when requested recovery credits are additionally restricted by observed inter-call elapsed time using Script 77.

### 1. Primary Model: Computational Validation

Script 98 performs an independent validation of the final Script 76 simulation outputs before generating the comparative performance metrics.

The validation covers the following areas:

| Validation Area | What Is Checked |
|---|---|
| Data completeness | Required timestamps and outcome variables contain no missing values |
| Call-level consistency | Each scenario-policy combination contains 604 unique port calls |
| Vessel-level consistency | Each scenario-policy combination contains 155 vessels |
| Key uniqueness | No duplicate scenario-policy-call combinations |
| Baseline matching | All simulated disruption records are matched to their corresponding no-disruption baseline calls |
| Scenario coverage | All 16 disruption scenarios are represented |
| Policy coverage | All five recovery policies are represented |
| Common evaluation horizon | All represented simulated departures are completed within the evaluation horizon |
| Numerical consistency | Delay and paired recovery-benefit calculations are finite and reconcile |
| Experimental coverage | All 80 scenario-policy combinations are accounted for |

**Validation outcome: 10 out of 10 checks passed.**

This supports the internal consistency and completeness of the computational outputs for the represented dataset and experimental design.

### 2. Additional Assessment: Observed Inter-Call Elapsed-Time-Bounded Recovery

A separate sensitivity assessment was implemented in **Script 77**.

The primary recovery model applies the mathematical recovery credits defined by the five policies. Script 77 examines a more restricted version of those same requested recovery credits.

The additional restriction uses the observed elapsed time between consecutive port calls.

For a vessel moving from one represented port call to the next:

\[
T^{obs}_{i,v}
=
A^{actual}_{i,v}
-
D^{actual}_{i-1,v}
\]

Where:

- \(A^{actual}_{i,v}\) = actual arrival time at the current port call.
- \(D^{actual}_{i-1,v}\) = actual departure time from the previous port call.
- \(T^{obs}_{i,v}\) = observed inter-call elapsed time.

The bounded recovery allowance is:

\[
R^{bounded}_{i,v}
=
\min
\left(
R^{requested}_{i,v},
T^{obs}_{i,v},
D^{pre}_{i,v}
\right)
\]

The remaining delay becomes:

\[
D^{post}_{i,v}
=
\max
\left(
0,
D^{pre}_{i,v}-R^{bounded}_{i,v}
\right)
\]

The first represented call receives no recovery.

### 3. Why Was This Additional Assessment Introduced?

The purpose was to examine the sensitivity of the primary recovery results to an additional mathematical constraint.

In Script 76, recovery is determined by the selected policy and the delay available before recovery.

In Script 77, the requested recovery is further restricted by the observed elapsed time between consecutive calls.

This allows a comparison between:

- **Script 76:** Recovery based on the requested policy allowance.
- **Script 77:** Recovery based on the requested allowance, observed elapsed-time cap, and available delay.

### 4. Important Interpretation Limitation

The observed inter-call elapsed time must not be interpreted as confirmed schedule slack.

It may include:

- Sailing time between ports.
- Anchorage and waiting time.
- Operational time.
- Data gaps.

Therefore, Script 77 is a **mathematical bounded sensitivity assessment**, not proof that the calculated recovery can physically or operationally be achieved.

It does not model or verify:

- Actual vessel speed changes.
- AIS-confirmed Strait of Hormuz transit.
- Port or berth capacity.
- Fuel consumption or emissions.
- Navigational safety.
- Financial or operational recovery costs.

### 5. Script 77 Validation

Script 77 includes additional checks covering:

- Delay recurrence consistency.
- Recovery limits imposed by observed elapsed time.
- Recovery not exceeding the available delay.
- Non-negative recovery and delay values.
- Zero recovery at the first represented call.
- Preservation of the no-recovery policy.
- One-to-one reconciliation with Script 76 records.
- Consistency of the bounded results with the primary model.
- Expected call-level, vessel-level, and scenario-policy output sizes.

The script generates separate call-level, vessel-level, scenario-level, policy-comparison, and validation outputs.

### 🎯 Key Takeaway

Script 98 establishes the computational validation of the primary recovery experiment, with all 10 reported checks passing.

Script 77 provides a separate sensitivity assessment by restricting requested recovery allowances using observed inter-call elapsed time.

These two components strengthen the evaluation by distinguishing **internally validated simulation results** from results obtained under an additional mathematical constraint. Neither establishes real-world operational feasibility.


## 🖥️ 15. Interactive Decision-Support Dashboard

To make the experimental outputs easier to explore and interpret, an interactive **Streamlit-based decision-support dashboard** was developed.

The dashboard brings together maritime context, controlled disruption scenarios, recovery-policy comparisons, and computational validation results.

### 🌐 Live Dashboard

**[Open the Strait of Hormuz Decision-Support Dashboard](https://strait-of-hormuz-dashboard-srsgjc8tsgemy2tjaxnaag.streamlit.app/)**

### 1. Dashboard Modules

The application is organized into five main tabs.

| Module | Purpose |
|---|---|
| **Live Overview** | Presents current maritime alerts and news |
| **Strait Map** | Displays corridor traffic and regional ports |
| **Scenario Explorer** | Allows exploration of all 16 simulated disruption scenarios |
| **Decision Brief** | Compares recovery policies according to managerial priorities |
| **Validation Log** | Displays the 10 computational quality checks |

### 2. Live Overview

Provides a high-level view of current maritime alerts and news related to the Strait of Hormuz.

Its purpose is to provide real-world maritime context alongside the research results.

### 3. Strait Map

Provides a geographical view of the Strait of Hormuz corridor, regional ports, and associated maritime context.

### 4. Scenario Explorer

Allows users to explore the 16 controlled disruption scenarios.

The module supports scenario-based examination of the simulated disruption and recovery-policy results.

### 5. Decision Brief

Presents comparative recovery-policy results in a format intended to support managerial interpretation.

The experimental findings can be examined to understand how the five policies perform under the designed disruption scenarios.

### 6. Validation Log

Displays the computational validation results, including the 10 checks reported as passed.

This provides a transparent view of the quality checks applied to the simulation outputs.

### 🎯 Dashboard Design Principle

An important design principle is the separation of two information categories:

- **Real-world maritime context:** Current alerts, news, corridor information, and regional port context.
- **Research simulation outputs:** Results generated from the historical port-call dataset and controlled disruption experiments.

The dashboard is intended to help users explore the research outputs without confusing hypothetical simulation results with observed real-world vessel movements or verified operational effects.

### Key Outcome

The Streamlit dashboard packages the validated experimental outputs into an interactive interface, making scenario exploration and recovery-policy comparison more accessible.


## 🎯 16. Key Findings and Research Conclusions

The project investigates how vessel schedule delays propagate across consecutive port calls under disruption and how alternative mathematical recovery policies influence the resulting delays.

The computational study uses historical vessel port-call data and controlled disruption scenarios to compare five recovery policies.

### 1. Structured Experimental Evaluation

The simulation framework evaluates:

- **604 historical port calls**
- **155 vessels**
- **19 ports**
- **16 controlled disruption scenarios**
- **5 recovery policies**
- **80 scenario-policy combinations**

This provides a structured basis for comparing recovery-policy performance under different disruption conditions.

### 2. Recovery Policies Can Reduce Simulated Schedule Delays

The comparative experiment shows that all four recovery policies reduce average departure delay relative to the no-recovery baseline.

The Fixed 12-hour recovery policy achieves the lowest average departure delay among the five evaluated alternatives.

| Metric | Result |
|---|---:|
| Average delay under no recovery | 36.84 hours |
| Average delay under Fixed 12-hour recovery | **15.11 hours** |
| Approximate reduction | **59%** |

These results demonstrate the effect of different recovery allowances within the implemented mathematical simulation.

### 3. Best-Performing Recovery Policy

The Fixed 12-hour policy performs best on the average departure delay metric.

The Proportional 50% policy is the second-best performer, with an average departure delay of 16.11 hours.

The ranking is specific to the dataset, disruption design, and recovery rules tested in this study.

### 4. Computational Validation

The primary simulation results were subjected to computational validation.

- All 10 reported validation checks passed.
- All 604 port calls and 155 vessels were reconciled.
- All 80 scenario-policy combinations were accounted for.
- No missing timestamps or duplicate keys were reported in the validation audit.

A separate bounded recovery assessment was also developed to examine the effect of restricting recovery credits using observed inter-call elapsed time.

### 5. Interactive Decision-Support Interface

The validated experimental outputs were packaged into a Streamlit dashboard.

The dashboard provides five modules:

1. Live Overview
2. Strait Map
3. Scenario Explorer
4. Decision Brief
5. Validation Log

It separates real-world maritime context from the outputs of the controlled research simulation.

### 6. Overall Research Conclusion

The controlled simulation demonstrates that mathematical recovery allowances can substantially reduce cascading vessel schedule delays under the designed disruption scenarios.

Among the five evaluated policies, Fixed 12-hour recovery produces the lowest average departure delay, reducing it from 36.84 hours to 15.11 hours.

The project combines historical port-call data, deterministic delay-propagation modelling, comparative recovery-policy experiments, computational validation, and an interactive decision-support dashboard.

**The central contribution is a structured experimental framework for examining vessel schedule recovery under disruption and comparing alternative recovery policies using measurable delay-based performance indicators.**

### ⚠️ Scope of the Findings

The results should be interpreted within the boundaries of the implemented model.

The experiments do not establish:

- Actual vessel recovery performance during a real Strait of Hormuz disruption.
- Physical feasibility of the hypothetical recovery allowances.
- Optimal vessel speeds or fuel consumption.
- Port capacity or berth feasibility.
- Monetary savings or verified operational benefits.
- An implemented solution to the broader proposed DG-VSRP optimization framework.

These remain important directions for further research.

## 🚀 17. Limitations and Future Research Directions

The current research establishes a controlled simulation framework for evaluating vessel schedule recovery policies under disruption.

However, the broader proposed **Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP)** involves additional dimensions that have not yet been implemented in the computational experiment.

The following limitations and future directions identify the next stages of research.

### 1. Limitations of the Current Computational Model

**1.1 Controlled disruption scenarios**

The experiments use 16 predefined disruption scenarios based on four shock durations and four levels of affected inter-port links.

These scenarios provide a structured experimental design, but they do not reproduce the complete evolution of an actual geopolitical disruption.

**1.2 Historical port-call data**

The computational experiment uses a historical dataset containing 604 port calls across 155 vessels and 19 ports.

The dataset supports vessel-wise delay propagation experiments, but it does not by itself establish actual vessel movements or operational conditions during a Strait of Hormuz disruption.

**1.3 Simplified recovery representation**

The five recovery policies apply mathematical recovery allowances to simulated delays.

The model does not explicitly optimize vessel speed, port operations, waiting decisions, port skipping, or rerouting.

Consequently, the recovery allowances should not be interpreted as verified operational recovery capabilities.

**1.4 Limited operational and economic modelling**

The current computational experiment does not explicitly model:

- Fuel consumption and associated costs.
- War-risk insurance premiums.
- Port and berth capacity constraints.
- Alternative-route capacity.
- Navigational and security feasibility.
- Financial trade-offs between alternative recovery decisions.

**1.5 Static recovery-policy comparison**

The experiment compares predefined recovery policies under controlled scenarios. It does not implement repeated optimization decisions as geopolitical information and route accessibility evolve over time.

### 2. Future Research Directions

The initial research proposal identifies the following extensions.

#### 2.1 AIS and Operational Data Integration

Collect and integrate:

- Automatic Identification System (AIS) data.
- Planned vessel schedules and port-call information.
- Disruption timelines and corridor restrictions.
- Operational data from ports and shipping stakeholders.

This would help connect the experimental framework to observed maritime operations.

#### 2.2 Dynamic Disruption Scenario Development

Move beyond predefined shock durations and affected-link percentages by developing scenarios that represent the evolution of disruption over time.

Potential inputs include changing corridor restrictions, geopolitical developments, and alternative-route availability.

#### 2.3 Dynamic Route Accessibility Assessment

Develop a route-accessibility assessment considering five dimensions:

| Dimension | Research Question |
|---|---|
| Physical | Can the vessel physically pass through the alternative route? |
| Security | Is passage sufficiently safe? |
| Regulatory / Geopolitical | Is the vessel permitted to use the route? |
| Economic | Is the route worthwhile after fuel, insurance, delay, and rerouting costs? |
| Capacity | Is sufficient route capacity available? |

The proposed accessibility function is:

\[
A(v,c,r,t)=
f\left(
G(v,c,r,t),
P(r,t),
S(r,t),
E(v,c,r,t),
Cap(r,t)
\right)
\]

Where:

- \(G\): Geopolitical and regulatory conditions.
- \(P\): Physical accessibility.
- \(S\): Security conditions.
- \(E\): Economic feasibility.
- \(Cap\): Route capacity.

#### 2.4 DG-VSRP Mathematical Formulation and Optimization

Develop the broader Dynamic Geopolitical Vessel Schedule Recovery Problem by incorporating:

- Dynamic disruption information.
- Changing route accessibility.
- Alternative routes and ports with limited capacity.
- Fuel, delay, insurance, and risk considerations.
- Repeated recovery decisions as new information becomes available.

The objective would be to develop a decision framework that evaluates recovery alternatives under evolving geopolitical and operational uncertainty.

#### 2.5 Validation and Sensitivity Analysis

Validate the extended framework using AIS and operational data, supported by:

- Comparisons with observed vessel schedules.
- Sensitivity analysis under different disruption conditions.
- Validation using port data.
- Consultation with shipping professionals.

### 3. Research Roadmap

| Stage | Research Activity | Status |
|---|---|---|
| 1 | Problem definition and Strait of Hormuz case study | Completed |
| 2 | Literature review and research-gap identification | Completed |
| 3 | Dynamic accessibility framework and data requirements | Completed at conceptual level |
| 4 | Historical port-call-based simulation and recovery-policy experiments | Completed |
| 5 | Computational validation and dashboard development | Completed |
| 6 | AIS and operational data integration | Future work |
| 7 | Dynamic disruption and route-accessibility modelling | Future work |
| 8 | DG-VSRP formulation and optimization | Future work |
| 9 | Validation using AIS, port data, and sensitivity analysis | Future work |

### 🎯 Long-Term Research Vision

The long-term objective is to extend the current controlled simulation into a dynamic decision-support framework for vessel schedule recovery under geopolitical disruption.

Rather than evaluating recovery policies only after a disruption has occurred, the proposed DG-VSRP framework aims to consider how route accessibility, security, regulatory restrictions, economic conditions, and capacity change over time.

This would move the research from **comparative recovery-policy simulation** towards **dynamic, risk-aware maritime schedule recovery and decision support**.


## 📚 18. References and Bibliography

The research draws on literature covering vessel schedule recovery, liner shipping disruption management, AIS-based delay analysis, multi-agent simulation, and seafarer welfare.

### 1. Vessel Schedule Recovery and Optimization

1. Brouer, B. D., Dirksen, J., Pisinger, D., Plum, C. E. M., & Vaaben, B. (2013). *The Vessel Schedule Recovery Problem (VSRP) – A MIP model for handling disruptions in liner shipping.*

2. Li, C., Qi, X., & Song, D. (2016). *Real-time schedule recovery in liner shipping service with regular uncertainties and disruption events.*

3. Zheng, J., Mao, C., Li, Y., Liu, Y., & Wang, Y. (2024). *Dynamic vessel schedule recovery strategy of liner shipping with uncertainties: An event-triggered model predictive control solution.*

4. Purshamsian, R., Mirzapour Al-e-Hashem, S. M. J., Esfahanipour, A., & Tajasob, P. (2025/2026). *Optimizing maritime transport schedule recovery strategies: A novel approach for speeding up and port-skipping in case of disruption.*

5. Zhao, S., Yang, H., Wang, Y., & Yang, Z. (2026). *A risk-averse two-stage stochastic programming model for vessel schedule recovery in liner shipping service.*

### 2. AIS-Based Schedule Delay and Disruption Analysis

6. Watanabe, E., Samanta, S., Kowatari, K., & Shibasaki, R. (2024). *On Vessel Schedule Delay and Its Recoveries in Liner Services Using AIS Data.*

7. Kowatari, K., & Shibasaki, R. (2025). *Schedule Recovery Strategies in Container Liner Shipping Networks Using Multi-Agent Simulations.*

### 3. Seafarer Welfare and Human Factors

8. Bhatia, et al. (2025). *Overworked and understaffed: prioritising fatigue risk factors based on seafarers’ perspectives.*

9. Yang, F.-C., Chiu, R.-H., & Lin, Y.-H. (2025). *Shore Leave Policy—Paving the Path to a Sustainable Career Environment for Seafarers.*

### 4. Data and Context Sources

- Maersk: Historical vessel port-call dataset used in the computational experiments.
- Hormuz Strait Monitor: Maritime context and monitoring information referenced in the project presentation.
- United Nations Conference on Trade and Development (UNCTAD): Maritime transport and trade context.
- Press Information Bureau (PIB), Ministry of Petroleum & Natural Gas, Government of India: India-related energy and import context cited in the mid-semester presentation.

### 5. Methodological and Computational References

- Brouer et al. (2013): Vessel Schedule Recovery Problem and mixed-integer programming formulation.
- Li et al. (2016): Real-time liner shipping schedule recovery under uncertainty and disruption.

These works provide methodological context for the vessel schedule recovery problem and the comparative recovery-policy experiments.

---

**Note:** Bibliographic details above follow the presentations. Complete journal names, volume and issue numbers, page ranges, DOI links, and full author details should be added after checking the original publications. The entries should not be treated as fully verified publication metadata.


## 🗂️ 19. Repository Structure and Project Files

The project follows a modular computational workflow, separating simulation scripts, sensitivity analysis, final result analysis, datasets, and generated outputs.

### 1. Proposed Repository Structure

```text
Strait-of-Hormuz-Vessel-Schedule-Recovery/
│
├── README.md
│
├── data/
│   └── README.md
│
├── src/
│   ├── 75_controlled_disruption_scenario_generation.py
│   ├── 76_controlled_schedule_recovery_policy_experiment.py
│   ├── 77_observed_intercall_bounded_recovery_assessment.py
│   └── 98_final_experiment_results_analysis.py
│
├── outputs/
│   ├── tables/
│   │   ├── 75_call_level_disruption_results.csv
│   │   ├── 76_call_level_recovery_results.csv
│   │   ├── 77_call_level_bounded_recovery_results.csv
│   │   ├── 77_vessel_level_bounded_recovery_results.csv
│   │   ├── 77_scenario_bounded_recovery_summary.csv
│   │   ├── 77_recovery_policy_comparison.csv
│   │   ├── 77_validation_checks.csv
│   │   ├── 98_final_call_level_paired_results.csv
│   │   ├── 98_final_vessel_level_results.csv
│   │   ├── 98_final_scenario_policy_results.csv
│   │   └── 98_final_results_validation_checks.csv
│   │
│   └── reports/
│
├── dashboard/
│   └── README.md
│
├── requirements.txt
│
└── .gitignore
```

**Note:** This is a recommended organization, not a claim that every listed file is already present in the uploaded project materials. Script 75 is an upstream dependency referenced by Script 76; its source code was not among the three Python scripts reviewed here. The dashboard source code and original dataset should also be added only if available and appropriate to share.

### 2. Core Python Scripts

| Script | Responsibility |
|---|---|
| `75_controlled_disruption_scenario_generation.py` | Generates the controlled disruption scenarios used as input to the recovery experiment |
| `76_controlled_schedule_recovery_policy_experiment.py` | Applies the five hypothetical recovery policies to the disruption scenarios |
| `77_observed_intercall_bounded_recovery_assessment.py` | Performs the additional observed inter-call elapsed-time-bounded sensitivity assessment |
| `98_final_experiment_results_analysis.py` | Performs paired result analysis and computational validation of Script 76 outputs |

### 3. Computational Workflow

```text
Historical Port-Call Dataset
            │
            ▼
Script 75
Controlled Disruption Scenario Generation
            │
            ▼
75_call_level_disruption_results.csv
            │
            ▼
Script 76
Recovery Policy Simulation
            │
            ├───────────────┐
            ▼               ▼
76_call_level_       Script 77
recovery_results     Bounded Sensitivity
            │               │
            ▼               ▼
         Script 98     Bounded Recovery
         Final Analysis Outputs
            │
            ▼
     Final Results
     & Validation
            │
            ▼
    Streamlit Dashboard
```

Script 77 is a separate sensitivity-analysis branch. Script 98 uses the primary Script 76 output rather than replacing it with the bounded results from Script 77.

### 4. Output Organization

The generated outputs are separated into two main categories:

- **Tables:** Call-level, vessel-level, scenario-level, policy-comparison, and validation CSV files.
- **Reports:** Text reports documenting the execution and outputs of the computational scripts.

This separation makes it easier to inspect detailed simulation records while also using aggregated results for comparison and visualization.

### 5. Data Management and Reproducibility

The historical vessel port-call dataset was provided for the research and should not automatically be published with the repository.

Before making the repository public:

- Check the dataset's ownership and permission conditions.
- Avoid uploading confidential or commercially sensitive vessel records.
- Provide a data description and schema where permitted.
- Document the required input files and expected column structure.
- Include Python dependencies in `requirements.txt`.
- Keep generated outputs separate from source code.
- Document the correct execution order and upstream dependencies.

### 6. Reproducibility Objective

The repository should allow another researcher to understand:

1. How historical port-call records are used.
2. How controlled disruption scenarios are generated.
3. How recovery policies are applied.
4. How bounded recovery sensitivity is assessed.
5. How paired performance metrics and validation checks are calculated.
6. How the final results are presented through the dashboard.

The overall objective is to maintain a transparent and traceable computational research workflow.

## 📊 21. Project at a Glance — Quick Reference

### 1. Research Overview

| Item | Description |
|---|---|
| Project Title | Vessel Schedule Recovery under Disruptions in the Strait of Hormuz |
| Degree | M.Tech |
| Programme | Operations Research and Data Analytics (ORDA) |
| Institute | IIT Kharagpur |
| Supervisor | Prof. Goutam Sen |
| Research Area | Maritime Logistics, Vessel Schedule Recovery, Disruption Management |
| Proposed Framework | Dynamic Geopolitical Vessel Schedule Recovery Problem (DG-VSRP) |

### 2. Dataset Summary

| Parameter | Value |
|---|---:|
| Dataset Source | Maersk-provided historical port-call dataset |
| Port Calls | 604 |
| Vessels | 155 |
| Ports | 19 |
| Sequence Links | 449 |
| Same-Port Links | 178 |
| Inter-Port Transition Links | 271 |

### 3. Experimental Design

| Parameter | Experimental Values |
|---|---|
| Shock Duration | 6, 12, 24, 48 hours |
| Affected Inter-Port Links | 10%, 25%, 50%, 100% |
| Disruption Scenarios | 16 |
| Recovery Policies | 5 |
| Scenario-Policy Combinations | 80 |
| No-Disruption Baseline | Evaluated separately |

### 4. Recovery Policies

| Policy | Recovery Rule |
|---|---|
| P0 | No Recovery |
| P1 | Fixed 6-hour recovery |
| P2 | Fixed 12-hour recovery |
| P3 | 25% of current delay, capped at 6 hours |
| P4 | 50% of current delay, capped at 12 hours |

### 5. Main Experimental Result

| Performance Measure | Result |
|---|---:|
| Average departure delay under P0 | 36.84 hours |
| Average departure delay under P2 | **15.11 hours** |
| Relative reduction | **Approximately 59%** |
| Best-performing policy on average departure delay | P2 – Fixed 12-hour Recovery |

### 6. Computational Components

| Component | Purpose |
|---|---|
| Script 75 | Controlled disruption scenario generation |
| Script 76 | Recovery-policy simulation |
| Script 77 | Observed inter-call elapsed-time-bounded sensitivity assessment |
| Script 98 | Final paired results analysis and computational validation |
| Streamlit Dashboard | Interactive scenario exploration and decision support |

### 7. Validation and Deliverables

- 10/10 reported primary computational validation checks passed.
- Call-level, vessel-level, and scenario-policy outputs generated.
- Separate bounded sensitivity-analysis outputs generated.
- Interactive dashboard developed with five modules:
  - Live Overview
  - Strait Map
  - Scenario Explorer
  - Decision Brief
  - Validation Log

### 8. Important Research Boundary

The reported results come from controlled mathematical simulation using historical port-call data.

The current computational experiment does not implement the complete proposed DG-VSRP optimization framework, nor does it establish physical or operational feasibility of the hypothetical recovery allowances.

### 🌐 Project Dashboard

[Open the Interactive Strait of Hormuz Dashboard](https://strait-of-hormuz-dashboard-srsgjc8tsgemy2tjaxnaag.streamlit.app/)

### 🎯 One-Line Summary

A data-driven vessel schedule recovery study that uses historical port-call records, controlled disruption scenarios, and five mathematical recovery policies to evaluate cascading schedule delays and present comparative results through an interactive decision-support dashboard.



---

## Independent Research Audit — December 2026

The project includes an independent recovery verification
pipeline and an adaptive elapsed-time-bounded sensitivity model.

| Verification metric | Result |
|---|---:|
| Independently replayed call-level records | 48,320 |
| Maximum primary replay error | 0.0 hours |
| Mismatched primary records | 0 |
| Mathematical validation checks | 13/13 |
| Primary simulated delay reduction | 58.98% |
| Fixed-credit bounded reduction | 55.18% |
| Adaptive bounded reduction | 56.33% |
| Adaptive P2 versus P1 monotonicity violations | 0 |

### Research improvements

- Independently reconstructed the deterministic recovery recurrence.
- Identified the limitations of fixed-credit bounded replay.
- Implemented state-dependent adaptive bounded recovery.
- Added mathematical and experimental regression tests.
- Integrated comparative results into the Streamlit dashboard.
- Preserved historical research scripts and outputs.

### Reproduce the audited results

```bash
python -m pip install -r requirements-research.txt
python scripts/verify_project.py
python -m pytest tests -v
```

### Technical documentation

- [Independent verification report](docs/verification-report.md)
- [Mathematical formulation](docs/mathematical-formulation.md)
- [Reproducibility guide](docs/reproducibility.md)
- [Research limitations](docs/limitations.md)

The reported improvements are simulated outcomes under
specified mathematical assumptions, not measured
real-world operational improvements.

The adaptive bounded model is an additional sensitivity
experiment. The original primary research results
remain unchanged.
