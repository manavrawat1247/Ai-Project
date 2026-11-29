import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

# Common palette
ESPRESSO = RGBColor(26, 14, 10)
PRIMARY = RGBColor(109, 76, 65)
ACCENT = RGBColor(198, 106, 0)
CREAM = RGBColor(245, 240, 230)
WHITE = RGBColor(255, 255, 255)
CHARCOAL = RGBColor(45, 41, 38)

SLIDES_DATA = [
    {
        "title": "BACKBENCHERS CAFÉ",
        "subtitle": "Modern Digital Experience & Local AI Architecture\nStudent Project Presentation",
        "bullets": [
            "“Coffee for people who were never interested in sitting in the front row.”",
            "An end-to-end fullstack platform: Motion-driven frontend, lightweight Python backend, and privacy-first local 1B LLM chatbot.",
            "Complete with real-time customer ordering, allergen safety guards, and a secret analytics admin portal."
        ]
    },
    {
        "title": "TEAM CREDITS & ROLES",
        "subtitle": "Project Contributors & Key Responsibilities",
        "bullets": [
            "Anubhav Jain — Project Lead & Architecture (Presentation & Documentation)",
            "Yugank Sharma — UI/UX & Brand Visual Design (Front-end Engineer)",
            "Manav Rawat — Website Development & Deployment (DevOps & Back-end Engineer)",
            "Shriman Nautiyal — AI Integration & Documentation (LLM Pipeline & Failure Logs)",
            "Shivam Rawat — QA & Performance Tester (Stress-testing & Failure Diagnosis)",
            "Tushar Singh Bisht — Backend Development (FastAPI/Python Core Engineer)"
        ]
    },
    {
        "title": "WHY LOCAL GEMMA? (API COSTS & ACCESSIBILITY)",
        "subtitle": "Solving the Cloud AI Problem for Sustainable Student & Small-Business Projects",
        "bullets": [
            "Cloud API Costs are Prohibitive: Commercial LLM APIs (OpenAI, Anthropic, Gemini Cloud) charge per token. A café chatbot receiving thousands of daily menu queries would incur recurring monthly bills that kill student project feasibility.",
            "100% Free & Local: Running Google Gemma locally via Ollama costs $0.00 in API fees and runs completely offline with no network dependency or API keys.",
            "Complete Data Privacy: Customer queries and order conversations never leave the café's local network.",
            "Zero Cloud Latency Spikes or Rate Limits: Reliable instant responses even if the café's internet connection drops."
        ]
    },
    {
        "title": "THE 1-BILLION PARAMETER ADVANTAGE",
        "subtitle": "Why Gemma 3 1B is the Perfect Fit for Universal Hardware",
        "bullets": [
            "Lightweight Footprint: At only ~806 MB, Gemma 3 1B fits easily on standard student laptops, older MacBooks, and basic Windows PCs without requiring dedicated GPUs.",
            "High-Parameter Models are Overkill: Running 7B, 14B, or 70B models consumes 8GB–30GB of VRAM and causes significant lag/fan noise on average student devices.",
            "Scoped Purpose: A café bot only needs to handle menu queries, prices, hours, and orders. A 1B model performs this task with sub-second response times.",
            "Energy Efficient: Minimal battery drain and CPU utilization compared to large models."
        ]
    },
    {
        "title": "AI CHATBOT ARCHITECTURE & GUARDRAILS",
        "subtitle": "Guarding Against Hallucinations & Critical Safety Hazards",
        "bullets": [
            "Strict Task Scoping: Grounded exclusively in the Backbenchers menu, pricing, seating, and campus hours.",
            "Off-Topic Rejection (cafe-guard): Automatically refuses non-café queries (e.g. 'What is the differentiation of x^2?' or coding questions) to keep the bot focused.",
            "Deterministic Allergen Safety Guard: 1B models often hallucinate that allergens are 'safe'. We built a hardcoded safety layer that intercepts allergy queries and returns verified ingredients with a barista confirmation warning.",
            "Multi-Turn Context: Retains customer dialogue history for natural back-and-forth ordering conversations."
        ]
    },
    {
        "title": "FULL TECH STACK OVERVIEW",
        "subtitle": "Modern, Modular, Zero-Bloat Architecture",
        "bullets": [
            "Frontend: Semantic HTML5, Tailwind CSS, GSAP ScrollTrigger, Lenis Smooth Scroll, Chart.js.",
            "Backend: Lightweight Python HTTP/FastAPI server with REST endpoints and asynchronous processing.",
            "Data & Persistence: Zero-overhead JSONL data stores (orders.jsonl & feedback.jsonl) with live streaming to the admin view.",
            "AI Inference Engine: Local Ollama runner powering Google Gemma 3 1B with optional HuggingFace Transformers fallback.",
            "Testing & CI/CD: Automated PyTest suite (100% passing) covering health checks, ordering, and feedback APIs."
        ]
    },
    {
        "title": "THE CAFÉ WEBSITE FEATURES (CS-1)",
        "subtitle": "Editorial Motion Meets High-Conversion Web Design",
        "bullets": [
            "Cinematic Intro: 2.4s 'Attendance? Optional.' chalkboard animation setting the irreverent brand voice.",
            "Interactive Hero: Specialty latte visual with continuous steam animation and mouse-driven parallax depth.",
            "Interactive Coffee Break: Clickable cup that visually drains over 4 sips with humorous student prompts.",
            "Editorial Menu: 9 student-themed items (Backbencher Latte, Proxy Espresso, Bunk Cold Brew) with photo zoom.",
            "Pinned Bean-to-Cup Scroll: Full-bleed GSAP sequence transitioning from slow-roasted beans to the backbench.",
            "Interactive Seat Picker: Choose your campus vibe (Window Seat, Back Corner, Big Table, Coffee Bar)."
        ]
    },
    {
        "title": "CUSTOMER ORDERING & CART SYSTEM",
        "subtitle": "Frictionless Mobile-First Ordering Without Third-Party Aggregators",
        "bullets": [
            "Interactive Slide-Out Tray: Add items seamlessly from the menu with real-time quantity adjustments and subtotal tally.",
            "Seat-Linked Ordering: Orders automatically pair with the customer's selected café seat (e.g. 'Back Corner').",
            "Live REST API Connection: 'CHECKOUT' dispatches a POST /orders request to the Python backend.",
            "Real-Time Confirmation: Generates unique order IDs (e.g., #BB-A487B2) with estimated preparation countdowns.",
            "Persistent Audit Log: Orders immediately append to orders.jsonl and appear live on the Admin Portal."
        ]
    },
    {
        "title": "SECRET ADMIN PORTAL & DASHBOARD (CS-3)",
        "subtitle": "Business Intelligence & Live Café Analytics (Login: Manav / Manav)",
        "bullets": [
            "Secure Access Gate: Discreet 🔒 Staff link in the footer authenticated with username and password 'Manav'.",
            "Real-Time KPI Strip: Tracks Total Revenue (₹140k+), Coffees Sold, Total Units, Order Count, and Avg Ticket Size.",
            "Interactive Chart Suite: Top-selling items bar chart, daily revenue distribution, and weekday vs. weekend share.",
            "Busiest Periods Breakdown: Highlights peak order hours (38% during 8–11 AM Pre-Lecture rush).",
            "Live Order Stream: View incoming customer orders in real-time as they are placed from the frontend."
        ]
    },
    {
        "title": "DATA INSIGHTS & INVESTOR PITCH",
        "subtitle": "Actionable Intelligence & Expansion Strategy",
        "bullets": [
            "Insight 1: Backbencher Latte is our #1 bestseller (146+ units, ₹32k+ revenue).",
            "Insight 2: Friday is peak volume day (₹30.8k), while weekdays generate ~77% of total revenue.",
            "Actionable Recommendation: Launch an '8 AM Bunk Combo' (Latte + Croissant for ₹349, saving ₹51) during morning peak to boost food attach rate by ~18%.",
            "1-Slide Investor Pitch: Problem (sterile cafeterias), Solution (brand-led high-margin café), Traction (₹140k run-rate, 448 orders), Model (70%+ gross margin on beverages), Ask (₹25L seed for 2 campus kiosks with 11-mo payback)."
        ]
    }
]

def generate_pptx(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for data in SLIDES_DATA:
        slide = prs.slides.add_slide(blank_layout)
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = CREAM

        # Header Box
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.7), Inches(1.6))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p_title = tf.paragraphs[0]
        p_title.text = data["title"]
        p_title.font.name = "Georgia"
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = ESPRESSO

        p_sub = tf.add_paragraph()
        p_sub.text = data["subtitle"]
        p_sub.font.name = "Arial"
        p_sub.font.size = Pt(14)
        p_sub.font.color.rgb = ACCENT
        p_sub.space_before = Pt(6)

        # Content Box
        content_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(4.7))
        c_tf = content_box.text_frame
        c_tf.word_wrap = True
        c_tf.margin_left = c_tf.margin_top = c_tf.margin_right = c_tf.margin_bottom = 0

        for i, bullet in enumerate(data["bullets"]):
            p = c_tf.add_paragraph() if i > 0 else c_tf.paragraphs[0]
            p.text = "•  " + bullet
            p.font.name = "Arial"
            p.font.size = Pt(15)
            p.font.color.rgb = CHARCOAL
            p.space_after = Pt(14)
            p.line_spacing = 1.25

    prs.save(output_path)
    print(f"PPTX successfully created at: {output_path}")

def generate_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'SlideTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1a0e0a'),
        spaceAfter=4
    )

    sub_style = ParagraphStyle(
        'SlideSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#c66a00'),
        spaceAfter=16
    )

    bullet_style = ParagraphStyle(
        'SlideBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor('#2d2926'),
        spaceAfter=10
    )

    story = []

    for i, data in enumerate(SLIDES_DATA):
        if i > 0:
            story.append(PageBreak())

        # Header block
        story.append(Paragraph(data["title"], title_style))
        story.append(Paragraph(data["subtitle"].replace('\n', ' &bull; '), sub_style))

        # Divider line
        story.append(Spacer(1, 4))
        
        # Bullets
        bullet_flowables = []
        for bullet in data["bullets"]:
            bullet_flowables.append(Paragraph(f"&bull;&nbsp;&nbsp;{bullet}", bullet_style))

        story.extend(bullet_flowables)

    doc.build(story)
    print(f"PDF successfully created at: {output_path}")

if __name__ == '__main__':
    base_dir = '/Users/ayus/Documents/Codex/2026-11-24/thi'
    pptx_path = os.path.join(base_dir, 'Backbenchers_Cafe_Presentation.pptx')
    pdf_path = os.path.join(base_dir, 'Backbenchers_Cafe_Presentation.pdf')
    
    generate_pptx(pptx_path)
    generate_pdf(pdf_path)
