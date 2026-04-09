"""
╔══════════════════════════════════════════════════════════╗
║   HR INTERVIEW SCREENER — Python + AIML Backend          ║
║   Author: AI Project                                     ║
║   Stack:  Python + AIML + Flask + Keyword Scoring Engine ║
║   Update: 50 questions per role — 300 total              ║
║           Random 10 selected per session                 ║
╚══════════════════════════════════════════════════════════╝

Install:
    pip install python-aiml flask flask-cors

Run:
    python app.py

Then open:  http://localhost:7000
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import aiml, os, random
from datetime import datetime
from scoring_engine import score_answer, get_feedback

# ── App Setup ─────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
app  = Flask(__name__, static_folder=BASE)
CORS(app)

# ── Load AIML Kernel ──────────────────────────────────────────────────────
kernel = aiml.Kernel()
kernel.verbose(False)
brain  = os.path.join(BASE, "interview_brain.aiml")
cache  = os.path.join(BASE, "interview.brn")

if os.path.exists(cache):
    kernel.loadBrain(cache)
else:
    kernel.learn(brain)
    kernel.saveBrain(cache)

# ── Session Store (in-memory) ─────────────────────────────────────────────
sessions: dict = {}

# ══════════════════════════════════════════════════════════════════════════
# QUESTION BANK — 50 questions per role, 300 total
# Each session randomly draws 10 unique questions from the pool.
# ══════════════════════════════════════════════════════════════════════════
QUESTION_BANK = {

    # ─────────────────────────────────────────────────────────────────────
    "Software Engineer": [
        # Core / Background
        "Tell me about yourself and your programming background. What languages and frameworks are you most proficient in?",
        "Walk me through your most technically challenging project. What made it hard and how did you overcome it?",
        "How do you keep your technical skills up to date? Describe your learning routine.",
        "Describe a time you had to learn a new technology quickly for a project. How did you approach it?",
        "What does your ideal development environment and workflow look like?",
        # OOP & Design
        "Explain the four pillars of Object-Oriented Programming with a real-world example for each.",
        "What are the SOLID principles? Give a concrete example of how you have applied one in production.",
        "Explain the difference between an abstract class and an interface. When would you use each?",
        "What design patterns do you use most often? Explain one with a real-world use case.",
        "How do you decide when to use inheritance versus composition?",
        # APIs & Architecture
        "What is the difference between REST and GraphQL APIs? When would you choose one over the other?",
        "Explain microservices architecture. What are the benefits and trade-offs compared to a monolith?",
        "What is event-driven architecture? Describe a use case where you would apply it.",
        "How do you design an API for scalability and backward compatibility?",
        "What is the difference between synchronous and asynchronous communication in distributed systems?",
        # Debugging & Quality
        "Describe a challenging bug you encountered in production. How did you debug it and what did you learn?",
        "How do you ensure code quality? Describe your experience with testing — unit, integration, and E2E.",
        "Explain Test-Driven Development. Have you used it? What were the benefits and drawbacks?",
        "What is your approach to code reviews? What do you look for when reviewing someone else's code?",
        "How do you handle technical debt in a fast-moving codebase?",
        # Version Control & CI/CD
        "What is your experience with version control (Git)? Explain branching strategies like GitFlow.",
        "Describe your CI/CD pipeline experience. What tools have you used and what did the pipeline look like?",
        "How do you handle merge conflicts in a team environment?",
        "What is the difference between Git rebase and Git merge? When do you use each?",
        "How do you manage secrets and environment variables securely in a CI/CD pipeline?",
        # Databases
        "Explain the difference between SQL and NoSQL databases. When would you use each?",
        "What is database normalization? Explain the first three normal forms.",
        "How do you optimize a slow SQL query? Walk me through your process.",
        "What is an index in a database? How does it improve performance and what are the trade-offs?",
        "Explain ACID properties. Why are they important in transactional systems?",
        # Cloud & DevOps
        "What is your experience with cloud platforms (AWS/Azure/GCP)? Describe a deployment you have done.",
        "Explain the difference between containers and virtual machines. When would you use Docker vs a VM?",
        "What is Kubernetes and what problem does it solve? Have you worked with it in production?",
        "How do you approach infrastructure as code? What tools have you used (Terraform, CloudFormation)?",
        "What is a serverless architecture? What are its benefits and limitations?",
        # Performance & Security
        "How do you handle performance optimization in your applications? Name specific techniques you have used.",
        "What is caching? Describe different caching strategies such as CDN, in-memory, and database query cache.",
        "How do you prevent common security vulnerabilities like SQL injection, XSS, and CSRF?",
        "Explain the concept of rate limiting. How would you implement it in a web API?",
        "How do you approach load testing and capacity planning for a new system?",
        # Concurrency & Systems
        "What is the difference between concurrency and parallelism? Give a real example of each.",
        "How do you handle race conditions in a multi-threaded application?",
        "Explain the CAP theorem. How does it affect your database and system design decisions?",
        "What is a message queue? Describe a use case where you would use RabbitMQ or Kafka.",
        "How would you design a system to handle one million requests per day? Walk me through your architecture.",
        # Soft Skills & Career
        "Describe a time you disagreed with a technical decision. How did you handle it?",
        "How do you communicate technical concepts to non-technical stakeholders?",
        "Tell me about a time you mentored a junior developer. What approach did you take?",
        "How do you prioritize tasks when you have multiple urgent deadlines?",
        "Where do you see yourself in 5 years? What are your career goals in software engineering?",
    ],

    # ─────────────────────────────────────────────────────────────────────
    "Data Analyst": [
        # Background & Tools
        "Tell me about yourself. What is your background in data analysis and what tools do you use daily?",
        "Walk me through a data project you are most proud of. What was the business impact?",
        "What is your experience with Python for data analysis? Which libraries do you use most?",
        "Describe your experience with SQL. What is the most complex query you have written?",
        "What BI tools have you used such as Tableau, Power BI, or Looker? Which do you prefer and why?",
        # Statistics & ML
        "Explain the difference between supervised and unsupervised machine learning with real-world examples.",
        "What is the difference between mean, median, and mode? When is each the right measure to use?",
        "Explain A/B testing. How would you design and analyze an A/B test for a new product feature?",
        "What is the difference between correlation and causation? Give an example where they differ.",
        "What is p-value and statistical significance? How do you interpret them in a business context?",
        "Explain the concept of overfitting. How do you detect and prevent it in a model?",
        "What is the difference between Type I and Type II errors? Why does this matter in business decisions?",
        "What is regression analysis? Describe when you would use linear versus logistic regression.",
        "Explain the bias-variance trade-off in machine learning models.",
        "What is cross-validation and why is it important when building predictive models?",
        # Data Cleaning & Processing
        "How do you handle missing data in a dataset? Describe at least 3 strategies with their trade-offs.",
        "How do you detect and handle outliers in a dataset?",
        "Describe your approach to data cleaning. What are the most common issues you encounter?",
        "How do you validate the accuracy and reliability of a dataset before starting analysis?",
        "What is data wrangling? Walk me through how you have transformed raw data into a usable format.",
        # SQL Deep Dive
        "Write a query to find the top 5 customers by total revenue. Explain your approach step by step.",
        "Explain the difference between INNER JOIN, LEFT JOIN, RIGHT JOIN, and FULL OUTER JOIN.",
        "What are window functions in SQL? Give an example using RANK or ROW_NUMBER.",
        "What is the difference between WHERE and HAVING in a SQL query?",
        "How do you optimize a slow-running SQL query on a large table?",
        # Visualization & Communication
        "What data visualization tools have you used? How do you decide which chart type to use?",
        "How do you present complex data insights to non-technical stakeholders?",
        "Describe how you have built a dashboard. Who were the end users and what KPIs did you track?",
        "What makes a data visualization misleading? Give an example and explain how to fix it.",
        "How do you tell a compelling story with data? Walk me through your approach.",
        # Business & Strategy
        "Explain a complex analysis project you completed covering the problem, approach, and business impact.",
        "How do you translate a vague business question into a specific analytical problem?",
        "Describe a time your analysis led to a significant business decision. What was the outcome?",
        "How do you prioritize multiple analytical requests when all stakeholders say theirs is urgent?",
        "What is customer lifetime value and how would you calculate it from raw transaction data?",
        # Data Engineering & Infrastructure
        "What is the difference between OLAP and OLTP systems? When do you use a data warehouse vs a data lake?",
        "What is ETL? Describe a pipeline you have built or maintained.",
        "What is your experience with big data tools like Spark, Hive, or Redshift?",
        "How do you schedule and monitor automated data pipelines? What happens when one fails?",
        "Explain the concept of data partitioning and why it matters for query performance.",
        # Advanced Analytics
        "What is cohort analysis? Describe a situation where you would use it.",
        "How would you approach building a customer churn prediction model end to end?",
        "What is time series analysis? Describe techniques you have used for forecasting.",
        "How do you measure the success of a data science or analytics project?",
        "Explain the concept of funnel analysis. How would you identify and fix drop-off points?",
        # Soft Skills & Career
        "Describe a time your analysis was wrong. How did you discover the error and what did you do?",
        "How do you handle situations where stakeholders disagree with your findings?",
        "How do you stay current with new developments in data analytics and data science?",
        "What is the most important skill for a data analyst — technical or communication? Justify your answer.",
        "Where do you see yourself in 5 years in the data field?",
    ],

    # ─────────────────────────────────────────────────────────────────────
    "Marketing Executive": [
        # Background & Strategy
        "Tell me about your marketing background. What campaigns are you most proud of and what results did you achieve?",
        "How do you develop a go-to-market strategy for a new product? Walk me through your process.",
        "Describe how you have aligned marketing goals with overall business objectives.",
        "What is your experience with brand positioning? How did you differentiate a product in a crowded market?",
        "How do you build a marketing strategy from scratch with a limited budget?",
        # Channels
        "Explain the difference between inbound and outbound marketing. Which do you prefer and why?",
        "Describe your experience with digital marketing channels including SEO, SEM, social, email, and content.",
        "What is your experience running paid advertising campaigns on Google Ads or Meta Ads? How do you optimize spend?",
        "How do you approach content marketing strategy? How do you decide what to create and in what format?",
        "What is your experience with influencer marketing? How do you select the right influencers?",
        "How have you used email marketing to nurture leads and drive conversions?",
        "Describe your approach to SEO — both on-page and off-page. What results have you achieved?",
        "What is your experience with video marketing? How do you measure its effectiveness?",
        "How do you manage and grow a brand's social media presence across multiple platforms?",
        "What is affiliate marketing and have you managed an affiliate program?",
        # Analytics & ROI
        "How do you measure the ROI of a marketing campaign? What KPIs do you track and why?",
        "Explain the concept of customer lifetime value and how it guides your marketing spend decisions.",
        "What is customer acquisition cost? How do you reduce it without sacrificing quality?",
        "Describe a data-driven marketing decision you made. What data did you use and what was the outcome?",
        "How do you use attribution modeling to understand which channels drive conversions?",
        # Audience & Personas
        "How do you create a buyer persona? Walk me through the process step by step.",
        "How do you segment your audience for a marketing campaign? What criteria do you use?",
        "How do you use customer data and feedback to improve your marketing strategy?",
        "Describe your experience with market research — what methods do you use to understand your audience?",
        "How do you personalize marketing messages at scale?",
        # Campaigns & Execution
        "Tell me about a campaign that failed. What went wrong and what did you learn?",
        "Describe your most successful campaign end to end — brief, execution, results, and learnings.",
        "How do you manage multiple marketing campaigns simultaneously without losing quality?",
        "How do you brief and manage a creative team or external agency?",
        "What is your process for writing a creative brief?",
        # Tools & Automation
        "Describe your experience with marketing automation tools like HubSpot, Marketo, or Mailchimp.",
        "What CRM have you used and how have you leveraged it to improve marketing outcomes?",
        "How do you use Google Analytics or GA4 to track and improve campaign performance?",
        "What is your experience with A/B testing in marketing? Give a specific example.",
        "How do you use marketing dashboards to monitor performance and report to leadership?",
        # Brand & PR
        "How would you handle a PR crisis on social media? Walk me through your step-by-step response.",
        "How do you build and protect brand consistency across all marketing touchpoints?",
        "What is your experience with event marketing or trade shows? How do you measure ROI?",
        "How do you approach partnership and co-marketing with other brands?",
        "Describe a situation where you had to rebrand or reposition a product. What was your process?",
        # Trends & Innovation
        "How do you stay current with marketing trends and platform algorithm changes?",
        "How have you incorporated AI or automation into your marketing workflow?",
        "What emerging marketing channel do you think is most underutilized right now and why?",
        "How has the shift to privacy-first marketing affected your strategy?",
        "What is your experience with community-led growth marketing?",
        # Soft Skills & Career
        "Describe a time you had to convince leadership to approve a bold marketing idea. What happened?",
        "How do you handle feedback or criticism on a campaign from senior stakeholders?",
        "Describe how you have developed and mentored junior marketers on your team.",
        "How do you balance creativity with data and analytics in your marketing decisions?",
        "Where do you see yourself in 5 years in the marketing field?",
    ],

    # ─────────────────────────────────────────────────────────────────────
    "HR Manager": [
        # Philosophy & Background
        "Tell me about yourself and your HR experience. What is your philosophy on talent management?",
        "How do you align HR strategy with overall business strategy? Give a specific example.",
        "Describe the most complex HR challenge you have faced and how you resolved it.",
        "What does a healthy workplace culture look like to you and how have you built one?",
        "How do you measure the business impact of HR initiatives?",
        # Recruitment
        "Describe your experience with the full recruitment lifecycle from job posting to onboarding.",
        "How do you write a compelling job description that attracts top candidates?",
        "What sourcing strategies do you use to find passive candidates?",
        "How do you reduce unconscious bias in the hiring process?",
        "Describe how you have built a talent pipeline for hard-to-fill roles.",
        "What interview techniques do you use to predict on-the-job performance?",
        "How do you evaluate culture fit without compromising diversity?",
        "How do you manage a high-volume recruitment drive such as hiring 50 people in 3 months?",
        "What metrics do you track to measure the effectiveness of your recruitment process?",
        "How do you negotiate offers with candidates to ensure acceptance without overpaying?",
        # Employee Relations
        "How do you handle a conflict between two employees? Walk me through your process.",
        "Describe a situation where you had to manage a grievance or formal complaint. What steps did you take?",
        "How do you handle a situation where a top performer is violating company policy?",
        "How do you support an employee who is struggling with performance but is not yet on a PIP?",
        "Describe how you have managed a redundancy or restructuring process fairly and sensitively.",
        # Performance Management
        "What is your approach to performance management? How do you handle underperforming employees?",
        "How do you design and implement a performance review process that is fair and motivating?",
        "What is your experience with OKRs or KPIs at an individual and team level?",
        "How do you give difficult feedback to a senior employee or manager?",
        "Describe a performance improvement plan you have created and managed. What was the outcome?",
        # Diversity, Equity & Inclusion
        "How do you ensure diversity and inclusion in the workplace? Give specific initiatives you have led.",
        "How do you measure the success of a D&I program?",
        "Describe a time you had to challenge a biased hiring or promotion decision.",
        "How do you create psychological safety for underrepresented groups in the workplace?",
        "What is your approach to pay equity analysis?",
        # HRIS, Compliance & Data
        "Describe your experience with HRIS systems. Which platforms have you used and what did you automate?",
        "How do you stay updated with labor laws and compliance requirements?",
        "What is your experience with people analytics? How have you used HR data to drive decisions?",
        "Describe a compliance or legal challenge you navigated. How did you handle it?",
        "How do you manage employee data privacy and GDPR or local data protection compliance?",
        # Retention & Engagement
        "How do you calculate and reduce employee attrition? What retention strategies have worked?",
        "How do you conduct and act on employee engagement surveys?",
        "What is your approach to designing competitive compensation and benefits packages?",
        "Describe how you have built or improved an employee recognition program.",
        "How do you support employee wellbeing including mental health in the workplace?",
        # Onboarding & Development
        "What is your approach to designing an effective onboarding program for new employees?",
        "How do you identify high-potential employees and develop them for leadership?",
        "Describe your experience with learning and development programs. How do you measure ROI?",
        "What is your approach to succession planning?",
        "How do you build a strong employer brand to attract top talent in a competitive market?",
        # Soft Skills & Career
        "How do you manage HR during periods of rapid company growth or M&A activity?",
        "Describe how you have influenced senior leadership to adopt a people-first initiative.",
        "How do you handle burnout within the HR team itself?",
        "What HR trend do you think will have the biggest impact on organizations in the next 3 years?",
        "Where do you see yourself in 5 years in the HR field?",
    ],

    # ─────────────────────────────────────────────────────────────────────
    "Project Manager": [
        # Background & Methodology
        "Tell me about yourself. What is your project management experience and what methodologies do you follow?",
        "Explain the difference between Agile, Scrum, Kanban, and Waterfall. When do you use each?",
        "What certifications do you hold such as PMP, PRINCE2, or CSM? How have they helped your career?",
        "How do you decide which project management methodology to use for a new project?",
        "What does a successful project look like to you beyond delivery on time and on budget?",
        # Planning & Scope
        "Describe the largest and most complex project you have managed. Scope, team size, budget, and outcome.",
        "How do you build a project plan from scratch? What are the first steps you take?",
        "How do you break down a large project into manageable milestones and deliverables?",
        "What is a Work Breakdown Structure and how do you use it?",
        "How do you estimate project timelines and effort accurately when requirements are unclear?",
        "How do you manage scope creep? Give a specific example where you pushed back on stakeholders.",
        "What is your change control process? How do you evaluate and approve scope changes?",
        "How do you manage project dependencies across multiple teams?",
        "How do you prioritize tasks and manage competing deadlines across multiple projects?",
        "Describe how you have handled a project with shifting or unclear requirements.",
        # Risk & Issue Management
        "How do you identify, assess, and mitigate project risks? Describe your risk management process.",
        "Describe a major risk that materialized on a project. How did you respond?",
        "What is your approach to issue management? How do you track and resolve issues quickly?",
        "How do you build contingency into a project plan without padding it unnecessarily?",
        "How do you handle a situation where a critical resource suddenly becomes unavailable?",
        # Stakeholder Management
        "How do you manage stakeholders with conflicting priorities or interests?",
        "Describe how you communicate project status to executive stakeholders. What does your report include?",
        "How do you build trust and credibility with a new team and new stakeholders at the start of a project?",
        "Describe a time you had to deliver bad news to a senior stakeholder. How did you approach it?",
        "How do you manage a stakeholder who is disengaged but whose sign-off is critical?",
        # Team & Leadership
        "How do you motivate and manage a cross-functional team with different reporting lines?",
        "How do you handle conflict between team members on a project?",
        "Describe a time you had to lead a team through a very stressful or high-pressure period.",
        "How do you run effective project meetings? What is your approach to stand-ups, retrospectives, and reviews?",
        "How do you onboard a new team member mid-project without disrupting momentum?",
        # Tools & Reporting
        "What project management tools do you use such as Jira, Asana, MS Project, or Monday? How do you use them?",
        "How do you build and maintain a project dashboard? What metrics do you show leadership?",
        "What is earned value management? Have you used it to track project performance?",
        "How do you document lessons learned and ensure they are applied to future projects?",
        "Describe your approach to project closure. What steps do you always include?",
        # Delivery & Recovery
        "How do you handle a project that is behind schedule or over budget? Walk me through your recovery plan.",
        "Describe a project that failed or was cancelled. What were the root causes and what did you learn?",
        "How do you ensure quality in project deliverables without slowing down delivery speed?",
        "What is your approach to phased delivery and minimum viable product releases?",
        "How do you manage vendor or third-party dependencies in a project?",
        # Agile Deep Dive
        "How do you run an effective sprint planning session? What does good look like?",
        "What is your experience as a Scrum Master or facilitating Agile ceremonies?",
        "How do you measure and improve team velocity over time?",
        "Describe how you have transitioned a team from Waterfall to Agile. What were the challenges?",
        "How do you handle technical debt in an Agile project without derailing the sprint?",
        # Soft Skills & Career
        "What is the hardest part of project management for you personally and how do you address it?",
        "How do you influence without authority especially when leading people who do not report to you?",
        "What do you think separates a good project manager from a great one?",
        "How do you keep yourself organized and avoid burnout when managing multiple complex projects?",
        "Where do you see yourself in 5 years in the project management field?",
    ],

    # ─────────────────────────────────────────────────────────────────────
    "Sales Executive": [
        # Background & Mindset
        "Tell me about yourself. What is your sales background and what industries have you sold into?",
        "What drew you to sales as a career and what keeps you motivated in it?",
        "How do you define sales success beyond hitting your quota?",
        "Describe your proudest sales achievement. What made it special?",
        "What is your sales philosophy in one or two sentences?",
        # Process & Methodology
        "Describe your full sales process from prospecting to closing. What methodology do you follow?",
        "How do you research and qualify a new prospect before the first call?",
        "What does your discovery call look like? What questions do you always ask?",
        "How do you tailor your pitch to different buyer personas within the same company?",
        "Describe how you build a business case or ROI model for a prospect.",
        "How do you handle a multi-stakeholder enterprise deal with multiple decision-makers?",
        "What is your approach to writing a compelling sales proposal or RFP response?",
        "How do you create urgency in a deal without being pushy?",
        "Describe your negotiation strategy when a deal is close to closing but stalled on price.",
        "How do you get a deal across the line in the last week of a quarter?",
        # Objection Handling
        "How do you handle a prospect who says your price is too high? Role-play your response.",
        "How do you handle the objection that the prospect already has a vendor for this?",
        "What do you do when a prospect goes silent after a great demo?",
        "How do you handle the objection that there is no budget right now?",
        "Describe the toughest objection you have ever faced and how you overcame it.",
        # Pipeline & CRM
        "What is your experience with CRM tools like Salesforce or HubSpot? How do you use them?",
        "How do you maintain pipeline hygiene and ensure your forecast is accurate?",
        "What metrics do you track weekly to manage your own performance?",
        "How do you prioritize which opportunities to focus on when your pipeline is full?",
        "Describe how you build and manage your prospecting cadence across calls, emails, and LinkedIn.",
        # Deal Stories
        "Tell me about your biggest deal — deal size, cycle length, strategy, and how you closed it.",
        "Describe a deal you lost. What went wrong and what would you do differently?",
        "Tell me about a deal that looked dead but you resurrected it. What did you do?",
        "Describe a time you sold to a skeptical or hostile buyer. How did you turn them around?",
        "Tell me about a deal where you beat a stronger, more established competitor. How?",
        # Account Management & Growth
        "How do you approach upselling and cross-selling to existing customers?",
        "How do you build and maintain long-term client relationships beyond the initial sale?",
        "Describe your quarterly business review process with key accounts.",
        "How do you handle an unhappy customer who is at risk of churning?",
        "Describe a time you turned a dissatisfied customer into a loyal advocate.",
        # Discipline & Habits
        "How do you consistently meet or exceed your sales quota? Describe your daily and weekly routine.",
        "How do you stay motivated during a tough quarter where nothing is closing?",
        "How do you handle rejection and keep a positive mindset in sales?",
        "What does your prospecting routine look like? How many touches do you make per day?",
        "How do you manage your time between new business development and existing account management?",
        # Industry & Market
        "How do you stay current with trends in your industry and use that in your sales conversations?",
        "How do you position your product against the competition? What is your competitive intelligence process?",
        "What is your experience selling in a specific vertical such as SaaS, financial services, or healthcare?",
        "How do you sell in a downturn or when your prospects are cutting budgets?",
        "What is your experience with channel sales or selling through partners?",
        # Soft Skills & Career
        "Describe a time you coached or mentored a junior sales rep. What approach did you take?",
        "How do you handle it when your manager disagrees with your sales strategy on a deal?",
        "What feedback have you received about your sales style and how have you acted on it?",
        "Where do you want to be in 3 years — individual contributor or sales management? Why?",
        "What do you think separates a top 10 percent salesperson from an average one?",
    ],
}

TOTAL_QUESTIONS = 10

# ── Role → AIML prefix ────────────────────────────────────────────────────
ROLE_PREFIX = {
    "Software Engineer":   "SE",
    "Data Analyst":        "DA",
    "Marketing Executive": "MK",
    "HR Manager":          "HR",
    "Project Manager":     "PM",
    "Sales Executive":     "SL",
}


def new_session(sid: str, role: str):
    """Create a session with a randomly drawn unique set of 10 questions."""
    pool     = QUESTION_BANK.get(role, [])
    selected = random.sample(pool, min(TOTAL_QUESTIONS, len(pool)))
    sessions[sid] = {
        "role":        role,
        "q_num":       1,
        "questions":   selected,
        "answers":     [],
        "total_score": 0,
        "started_at":  datetime.now().isoformat(),
        "completed":   False,
    }


def get_session(sid: str):
    return sessions.get(sid)


# ── API Routes ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(BASE, "index.html")


@app.route("/api/start", methods=["POST"])
def start_interview():
    data = request.json
    sid  = data.get("session_id", "default")
    role = data.get("role", "Software Engineer")
    new_session(sid, role)

    sess = get_session(sid)
    q1   = sess["questions"][0]

    return jsonify({
        "status":     "started",
        "role":       role,
        "q_number":   1,
        "total":      TOTAL_QUESTIONS,
        "question":   q1,
        "session_id": sid,
    })


@app.route("/api/answer", methods=["POST"])
def submit_answer():
    data   = request.json
    sid    = data.get("session_id", "default")
    answer = data.get("answer", "").strip()
    sess   = get_session(sid)

    if not sess:
        return jsonify({"error": "Session not found"}), 404

    q_num         = sess["q_num"]
    role          = sess["role"]
    question_text = sess["questions"][q_num - 1]
    rubric_q_num  = _get_rubric_index(role, question_text)

    scored = score_answer(role, rubric_q_num, answer)

    sess["answers"].append({
        "q_number":       q_num,
        "question":       question_text,
        "answer":         answer,
        "score":          scored["score"],
        "max_score":      scored["max_score"],
        "feedback":       scored["feedback"],
        "keywords_found": scored["keywords_found"],
    })
    sess["total_score"] += scored["score"]

    if q_num >= TOTAL_QUESTIONS:
        sess["completed"] = True
        return jsonify({
            "status":      "completed",
            "score":       scored["score"],
            "max_score":   scored["max_score"],
            "feedback":    scored["feedback"],
            "keywords":    scored["keywords_found"],
            "final_score": sess["total_score"],
            "max_total":   TOTAL_QUESTIONS * 10,
            "report":      _build_report(sess),
        })

    sess["q_num"] = q_num + 1
    next_q = sess["questions"][q_num]

    return jsonify({
        "status":    "next",
        "q_number":  q_num + 1,
        "total":     TOTAL_QUESTIONS,
        "question":  next_q,
        "score":     scored["score"],
        "max_score": scored["max_score"],
        "feedback":  scored["feedback"],
        "keywords":  scored["keywords_found"],
    })


@app.route("/api/report/<sid>", methods=["GET"])
def get_report(sid):
    sess = get_session(sid)
    if not sess:
        return jsonify({"error": "Session not found"}), 404
    return jsonify(_build_report(sess))


@app.route("/api/roles", methods=["GET"])
def get_roles():
    return jsonify({"roles": list(ROLE_PREFIX.keys())})


# ── Helpers ───────────────────────────────────────────────────────────────

def _get_rubric_index(role: str, question_text: str) -> int:
    """
    Map question text back to its 1-based bank index (capped at 10)
    so the correct scoring rubric applies regardless of shuffle order.
    """
    bank = QUESTION_BANK.get(role, [])
    try:
        idx = bank.index(question_text)
        return min(idx + 1, 10)
    except ValueError:
        return 1


def _build_report(sess: dict) -> dict:
    answers   = sess["answers"]
    total     = sess["total_score"]
    max_total = TOTAL_QUESTIONS * 10
    pct       = round((total / max_total) * 100)

    if pct >= 80:   verdict, color = "STRONGLY RECOMMENDED", "green"
    elif pct >= 60: verdict, color = "RECOMMENDED",          "amber"
    elif pct >= 40: verdict, color = "NEEDS REVIEW",         "orange"
    else:           verdict, color = "NOT RECOMMENDED",      "red"

    strengths = [a for a in answers if a["score"] >= 8]
    improve   = [a for a in answers if a["score"] <= 4]

    return {
        "session_id":    sess.get("session_id", "N/A"),
        "role":          sess["role"],
        "total_score":   total,
        "max_total":     max_total,
        "percentage":    pct,
        "verdict":       verdict,
        "verdict_color": color,
        "started_at":    sess["started_at"],
        "answers":       answers,
        "strengths":     [f"Q{a['q_number']}: {a['question'][:60]}..." for a in strengths],
        "improvements":  [f"Q{a['q_number']}: {a['question'][:60]}..." for a in improve],
        "avg_score":     round(total / len(answers), 1) if answers else 0,
    }


# ── Entry ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("""
  ╔══════════════════════════════════════════════════════╗
  ║   🎯  HR Interview Screener — Python + AIML          ║
  ║   Server: http://localhost:7000                      ║
  ║   300 questions total — 50 per role                  ║
  ║   10 randomly selected per session                   ║
  ║   Press Ctrl+C to stop                               ║
  ╚══════════════════════════════════════════════════════╝
""")
    app.run(host="0.0.0.0", port=7000, debug=False)
