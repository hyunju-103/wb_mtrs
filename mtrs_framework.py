"""
mtrs_framework.py
-----------------
Question bank, weights, scoring and pathway logic for the MTRS Readiness Tool.
Edit this file to change questions, weights, thresholds or decision rules -
the Streamlit interface (app.py) reads everything from here.

Structure
  1. Rating scales
  2. Need module (scored separately - NOT part of readiness)
  3. Readiness dimensions (RF = readiness to formulate, RI = readiness to implement)
  4. Context & timing flags (modify the pathway, not the score)
  5. Scoring functions (dimension index, overall index, confidence)
  6. Critical gates
  7. Pathway recommendation: Focused / Phased / Comprehensive MTRS
"""

# ---------------------------------------------------------------- 1. SCALES
READINESS_LABELS = [
    "N/I - Not informed",
    "0 - Absent / contradicted",
    "1 - Initial / ad hoc",
    "2 - Partially established",
    "3 - Adequate to proceed",
    "4 - Strong & demonstrated",
]
NEED_LABELS = [
    "N/I - Not informed",
    "0 - Not at all",
    "1 - Slightly",
    "2 - Partly",
    "3 - Largely",
    "4 - Fully",
]
EVIDENCE_LABELS = [
    "0 - Assertion only",
    "1 - Credible self-report",
    "2 - Documentary evidence",
    "3 - Verified / demonstrated",
]
CONTEXT_OPTIONS = ["Unknown", "No", "Yes"]


def label_to_score(label):
    """'3 - Adequate' -> 3 ; 'N/I ...' or None -> None (N/I is NOT scored as zero)"""
    if label is None or str(label).startswith("N/I"):
        return None
    return int(str(label)[0])


def evidence_to_score(label):
    if label is None:
        return 0
    return int(str(label)[0])


# ---------------------------------------------------------------- 2. NEED
# (id, question, core?)  core=True -> also shown in the Quick (senior-level) version
NEED_QUESTIONS = [
    ("need_fiscal", "There is a clearly articulated fiscal need for additional or more stable revenue.", True),
    ("need_structural", "The revenue shortfall is structural rather than mainly temporary.", True),
    ("need_breadth", "Weaknesses are spread across tax policy, tax administration, customs and institutions "
                     "(rather than concentrated in one or two areas).", True),
    ("need_fragmented", "Current revenue reforms are fragmented or inconsistent and would benefit from one coordinated strategy.", False),
    ("need_link", "There is a clear link between additional revenue and expenditure, debt or development objectives.", True),
    ("need_objective", "The government has a clear problem statement / reform objective (e.g. raise revenue, stabilise revenue, "
                       "equity, simplification, compliance, reduce reliance on border or resource revenue).", False),
]

# ---------------------------------------------------------------- 3. DIMENSIONS
DIMENSIONS = [
    {
        "id": "POL", "name": "Political ownership & whole-of-government support", "stage": "RF", "weight": 15,
        "help": "Leading political and government officials and key revenue agencies should be fully supportive. "
                "A strong score requires more than an endorsement of the idea of an MTRS.",
        "questions": [
            ("pol_sponsor", "There is a named political sponsor with sufficient authority.", True),
            ("pol_formal", "The sponsor has publicly or formally committed to the MTRS process.", False),
            ("pol_mof", "The Minister of Finance supports the MTRS.", True),
            ("pol_rev_heads", "The heads of the tax and customs administrations support it.", True),
            ("pol_central", "Central agencies (planning, budget, civil service, digital government) are prepared to participate.", False),
            ("pol_difficult", "Political leaders are willing to consider difficult reforms (exemptions, enforcement, informality, "
                              "tax increases affecting influential groups).", True),
            ("pol_durable", "The commitment is likely to survive a cabinet reshuffle, election or change of leadership.", False),
        ],
        "actions": ["MTRS awareness workshop for senior political leadership and agency heads",
                    "Political-economy analysis of reform champions and blockers",
                    "Formal mandate (cabinet decision or ministerial order) naming the MTRS sponsor"],
    },
    {
        "id": "GOV", "name": "Governance & interagency coordination", "stage": "RF", "weight": 12,
        "help": "Institutional governance is a critical gate: without it the MTRS risks becoming a collection of unrelated agency plans.",
        "questions": [
            ("gov_lead", "There is a clear lead institution for the MTRS.", True),
            ("gov_roles", "Tax-policy and revenue-administration roles are distinct and decision rights are documented.", False),
            ("gov_coop", "Tax and customs administrations cooperate effectively.", True),
            ("gov_dispute", "There is a mechanism for resolving interagency disagreements.", False),
            ("gov_account", "It is clear who reports to cabinet, who can change the reform portfolio and who is accountable if milestones are missed.", False),
        ],
        "actions": ["Establish an MTRS steering committee and technical secretariat",
                    "Document decision rights and the interagency escalation route"],
    },
    {
        "id": "CAP", "name": "Implementation & absorption capacity", "stage": "RI", "weight": 12,
        "help": "Key question: how many major reform streams can institutions implement simultaneously without weakening core revenue operations?",
        "questions": [
            ("cap_senior", "Senior management can devote time and attention to the MTRS.", False),
            ("cap_core_team", "A dedicated core team can be assigned.", True),
            ("cap_congestion", "Reform congestion is manageable (other major reforms underway do not crowd out the MTRS).", True),
            ("cap_change", "Resistance and organisational change can be managed.", False),
            ("cap_program", "Programme-management capacity exists to monitor dependencies, milestones and risks.", False),
            ("cap_it", "Digital / IT reforms can be designed and delivered.", False),
            ("cap_procure", "Procurement timelines are compatible with the strategy.", False),
            ("cap_continuity", "Reform can proceed without undermining routine revenue collection.", True),
        ],
        "actions": ["Identify and formally assign the MTRS core team",
                    "Map ongoing reforms to assess congestion and sequencing",
                    "Set up a reform programme-management function (PMO)"],
    },
    {
        "id": "DATA", "name": "Data & analytical capability", "stage": "RF", "weight": 12,
        "help": "Imperfect data should not prevent an MTRS; it may instead call for ranges, scenarios and a parallel data-improvement programme.",
        "questions": [
            ("data_by_tax", "Revenue data are available by major tax, with domestic and border collections distinguished.", True),
            ("data_te", "Refunds, arrears, exemptions and tax expenditures are recorded.", False),
            ("data_breakdown", "Data are available by sector, taxpayer size and region, with consistent historical series.", False),
            ("data_reconciled", "Tax administration, customs and Treasury figures are reconciled.", True),
            ("data_timely", "Data are updated frequently enough for monitoring.", False),
            ("data_link", "Tax, customs and third-party data can be linked (common taxpayer identifier, legal data-sharing arrangements).", False),
            ("data_safeguards", "Confidentiality and cybersecurity safeguards are adequate.", False),
            ("data_forecast", "The country can produce credible revenue forecasts.", True),
            ("data_analysis", "The country can estimate tax expenditures, VAT/PIT/CIT gaps and distributional effects.", False),
        ],
        "actions": ["Tax-system diagnostic (e.g. tax-gap, tax-expenditure or administration assessment)",
                    "Data-improvement plan, including tax/customs/Treasury reconciliation",
                    "Use revenue ranges and scenarios instead of point estimates in the first phase"],
    },
    {
        "id": "FIS", "name": "Fiscal & strategic coherence (MTFF / MTBF)", "stage": "RF", "weight": 10,
        "help": "An enabling factor, not a critical condition. Test operational use of the framework, not just the existence of a document.",
        "questions": [
            ("fis_mtff", "An approved medium-term fiscal framework exists and is updated regularly.", True),
            ("fis_guides", "The medium-term framework genuinely guides annual budgets.", False),
            ("fis_projections", "Medium-term revenue projections are credible and linked to expenditure and debt objectives.", True),
            ("fis_bottomup", "Revenue targets are bottom-up estimates derived from reforms rather than top-down ambitions.", False),
            ("fis_scenarios", "The framework can incorporate uncertainty and alternative scenarios.", False),
            ("fis_calendar", "The MTRS timetable can be synchronised with the budget calendar.", False),
        ],
        "actions": ["Align the MTRS revenue objective with the MTFF and budget calendar",
                    "Strengthen macro-fiscal capacity for medium-term revenue projections"],
    },
    {
        "id": "TRK", "name": "Reform track record & existing strategies", "stage": "RI", "weight": 9,
        "help": "Past failure does not automatically mean delay - it may strengthen the case for a coordinated strategy if lessons were learnt.",
        "questions": [
            ("trk_success", "A major tax reform was formally adopted and implemented substantially as designed.", True),
            ("trk_results", "Past reforms produced the expected revenue or institutional results.", False),
            ("trk_learning", "Government evaluated past reforms and incorporated lessons into later reforms.", True),
            ("trk_trust", "There is no significant public backlash, reform fatigue or distrust arising from past reforms.", False),
            ("trk_existing", "Existing tax-policy, administration, customs and digital strategies are valid, government-owned and mutually consistent.", False),
            ("trk_consolidate", "Existing strategies can be consolidated into one MTRS without disrupting implementation.", False),
        ],
        "actions": ["Map and assess existing revenue strategies (validity, overlap, funding, gaps)",
                    "Lessons-learnt review of past tax reforms"],
    },
    {
        "id": "LEG", "name": "Legal readiness", "stage": "RI", "weight": 7,
        "help": "Can the legal framework support the reforms within the expected timetable? (Consult legal colleagues.)",
        "questions": [
            ("leg_powers", "Policy-making and administrative powers (including national vs. subnational taxing powers) are clearly assigned.", False),
            ("leg_timetable", "Required legislation can be passed within the expected timetable, or reforms can proceed through regulations.", True),
            ("leg_constraints", "No major constitutional, treaty, regional or judicial-challenge constraints are expected.", False),
            ("leg_rights", "Taxpayer rights and appeal mechanisms are adequate.", False),
        ],
        "actions": ["Legal review of the reform pipeline and legislative calendar"],
    },
    {
        "id": "STK", "name": "Stakeholder trust & engagement", "stage": "RI", "weight": 7,
        "help": "Separate consultation from communication. A communication campaign cannot compensate for fundamental distrust.",
        "questions": [
            ("stk_mapping", "Affected groups, likely winners, losers and blockers (incl. beneficiaries of exemptions) have been identified.", False),
            ("stk_consult", "Trusted consultation mechanisms exist and engagement can begin before reforms are finalised.", True),
            ("stk_distrib", "Government can discuss distributional impacts transparently.", False),
            ("stk_comm", "A responsible communication team can explain why revenue is needed and how it will be used.", True),
            ("stk_misinfo", "Government can respond quickly to misinformation with messages coordinated across institutions.", False),
        ],
        "actions": ["Stakeholder mapping and consultation plan",
                    "MTRS communication strategy and designated communication team"],
    },
    {
        "id": "RES", "name": "Skilled staff & reform financing", "stage": "RI", "weight": 6,
        "help": "Distinguish capability from availability. External assistance can fill a technical gap but not substitute for ownership.",
        "questions": [
            ("res_skills", "Tax-policy, legal, administrative, customs, economic and IT skills are available.", True),
            ("res_dedicated", "Skilled staff time can actually be dedicated to the MTRS.", False),
            ("res_retention", "Capacity can be retained during implementation (turnover is manageable).", False),
            ("res_dp", "Development partners can temporarily fill skill gaps, with a credible knowledge-transfer plan.", False),
            ("res_cost", "Implementation costs (staff, IT, operations) can be estimated and integrated into annual budgets.", True),
            ("res_sustain", "Systems can be maintained once development-partner financing ends.", False),
        ],
        "actions": ["Skills-gap assessment and capacity-development plan",
                    "Costing of the reform programme and coordination of development-partner support"],
    },
    {
        "id": "ME", "name": "Monitoring & accountability", "stage": "RI", "weight": 6,
        "help": "Readiness to track progress, measure outcomes and adjust the reform portfolio.",
        "questions": [
            ("me_baseline", "Reform baselines are available.", True),
            ("me_owner", "Each reform can have a responsible owner and dated milestones.", True),
            ("me_outcome", "Indicators can measure outcomes (not only activities) and separate reform gains from macroeconomic effects.", False),
            ("me_reporting", "Reporting is frequent enough for corrective action, with an escalation process for delays.", False),
            ("me_senior", "Progress reports will be presented to senior government and some information published.", False),
            ("me_adjust", "The portfolio can be adjusted without abandoning the strategy (incl. independent evaluation or audit).", False),
        ],
        "actions": ["Design the MTRS monitoring framework (baselines, owners, milestones, reporting cycle)"],
    },
]

STAGE_NAMES = {"RF": "Readiness to formulate", "RI": "Readiness to implement"}

LANDSCAPE_OPTIONS = [
    "Not assessed",
    "No meaningful reform programme",
    "Useful foundations that can be consolidated",
    "Too many overlapping strategies (reform congestion)",
]
TRACK_OPTIONS = [
    "Not assessed",
    "Strong reform track record",
    "Limited experience",
    "Failed reform but demonstrated learning",
    "Repeated failure without learning",
    "Reform fatigue or active public distrust",
]

# ---------------------------------------------------------------- 4. CONTEXT
CONTEXT_QUESTIONS = [
    ("ctx_election", "Is there an election within the next 12-24 months?"),
    ("ctx_election_block", "If so, is the election likely to prevent difficult decisions (rather than open a reform window)?"),
    ("ctx_crisis", "Is the country facing an acute macroeconomic or debt crisis?"),
    ("ctx_emergency", "Is emergency revenue mobilisation required?"),
    ("ctx_conflict", "Is the country affected by conflict, major security disruption or a major natural disaster?"),
    ("ctx_restructure", "Is a revenue-administration merger or major institutional restructuring underway?"),
    ("ctx_digital", "Is a major digital transformation already consuming implementation capacity?"),
    ("ctx_program", "Are there binding commitments under an IMF or other programme?"),
    ("ctx_dp_deadline", "Are development-partner deadlines driving the timetable?"),
    ("ctx_legislation", "Is major tax legislation already scheduled?"),
    ("ctx_intl", "Are regional or international tax obligations likely to affect the strategy?"),
    ("ctx_fcs", "Is the country an LIC, small developing state (SDS) or FCS?"),
]


def all_question_ids():
    ids = [q[0] for q in NEED_QUESTIONS]
    for d in DIMENSIONS:
        ids += [q[0] for q in d["questions"]]
    return ids


def shown_questions(questions, quick):
    return [q for q in questions if (q[2] or not quick)]


# ---------------------------------------------------------------- 5. SCORING
GREEN, AMBER = 65, 40   # traffic-light thresholds (0-100 index)


def traffic_light(score, green=GREEN, amber=AMBER):
    if score is None:
        return "grey"
    if score >= green:
        return "green"
    if score >= amber:
        return "amber"
    return "red"


def index_from(responses, qids):
    """D = 100 * sum(s) / (4 * n) over answered questions (equal question weights)."""
    vals = [label_to_score(responses.get(q)) for q in qids]
    vals = [v for v in vals if v is not None]
    if not vals:
        return None, 0
    return 100 * sum(vals) / (4 * len(vals)), len(vals)


def need_score(responses, quick):
    qs = shown_questions(NEED_QUESTIONS, quick)
    s, n = index_from(responses, [q[0] for q in qs])
    return {"score": s, "answered": n, "shown": len(qs)}


def dimension_scores(responses, quick):
    out = {}
    for d in DIMENSIONS:
        qs = shown_questions(d["questions"], quick)
        s, n = index_from(responses, [q[0] for q in qs])
        out[d["id"]] = {"score": s, "answered": n, "shown": len(qs)}
    return out


def weighted_index(dim_scores, weights, stage=None):
    """R = sum(W_d * D_d) / sum(W_d) over dimensions with at least one answer."""
    num, den = 0.0, 0.0
    for d in DIMENSIONS:
        if stage and d["stage"] != stage:
            continue
        s = dim_scores[d["id"]]["score"]
        if s is None:
            continue
        w = weights.get(d["id"], d["weight"])
        num += w * s
        den += w
    return None if den == 0 else num / den


def confidence(responses, evidence, quick, use_evidence):
    """Reported separately from readiness - never multiplied into the score."""
    qids = [q[0] for q in shown_questions(NEED_QUESTIONS, quick)]
    for d in DIMENSIONS:
        qids += [q[0] for q in shown_questions(d["questions"], quick)]
    answered = [q for q in qids if label_to_score(responses.get(q)) is not None]
    coverage = len(answered) / len(qids) if qids else 0
    ev = None
    value = coverage
    if use_evidence and answered:
        ev = sum(evidence_to_score(evidence.get(q)) for q in answered) / (3 * len(answered))
        value = 0.5 * coverage + 0.5 * ev
    level = "High" if value >= 0.75 else ("Medium" if value >= 0.5 else "Low")
    ni = [q for q in qids if q not in answered]
    return {"coverage": coverage, "evidence": ev, "value": value, "level": level, "not_informed": ni}


# ---------------------------------------------------------------- 6. CRITICAL GATES
def _min_ok(responses, qids, threshold=2):
    """Gate passes if every listed question scores >= threshold.
    Returns True / False / None (None = not informed)."""
    vals = [label_to_score(responses.get(q)) for q in qids]
    if all(v is None for v in vals):
        return None
    return all((v is not None and v >= threshold) for v in vals)


def critical_gates(responses, context):
    acute = any(context.get(k) == "Yes" for k in ("ctx_crisis", "ctx_conflict"))
    baseline_vals = [label_to_score(responses.get(q)) for q in ("data_by_tax", "me_baseline")]
    if all(v is None for v in baseline_vals):
        baseline = None
    else:
        baseline = max(v for v in baseline_vals if v is not None) >= 2
    return [
        {"id": "G1", "name": "Minimum political sponsorship (named sponsor + Minister of Finance)",
         "status": _min_ok(responses, ["pol_sponsor", "pol_mof"])},
        {"id": "G2", "name": "Credible lead institution",
         "status": _min_ok(responses, ["gov_lead"])},
        {"id": "G3", "name": "Participation of tax and customs administrations",
         "status": _min_ok(responses, ["pol_rev_heads"])},
        {"id": "G4", "name": "Minimum core-team capacity",
         "status": _min_ok(responses, ["cap_core_team"])},
        {"id": "G5", "name": "Minimum ability to establish a revenue baseline",
         "status": baseline},
        {"id": "G6", "name": "No acute crisis or conflict making a broad launch unrealistic",
         "status": (None if all(context.get(k, "Unknown") == "Unknown" for k in ("ctx_crisis", "ctx_conflict"))
                    else not acute)},
    ]


# ---------------------------------------------------------------- 7. PATHWAY
PATHWAYS = {
    "Comprehensive": {
        "title": "Comprehensive MTRS",
        "colour": "#1a9850",
        "desc": "An integrated, whole-of-government strategy covering all four MTRS pillars: a clear revenue and "
                "tax-system objective, comprehensive reform of tax policy, administration and the legal framework, "
                "sustained political commitment, and coordinated capacity development and external support.",
    },
    "Phased": {
        "title": "Phased / minimum-viable MTRS",
        "colour": "#fdae61",
        "desc": "Retain all four MTRS pillars but start with a smaller first wave of priority reforms, while progressively "
                "strengthening governance, capacity, data and ownership. Scale up to a comprehensive MTRS as foundations mature.",
    },
    "Focused": {
        "title": "Focused revenue reform programme",
        "colour": "#d73027",
        "desc": "Concentrate on a few high-priority reforms (or urgent measures) where weaknesses are concentrated or "
                "where conditions do not yet support a broad cross-government agenda, while preparing the ground for an MTRS. "
                "Note: this is a starting point, not a full MTRS, unless it upholds all four pillars.",
    },
}


def _s(responses, q):
    return label_to_score(responses.get(q))


def recommend_pathway(need, R, RF, RI, dims, gates, conf, context, landscape, track):
    """Transparent rule-based decision. Returns pathway key + reasons, constraints and timing advice."""
    reasons, constraints = [], []
    gate_fail = [g for g in gates if g["status"] is False]
    gate_unknown = [g for g in gates if g["status"] is None]
    political_fail = any(g["id"] in ("G1", "G3") for g in gate_fail)
    acute = context.get("ctx_crisis") == "Yes" or context.get("ctx_conflict") == "Yes"
    emergency = context.get("ctx_emergency") == "Yes"
    restructuring = context.get("ctx_restructure") == "Yes"
    pol = dims["POL"]["score"]
    breadth = need.get("breadth")

    # ---------------- Focused triggers
    focused_triggers = []
    if political_fail:
        focused_triggers.append("Minimum political sponsorship or revenue-agency participation is not in place.")
    if pol is not None and pol < AMBER:
        focused_triggers.append("Political commitment to a broad cross-government agenda is limited (political ownership in the red zone).")
    if acute and emergency:
        focused_triggers.append("Acute crisis/conflict combined with emergency revenue needs calls for targeted measures first.")
    if R is not None and R < AMBER:
        focused_triggers.append("Overall readiness is low (red zone).")
    if breadth is not None and breadth <= 1:
        focused_triggers.append("Revenue-system weaknesses are concentrated in one or two areas, so a comprehensive strategy may add unnecessary complexity.")
    if need.get("score") is not None and need["score"] < AMBER:
        focused_triggers.append("The strategic need for a coordinated medium-term strategy is weak.")

    # ---------------- Comprehensive conditions
    comp_ok = (R is not None and R >= GREEN and RF is not None and RF >= GREEN and RI is not None and RI >= AMBER
               and not gate_fail and not acute and not restructuring and conf["level"] != "Low"
               and not (breadth is not None and breadth <= 1))

    if focused_triggers:
        key = "Focused"
        reasons = focused_triggers
    elif comp_ok:
        key = "Comprehensive"
        reasons = ["Readiness is broadly strong (overall and readiness-to-formulate in the green zone).",
                   "All critical gates are met.",
                   "Evidence confidence is adequate.",
                   "No acute crisis or major institutional restructuring is absorbing management attention."]
    else:
        key = "Phased"
        reasons = ["Political ownership exists, so all four MTRS pillars can be retained."]
        if R is not None and R < GREEN:
            reasons.append("Overall readiness is in the amber zone: capacity or data limitations call for a smaller first wave.")
        if RI is not None and RI < AMBER:
            reasons.append("Readiness to implement is weak: implementation should be sequenced.")
        if gate_fail:
            reasons.append("Some critical gates are not met: " + "; ".join(g["name"] for g in gate_fail) + ".")
        if restructuring:
            reasons.append("Institutional restructuring is underway: management attention is focused on stabilisation.")
        if acute:
            reasons.append("Acute crisis or conflict: a broad launch is unrealistic now.")
        if conf["level"] == "Low":
            reasons.append("Evidence confidence is low: a comprehensive launch would rest on weak evidence.")

    # ---------------- Constraints (red/amber dimensions)
    for d in DIMENSIONS:
        s = dims[d["id"]]["score"]
        if s is not None and s < AMBER:
            constraints.append((d["name"], s, d["actions"]))
    for d in DIMENSIONS:
        s = dims[d["id"]]["score"]
        if s is not None and AMBER <= s < GREEN:
            constraints.append((d["name"], s, d["actions"][:1]))

    # ---------------- First-wave size
    cap = dims["CAP"]["score"]
    if key == "Comprehensive":
        first_wave = "Integrated portfolio across tax policy, tax administration, customs and legal framework, sequenced over 4-5 years."
    elif key == "Phased":
        n = 3 if (cap is None or cap < AMBER) else (4 if cap < GREEN else 5)
        first_wave = f"Maximum of about {n} priority reforms in the first wave, plus capacity-building and data workstreams."
    else:
        first_wave = "1-3 targeted reforms or urgent measures, avoiding measures that would undermine the future tax system."

    # ---------------- Timing recommendation
    timing = []
    if context.get("ctx_election") == "Yes" and context.get("ctx_election_block") == "Yes":
        timing.append("Undertake diagnostics now and adopt the strategy after the elections.")
    elif context.get("ctx_election") == "Yes":
        timing.append("The election may open a reform window: secure cross-party or incoming-government buy-in early.")
    if emergency or acute:
        timing.append("Implement urgent revenue measures while preparing the MTRS (crisis-response with a medium-term bridge); "
                      "define a trigger for moving to a full MTRS.")
    if restructuring or context.get("ctx_digital") == "Yes":
        timing.append("Wait for institutional stabilisation or sequence the MTRS around the ongoing restructuring / digital transformation.")
    if context.get("ctx_program") == "Yes" or context.get("ctx_dp_deadline") == "Yes":
        timing.append("Incorporate the MTRS into the ongoing programme and align milestones with programme commitments.")
    if context.get("ctx_legislation") == "Yes":
        timing.append("Align the MTRS with the scheduled tax legislation rather than running parallel processes.")
    if not timing:
        timing.append("Launch now." if key == "Comprehensive" else "Launch preparation now.")

    # ---------------- Landscape & track record notes
    notes = []
    if landscape == LANDSCAPE_OPTIONS[1]:
        notes.append("No meaningful reform programme exists: the MTRS (or focused programme) will need to build the reform pipeline from diagnostics.")
    elif landscape == LANDSCAPE_OPTIONS[2]:
        notes.append("Useful foundations exist: consolidate existing strategies into the MTRS rather than starting from scratch.")
    elif landscape == LANDSCAPE_OPTIONS[3]:
        notes.append("Reform congestion: the immediate priority may be to consolidate existing strategies under unified governance, "
                     "prioritisation and monitoring rather than produce another large strategy document.")
    if track == TRACK_OPTIONS[4]:
        notes.append("Repeated reform failure without learning: start with a lessons-learnt review and a smaller portfolio.")
    elif track == TRACK_OPTIONS[5]:
        notes.append("Reform fatigue or public distrust: invest in stakeholder engagement and early wins before difficult measures.")
    elif track == TRACK_OPTIONS[3]:
        notes.append("Past failure with demonstrated learning can strengthen the case for a coordinated strategy.")
    if context.get("ctx_fcs") == "Yes":
        notes.append("LIC/SDS/FCS: consider a minimum viable MTRS - uphold the four pillars, use target ranges or indicative "
                     "estimates, and sequence a small number of reforms with gradual scale-up.")
    if gate_unknown:
        notes.append("Some critical gates could not be assessed (not informed): " + "; ".join(g["name"] for g in gate_unknown) + ".")

    # ---------------- Preparation actions (always useful)
    prep = []
    for g in gate_fail:
        prep.append({"G1": "Secure a formal mandate and a named political sponsor",
                     "G2": "Designate the lead institution and set up a steering mechanism",
                     "G3": "Engage heads of tax and customs administrations (awareness workshop)",
                     "G4": "Identify and assign the MTRS core team",
                     "G5": "Establish a revenue baseline through a tax-system diagnostic",
                     "G6": "Define crisis-response measures and a trigger for launching the MTRS"}[g["id"]])
    if conf["level"] == "Low":
        prep.append("Request an MTRS scoping mission to collect evidence and validate this assessment")

    return {"key": key, "reasons": reasons, "constraints": constraints, "first_wave": first_wave,
            "timing": timing, "notes": notes, "prep": prep}


def narrative(country, key, need_s, R, conf, constraints, first_wave):
    """Plain-language statement - avoids a bare 'Country X scores 62'."""
    fmt = lambda x: "n/a" if x is None else f"{x:.0f}"
    weak = [c[0].split(" (")[0].lower() for c in constraints if c[1] < AMBER][:3]
    weak_txt = (", ".join(weak[:-1]) + " and " + weak[-1]) if len(weak) > 1 else (weak[0] if weak else "")
    title = PATHWAYS[key]["title"]
    s = (f"{country or 'The country'} scores {fmt(need_s)}/100 on need for an MTRS and {fmt(R)}/100 on overall readiness "
         f"(evidence confidence: {conf['level'].lower()}). ")
    if weak_txt:
        s += f"The main constraints are {weak_txt}. "
    s += f"The recommended starting point is a {title.lower()}. {first_wave} Readiness should be reassessed after 12 months."
    return s
