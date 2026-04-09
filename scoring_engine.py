"""
scoring_engine.py
═══════════════════════════════════════════════════════════
Keyword-based answer scoring engine for HR Interview Screener.
Each question has a set of expected keywords/concepts.
Score = (keywords_found / total_keywords) × 10  (capped at 10)
Plus bonus points for answer length and structure.
═══════════════════════════════════════════════════════════
"""

from typing import TypedDict
import re

# ── Score Result Type ─────────────────────────────────────────────────────
class ScoreResult(TypedDict):
    score: int
    max_score: int
    feedback: str
    keywords_found: list[str]
    keywords_missed: list[str]


# ══════════════════════════════════════════════════════════════════════════
# SCORING RUBRICS — per role, per question
# Each entry: { "keywords": [...], "weight": int, "tip": str }
# ══════════════════════════════════════════════════════════════════════════

RUBRICS = {

    # ── SOFTWARE ENGINEER ─────────────────────────────────────────────────
    "Software Engineer": {
        1: {"keywords": ["python","java","javascript","typescript","c++","react","node","django","spring","experience","years","project","backend","frontend","fullstack"],
            "weight": 8, "tip": "Mention specific languages, frameworks, and years of experience."},
        2: {"keywords": ["encapsulation","inheritance","polymorphism","abstraction","class","object","overriding","overloading","interface","example"],
            "weight": 9, "tip": "Name all 4 OOP pillars and provide a concrete real-world example."},
        3: {"keywords": ["rest","graphql","endpoint","query","schema","http","json","over-fetching","under-fetching","flexibility","stateless"],
            "weight": 8, "tip": "Explain REST vs GraphQL with trade-offs and use cases."},
        4: {"keywords": ["debug","log","reproduce","stack trace","breakpoint","rollback","fix","root cause","monitor","lesson","production"],
            "weight": 8, "tip": "Describe a real debugging scenario with root cause analysis."},
        5: {"keywords": ["git","branch","merge","pull request","gitflow","main","develop","feature","rebase","commit","conflict"],
            "weight": 7, "tip": "Explain GitFlow or trunk-based development with branching strategy."},
        6: {"keywords": ["unit test","integration test","tdd","test driven","coverage","pytest","jest","mock","ci/cd","code review","sonar"],
            "weight": 9, "tip": "Mention TDD, specific testing frameworks, and CI/CD integration."},
        7: {"keywords": ["sql","nosql","mongodb","postgresql","mysql","acid","schema","relational","document","key-value","scalability"],
            "weight": 8, "tip": "Explain SQL vs NoSQL with use cases like ACID compliance vs scalability."},
        8: {"keywords": ["aws","azure","gcp","docker","kubernetes","lambda","ec2","s3","deploy","ci/cd","terraform","microservice"],
            "weight": 7, "tip": "Name specific cloud services and describe a real deployment experience."},
        9: {"keywords": ["cache","caching","redis","index","query optimization","lazy loading","cdn","profiling","async","pagination","bottleneck"],
            "weight": 8, "tip": "Mention caching, indexing, profiling tools, and async programming."},
        10:{"keywords": ["leadership","architect","senior","team lead","open source","contribute","learn","grow","technology","goal"],
            "weight": 6, "tip": "Show ambition with a clear career trajectory in software engineering."},
    },

    # ── DATA ANALYST ─────────────────────────────────────────────────────
    "Data Analyst": {
        1: {"keywords": ["python","sql","excel","tableau","power bi","pandas","numpy","analysis","dashboard","reporting","statistics"],
            "weight": 8, "tip": "List specific tools, languages, and domain experience."},
        2: {"keywords": ["supervised","unsupervised","classification","regression","clustering","k-means","linear regression","label","training","prediction"],
            "weight": 9, "tip": "Define both types with clear examples like spam detection vs customer segmentation."},
        3: {"keywords": ["imputation","mean","median","drop","remove","forward fill","interpolation","knn","flag","analyze","missing"],
            "weight": 8, "tip": "Name at least 3 strategies: removal, mean/median imputation, KNN imputation."},
        4: {"keywords": ["problem","dataset","clean","transform","model","insight","result","impact","stakeholder","visualize","business"],
            "weight": 9, "tip": "Use the STAR method: Situation, Task, Action, Result with measurable impact."},
        5: {"keywords": ["mean","median","mode","average","outlier","skewed","distribution","central tendency","robust"],
            "weight": 7, "tip": "Explain when median beats mean (skewed data), and when mode is relevant."},
        6: {"keywords": ["select","join","group by","having","subquery","window function","rank","partition","order by","aggregate"],
            "weight": 9, "tip": "Demonstrate SQL proficiency with GROUP BY, HAVING, and subqueries."},
        7: {"keywords": ["bar","line","pie","scatter","histogram","heatmap","tableau","power bi","matplotlib","seaborn","audience","purpose"],
            "weight": 7, "tip": "Match chart types to data types and explain your decision process."},
        8: {"keywords": ["hypothesis","control","variant","p-value","significance","sample size","conversion","split","test","statistical"],
            "weight": 9, "tip": "Explain hypothesis testing, p-value, statistical significance, and sample sizing."},
        9: {"keywords": ["correlation","causation","confounding","variable","example","spurious","experiment","prove","association"],
            "weight": 8, "tip": "Give a clear example like ice cream sales vs drowning (both caused by summer)."},
        10:{"keywords": ["simple","story","visual","non-technical","executive","summary","chart","dashboard","question","recommend","avoid jargon"],
            "weight": 7, "tip": "Emphasize data storytelling, visuals-first, and actionable recommendations."},
    },

    # ── MARKETING ────────────────────────────────────────────────────────
    "Marketing Executive": {
        1: {"keywords": ["campaign","brand","digital","social","content","roi","growth","result","audience","strategy","market"],
            "weight": 8, "tip": "Lead with results and metrics from your best campaigns."},
        2: {"keywords": ["inbound","outbound","content","seo","email","cold call","paid","organic","pull","push","attract"],
            "weight": 8, "tip": "Define both clearly and justify your preference with examples."},
        3: {"keywords": ["roi","cpa","ctr","conversion","revenue","cost","kpi","metric","attribution","roas","funnel","lead"],
            "weight": 9, "tip": "Name specific KPIs: CAC, LTV, ROAS, conversion rate, CTR."},
        4: {"keywords": ["seo","sem","google","facebook","instagram","email","content","paid","organic","ppc","social media","ads"],
            "weight": 8, "tip": "Show breadth across channels and depth in 1-2 specialties."},
        5: {"keywords": ["persona","research","demographics","psychographics","pain point","goal","behavior","survey","interview","segment"],
            "weight": 8, "tip": "Walk through research → demographics → goals → pain points → messaging."},
        6: {"keywords": ["failure","lesson","learn","wrong","mistake","improve","data","analyze","pivot","adjust","outcome"],
            "weight": 7, "tip": "Show self-awareness and learning agility — what changed after the failure?"},
        7: {"keywords": ["blog","newsletter","linkedin","conference","google","algorithm","test","experiment","community","trend"],
            "weight": 6, "tip": "Show proactiveness: specific publications, communities, or testing habits."},
        8: {"keywords": ["hubspot","mailchimp","salesforce","marketo","automation","workflow","email","crm","lead","nurture","sequence"],
            "weight": 7, "tip": "Name tools and describe a specific automation workflow you built."},
        9: {"keywords": ["crisis","respond","acknowledge","transparent","monitor","social","statement","team","empathy","fast","control"],
            "weight": 8, "tip": "Show a 5-step PR crisis playbook: acknowledge, assess, respond, monitor, learn."},
        10:{"keywords": ["organic","content","community","referral","partnership","seo","viral","budget","prioritize","channel","test"],
            "weight": 7, "tip": "Focus on high-ROI channels: organic content, community, strategic partnerships."},
    },

    # ── HR MANAGER ───────────────────────────────────────────────────────
    "HR Manager": {
        1: {"keywords": ["talent","people","culture","strategy","recruit","performance","policy","compliance","employee","engagement","experience"],
            "weight": 8, "tip": "Articulate your HR philosophy linking people strategy to business outcomes."},
        2: {"keywords": ["jd","job description","source","screen","interview","offer","onboard","background","check","pipeline","candidate"],
            "weight": 8, "tip": "Walk through each step of the recruitment funnel with specifics."},
        3: {"keywords": ["listen","mediate","neutral","investigate","policy","document","resolve","escalate","fair","both sides","outcome"],
            "weight": 9, "tip": "Show structured conflict resolution: gather facts, mediate, document, resolve."},
        4: {"keywords": ["pip","performance improvement","goal","feedback","kpi","coaching","mentor","document","termination","support"],
            "weight": 9, "tip": "Describe PIPs, coaching approach, and when to escalate to termination."},
        5: {"keywords": ["diversity","inclusion","equity","bias","training","hire","panel","metrics","belong","policy","program"],
            "weight": 8, "tip": "Cite specific D&I initiatives you've implemented with measurable results."},
        6: {"keywords": ["workday","sap","oracle","bamboo","hris","payroll","automate","report","data","self-service","integrate"],
            "weight": 7, "tip": "Name HRIS platforms and specific HR processes you automated."},
        7: {"keywords": ["attrition","retention","exit interview","engagement","survey","culture","compensation","growth","recognize","benefit"],
            "weight": 8, "tip": "Connect exit interviews → root causes → targeted retention programs."},
        8: {"keywords": ["labor law","compliance","policy","update","training","legal","audit","handbook","regulation","risk","document"],
            "weight": 8, "tip": "Show proactive compliance: monitoring labor law changes and policy updates."},
        9: {"keywords": ["day one","buddy","training","checklist","culture","system","mentor","90 day","feedback","integration","welcome"],
            "weight": 7, "tip": "Describe a structured onboarding with a buddy program and 90-day plan."},
        10:{"keywords": ["employer brand","glassdoor","social","linkedin","employee","testimonial","culture","value","career","candidate"],
            "weight": 7, "tip": "Include employee advocacy, Glassdoor management, and EVP (Employer Value Proposition)."},
    },

    # ── PROJECT MANAGER ──────────────────────────────────────────────────
    "Project Manager": {
        1: {"keywords": ["agile","waterfall","scrum","pmp","project","team","deadline","budget","scope","deliver","stakeholder"],
            "weight": 8, "tip": "Mention methodologies, certifications, and types of projects managed."},
        2: {"keywords": ["agile","scrum","kanban","waterfall","sprint","iteration","backlog","ceremony","flexibility","predictive","adaptive"],
            "weight": 9, "tip": "Define all 4 clearly and match each to a use case."},
        3: {"keywords": ["scope","budget","timeline","team","stakeholder","risk","milestone","deliver","outcome","size","communication"],
            "weight": 9, "tip": "Use specific numbers: team size, budget, duration, and measurable outcome."},
        4: {"keywords": ["scope creep","change request","stakeholder","baseline","document","approve","impact","negotiate","no","boundary"],
            "weight": 8, "tip": "Describe your change control process and how you say no with data."},
        5: {"keywords": ["crashing","fast tracking","resource","reprioritize","escalate","risk","recovery","communicate","plan","timeline"],
            "weight": 9, "tip": "Show recovery tactics: crashing, fast-tracking, re-baselining, stakeholder communication."},
        6: {"keywords": ["jira","asana","trello","ms project","monday","gantt","sprint","board","report","dashboard","tool"],
            "weight": 7, "tip": "Describe specific features you use: Gantt charts, sprint boards, burndown reports."},
        7: {"keywords": ["risk register","probability","impact","mitigation","contingency","monitor","identify","assess","track","matrix"],
            "weight": 8, "tip": "Walk through a risk register with probability × impact matrix."},
        8: {"keywords": ["motivate","align","communicate","trust","goal","conflict","accountability","cross-functional","influence","feedback"],
            "weight": 8, "tip": "Describe influence without authority — your key PM superpower."},
        9: {"keywords": ["status report","rag","red amber green","executive","summary","milestone","risk","issue","next steps","weekly"],
            "weight": 7, "tip": "Describe a RAG status dashboard with milestone tracking and risk log."},
        10:{"keywords": ["pmp","prince2","csm","agile","certified","exam","benefit","value","credential","knowledge","career"],
            "weight": 6, "tip": "Mention certifications and how they've directly improved your PM practice."},
    },

    # ── SALES EXECUTIVE ──────────────────────────────────────────────────
    "Sales Executive": {
        1: {"keywords": ["quota","target","revenue","deal","b2b","saas","enterprise","territory","industry","number","achieve","exceed"],
            "weight": 8, "tip": "Lead with numbers: quota attainment %, deal sizes, and industries sold."},
        2: {"keywords": ["prospect","qualify","demo","proposal","negotiate","close","follow-up","spin","challenger","meddic","methodology","pipeline"],
            "weight": 9, "tip": "Name your methodology (SPIN/MEDDIC/Challenger) and walk through each stage."},
        3: {"keywords": ["salesforce","hubspot","crm","pipeline","forecast","activity","opportunity","log","report","stage","deal"],
            "weight": 8, "tip": "Show data-driven selling: pipeline hygiene, forecasting accuracy, and activity tracking."},
        4: {"keywords": ["deal","size","enterprise","close","strategy","champion","stakeholder","negotiation","value","outcome","win"],
            "weight": 9, "tip": "Use STAR format with specific deal value, cycle length, and closing strategy."},
        5: {"keywords": ["value","roi","cost","expensive","justify","compare","benefit","problem","total cost","investment","outcome"],
            "weight": 8, "tip": "Never discount immediately — reframe price as ROI and total value delivered."},
        6: {"keywords": ["discipline","prospecting","calls","outreach","pipeline","cadence","daily","weekly","review","prioritize","habit"],
            "weight": 8, "tip": "Describe a specific daily routine: prospecting time, call blocks, and pipeline reviews."},
        7: {"keywords": ["lost","competitor","lesson","price","relationship","evaluate","next time","different","learn","reflect","improve"],
            "weight": 7, "tip": "Show self-awareness and a post-mortem mentality — what specifically would change?"},
        8: {"keywords": ["upsell","cross-sell","expand","renewal","account","existing","trust","need","recommend","value","relationship"],
            "weight": 7, "tip": "Tie upsell/cross-sell to solving additional customer pain points, not just selling more."},
        9: {"keywords": ["relationship","trust","check-in","value","review","qbr","business review","proactive","advocate","referral","retention"],
            "weight": 7, "tip": "Describe QBRs (Quarterly Business Reviews) and proactive relationship management."},
        10:{"keywords": ["management","leadership","mentor","team","individual","goal","transition","develop","coach","revenue","strategy"],
            "weight": 6, "tip": "Show ambition with a concrete plan — whether staying IC or moving to leadership."},
    },
}


# ── Scoring Function ──────────────────────────────────────────────────────
def score_answer(role: str, q_num: int, answer: str) -> ScoreResult:
    """Score a candidate's answer using keyword matching + length bonus."""
    rubric   = RUBRICS.get(role, {}).get(q_num, {})
    keywords = rubric.get("keywords", [])
    tip      = rubric.get("tip", "Provide more detail in your answer.")

    if not keywords:
        return ScoreResult(score=5, max_score=10, feedback="Answer recorded.",
                           keywords_found=[], keywords_missed=[])

    ans_lower = answer.lower()
    found     = [kw for kw in keywords if kw in ans_lower]
    missed    = [kw for kw in keywords if kw not in ans_lower]

    # Base score: keyword coverage (0–8)
    coverage = len(found) / len(keywords)
    base     = round(coverage * 8)

    # Bonus: answer length (up to +2)
    words    = len(answer.split())
    if words >= 80:   length_bonus = 2
    elif words >= 40: length_bonus = 1
    else:             length_bonus = 0

    raw_score = min(base + length_bonus, 10)

    # Generate feedback
    feedback = _generate_feedback(raw_score, found, missed, tip, words)

    return ScoreResult(
        score=raw_score,
        max_score=10,
        feedback=feedback,
        keywords_found=found[:8],
        keywords_missed=missed[:5],
    )


def _generate_feedback(score: int, found: list, missed: list,
                        tip: str, word_count: int) -> str:
    lines = []

    if score >= 9:
        lines.append("🌟 Excellent answer! Comprehensive and well-structured.")
    elif score >= 7:
        lines.append("✅ Good answer. Covers most key concepts clearly.")
    elif score >= 5:
        lines.append("⚠️ Average answer. Some important concepts were missing.")
    elif score >= 3:
        lines.append("❌ Below average. The answer lacked depth and key terms.")
    else:
        lines.append("🔴 Weak answer. Please elaborate with specific examples and technical terms.")

    if word_count < 30:
        lines.append("📝 Too brief — expand your answer with examples and details.")
    elif word_count < 60:
        lines.append("📝 Moderate length — consider adding more specifics.")

    if found:
        lines.append(f"✓ Key concepts covered: {', '.join(found[:5])}")
    if missed:
        lines.append(f"💡 Tip to improve: {tip}")

    return " | ".join(lines)


def get_feedback(role: str, q_num: int) -> str:
    """Return the tip/hint for a question without scoring."""
    return RUBRICS.get(role, {}).get(q_num, {}).get("tip", "Provide a detailed answer.")
