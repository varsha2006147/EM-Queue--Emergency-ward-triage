import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically add 'Page X of Y' footers and top headers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Suppress headers/footers on cover/title page if desired, but here we keep subtle footer on all pages
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        
        # Top Header (Only pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 11 * inch - 36, "EM-Queue | Reverse-Engineered Technical Documentation")
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(54, 11 * inch - 42, 8.5 * inch - 54, 11 * inch - 42)

        # Bottom Footer
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 54, 36, page_text)
        self.drawString(54, 36, "CONFIDENTIAL & PROPRIETARY — FOR INTERNAL SYSTEM REVIEW")
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 48, 8.5 * inch - 54, 48)

        self.restoreState()

def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    PRIMARY = colors.HexColor("#0f172a")    # Slate 900
    SECONDARY = colors.HexColor("#0d9488")  # Teal 600
    ACCENT = colors.HexColor("#2563eb")     # Blue 600
    DARK_TEXT = colors.HexColor("#1e293b")  # Slate 800
    MUTED = colors.HexColor("#64748b")      # Slate 500
    BG_LIGHT = colors.HexColor("#f8fafc")   # Slate 50
    CODE_BG = colors.HexColor("#f1f5f9")    # Slate 100
    BORDER_COLOR = colors.HexColor("#cbd5e1") # Slate 300

    # Custom Typography Styles
    styles.add(ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY,
        spaceAfter=8
    ))
    
    styles.add(ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceAfter=20
    ))

    styles.add(ParagraphStyle(
        'SectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'SubSectionHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=SECONDARY,
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=DARK_TEXT,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        'BulletItem',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=DARK_TEXT,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=4
    ))

    styles.add(ParagraphStyle(
        'CodeBlock',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#0f172a"),
        backColor=CODE_BG,
        borderColor=BORDER_COLOR,
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=6,
        spaceAfter=8,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=0
    ))

    styles.add(ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=DARK_TEXT
    ))

    styles.add(ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=PRIMARY
    ))

    story = []

    def p(text, style_name='BodyDark'):
        return Paragraph(text, styles[style_name])

    def code(text):
        escaped = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br/>').replace(' ', '&nbsp;')
        return Paragraph(escaped, styles['CodeBlock'])

    # --- TITLE / COVER BLOCK ---
    story.append(p("Reverse-Engineered Technical Documentation", 'DocTitle'))
    story.append(p("EM-Queue: Emergency Ward Triage Simulator & Operational Dashboard", 'DocSubTitle'))
    story.append(HRFlowable(width="100%", thickness=2, color=SECONDARY, spaceAfter=15))

    # --- SECTION 1: PROJECT OVERVIEW ---
    story.append(p("1. Project Overview", 'SectionHeader'))
    story.append(p("<b>What is this application?</b><br/><b>EM-Queue</b> is an Emergency Ward Triage and Workflow Simulation System. It combines a discrete-event simulation engine written in Python with an interactive web dashboard and REST API to model, monitor, and manage emergency room patient queues, clinical resource utilization (doctors and beds), patient acuity triaging, and real-time decision-making metrics."))
    story.append(p("<b>What problem does it solve?</b><br/>Emergency departments suffer from queue bottlenecks, unpredictable patient arrival spikes, and resource misallocation. EM-Queue addresses this by:"))
    story.append(p("• <b>Dynamic Priority Queueing with Aging:</b> Replaces naive FIFO queues with a composite priority formula based on Emergency Severity Index (ESI 1–5) and wait-time aging.", 'BulletItem'))
    story.append(p("• <b>Resource Allocation Simulation:</b> Models doctor and bed availability, tracking real-time occupancy, doctor utilization rates, and wait-time metrics.", 'BulletItem'))
    story.append(p("• <b>Workflow Optimization:</b> Enables triage nurses and administrators to simulate room flow, manually/automatically assign patients, and test operational scenarios under load.", 'BulletItem'))
    story.append(p("<b>What type of application is it?</b><br/>It is a dual-tier system comprising a Python discrete-event simulation backend powered by FastAPI/Uvicorn and a multi-page HTML5/JS frontend built with Vanilla JavaScript, Glassmorphism CSS, and Chart.js analytics."))
    story.append(p("<b>High-Level Operation:</b> Patients enter the system via manual or batch arrival; a binary heap priority queue orders them dynamically; the simulation clock ticks forward, advancing care, discharging recovered patients, and pairing top-queue patients with available doctors and beds."))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 2: TECH STACK ---
    story.append(p("2. Tech Stack", 'SectionHeader'))
    
    tech_data = [
        [p("Category", 'TableHeader'), p("Technology", 'TableHeader'), p("Purpose in System", 'TableHeader')],
        [p("Backend Language", 'TableCellBold'), p("Python 3.x", 'TableCell'), p("Core simulation engine, priority queue algorithms, REST API.", 'TableCell')],
        [p("API Framework", 'TableCellBold'), p("FastAPI", 'TableCell'), p("Asynchronous REST API framework serving backend endpoints.", 'TableCell')],
        [p("ASGI Server", 'TableCellBold'), p("Uvicorn", 'TableCell'), p("ASGI web server for running the FastAPI application.", 'TableCell')],
        [p("Data Validation", 'TableCellBold'), p("Pydantic", 'TableCell'), p("Payload schema validation (PatientIn, TickIn, SimPayload, etc.).", 'TableCell')],
        [p("Python Modules", 'TableCellBold'), p("heapq, dataclasses, asyncio, random", 'TableCell'), p("Binary heap priority queue, data models, Poisson distribution generator.", 'TableCell')],
        [p("Frontend Core", 'TableCellBold'), p("HTML5, JavaScript (ES6+), CSS3", 'TableCell'), p("Modular UI logic, asynchronous polling, custom design system.", 'TableCell')],
        [p("Analytics", 'TableCellBold'), p("Chart.js (CDN)", 'TableCell'), p("Interactive line, bar, and doughnut charts on reports.html.", 'TableCell')],
        [p("Styling", 'TableCellBold'), p("Vanilla Glassmorphism CSS", 'TableCell'), p("46KB custom CSS tokens, CSS variables, dark/light theme themes.", 'TableCell')],
        [p("Secondary UI", 'TableCellBold'), p("React JSX (src/pages)", 'TableCell'), p("Draft React components (Patients.jsx, Queue.jsx, Resources.jsx).", 'TableCell')],
        [p("Configuration", 'TableCellBold'), p("requirements.txt, package-lock.json", 'TableCell'), p("Python & Node dependency specifications.", 'TableCell')]
    ]
    t_tech = Table(tech_data, colWidths=[1.3*inch, 1.7*inch, 4.0*inch])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_tech)

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=12, spaceAfter=10))

    # --- SECTION 3: PROJECT STRUCTURE ---
    story.append(p("3. Project Structure", 'SectionHeader'))
    story.append(p("The codebase has a nested directory layout. The active application resides in <code>EM-Queue--Emergency-ward-triage/EM-Queue--Emergency-ward-triage/</code>:"))
    
    struct_code = """EM-Queue--Emergency-ward-triage/
├── requirements.txt                   # Dependencies: fastapi, uvicorn, pydantic
├── assets/                            # Static SVG graphics & background demo HTML
├── src/                               # Backend Engine & React Prototypes
│   ├── models.py                      # Data models: Patient, Doctor, Bed, Event
│   ├── store.py                       # In-memory Store state container
│   ├── priority_queue.py              # PatientPriorityQueue binary heap & aging
│   ├── scheduler.py                   # Alternative scheduler & wait-time metrics
│   ├── simulator.py                   # Discrete-event engine (tick, assign, discharge)
│   ├── simulator_cli.py               # Command-line interface simulation runner
│   ├── api.py                         # FastAPI web routes and alias endpoints
│   └── pages/                         # React JSX components (Patients, Queue, Resources)
└── web/                               # Primary Web Application (HTML/JS/CSS)
    ├── config.js                      # Centralized API configuration (API_BASE)
    ├── app.js                         # Global UI logic & Emergency header pulse
    ├── dashboard.html & dashboard.js   # Live Operational Command Center
    ├── patients.html & patients.js     # Patient Log & Triage Admission Form
    ├── queue.html & queue.js           # Emergency Queue Stream & Manual Dispatch
    ├── resources.html & resources.js   # Doctor Roster & Bed Grid Management
    ├── reports.html & reports.js       # Analytics Reports & Chart.js Visualizations
    ├── onboarding.html & onboarding.js # Multi-step Hospital Setup Wizard
    ├── settings.html & settings.js     # Settings Manager & Simulation Reset
    ├── help.html & test_plan.html      # Operating Manual & Interactive QA Overlay
    └── styles.css                     # Glassmorphism Design System (46 KB)"""
    story.append(code(struct_code))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 4: ARCHITECTURE ---
    story.append(p("4. Architecture", 'SectionHeader'))
    story.append(p("<b>System Architecture & Data Flow:</b>"))
    story.append(p("1. <b>Frontend Polling Architecture:</b> HTML pages utilize dedicated JS objects (e.g., <code>dashboard</code>, <code>patientsLog</code>) that poll backend REST endpoints every 2000–5000ms using asynchronous <code>fetch</code>."))
    story.append(p("2. <b>Dynamic Priority Heap with Aging:</b> The heap stores entries formatted as <code>(-priority, arrived_at, patient_id)</code>. Priority is re-calculated dynamically during <code>rebuild()</code>:"))
    story.append(code("Priority = SeverityWeight(severity) + 0.5 * max(0, current_time - arrived_at)"))
    story.append(p("3. <b>Simulation Clock Cycle:</b> Calling <code>tick(minutes)</code> advances <code>current_time</code>, decrements <code>treatment_remaining</code> for active patients, discharges finished care cases, updates aging scores, and automatically pairs top-priority queued patients with free doctors and beds."))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 5: EXISTING FEATURES ---
    story.append(p("5. Existing Features", 'SectionHeader'))
    
    features = [
        ("1. ESI Triage & Admission", "Admits patients with severity levels 1–5. Auto-computes treatment duration (severity 5 = 15m, severity 1 = 31m). Features a One-Tap Quick Emergency button for Level 1 resuscitation."),
        ("2. Priority Queue & Aging", "Orders patients dynamically using binary min-heap logic. Aging coefficient adds 0.5 priority points per minute waited to eliminate low-acuity starvation."),
        ("3. Resource Allocation", "Tracks Doctor busy states and Bed occupancy. Auto-assigns free resources and supports dynamic API creation of new doctors and beds."),
        ("4. Simulation Engine", "Advances time in discrete minute ticks, handles patient treatment countdowns, discharges, metric accumulation, and auto-dispatch."),
        ("5. Activity Audit Ticker", "Logs timestamped events (ARRIVAL, ASSIGNED, DISCHARGED) rendered live in the dashboard and reports event table."),
        ("6. Analytics Dashboard", "Integrates Chart.js to render 4 live charts (Queue Trend, Wait Time, Doctor Utilization, Bed Occupancy) with light/dark theme switching."),
        ("7. Emergency Heartbeat Monitor", "Polls the queue every 2s. If any Level 1 critical patient is waiting, triggers a glowing pulse-red header banner."),
        ("8. Poisson Arrival Simulator", "Generates realistic non-stationary arrival spikes over configurable durations using Poisson distribution math."),
        ("9. Hospital Setup Wizard", "3-step onboarding wizard for configuring hospital profiles, doctor rosters, and bed category distributions."),
        ("10. Simulation Reset & Seed", "Supports populating the database with N random demo patients or completely resetting state back to default 4 docs / 6 beds."),
        ("11. CLI Execution Tool", "Standalone terminal runner script (simulator_cli.py) for command-line simulation execution and debugging.")
    ]
    for title, desc in features:
        story.append(p(f"<b>{title}:</b> {desc}", 'BulletItem'))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 6: SCREENS / PAGES ---
    story.append(p("6. Screens & Pages", 'SectionHeader'))
    
    screens_data = [
        [p("Page / Screen", 'TableHeader'), p("Purpose", 'TableHeader'), p("Key Controls / APIs", 'TableHeader')],
        [p("index.html", 'TableCellBold'), p("Landing Page & Portal", 'TableCell'), p("Hero CTAs, Feature Cards, Quick Action Pills.", 'TableCell')],
        [p("dashboard.html", 'TableCellBold'), p("Operational Command Center", 'TableCell'), p("KPI Cards, Queue List, Doctor/Bed Grid, Ticker.<br/>APIs: GET /api/queue, /api/resources, /api/events, POST /api/tick", 'TableCell')],
        [p("patients.html", 'TableCellBold'), p("Patient Log & Triage Entry", 'TableCell'), p("Admission Form, Severity Selector, Search, Quick Emergency.<br/>APIs: GET /patients, POST /patients, DELETE /patients/{id}", 'TableCell')],
        [p("queue.html", 'TableCellBold'), p("Queue Stream & Dispatch", 'TableCell'), p("Priority Queue Stream, Card Assign/Discharge buttons.<br/>APIs: GET /queue, POST /assign, POST /discharge/{id}", 'TableCell')],
        [p("resources.html", 'TableCellBold'), p("Doctor & Bed Management", 'TableCell'), p("Doctor Roster, Bed Tile Grid, Filter Tabs, Add Modals.<br/>APIs: GET /api/resources, POST /api/resources/doctor, /bed", 'TableCell')],
        [p("reports.html", 'TableCellBold'), p("Analytics & Event Logs", 'TableCell'), p("4 Chart.js Canvases, Light/Dark Toggle, Time Range Buttons.<br/>APIs: GET /api/events, GET /api/resources", 'TableCell')],
        [p("onboarding.html", 'TableCellBold'), p("Hospital Setup Wizard", 'TableCell'), p("3-Step Stepper (Profile, Roster, Bed allocation).", 'TableCell')],
        [p("settings.html", 'TableCellBold'), p("Configuration & Reset", 'TableCell'), p("Hospital Name, Aging Toggle, Simulation Reset Modal.<br/>APIs: POST /api/reset", 'TableCell')],
        [p("help.html", 'TableCellBold'), p("Operating Manual & Triage Guide", 'TableCell'), p("ESI Level 1-5 reference guide, operating accordions.", 'TableCell')],
        [p("test_plan.html", 'TableCellBold'), p("QA Navigation Overlay", 'TableCell'), p("Interactive Pin Markers mapped to test_plan.json routes.", 'TableCell')]
    ]
    t_screens = Table(screens_data, colWidths=[1.2*inch, 2.3*inch, 3.5*inch])
    t_screens.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_screens)

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 7: COMPONENTS & MODULES ---
    story.append(p("7. Components & Modules", 'SectionHeader'))
    story.append(p("<b>Backend Python Modules:</b>"))
    story.append(p("• <code>models.py</code>: Defines <code>Patient</code>, <code>Doctor</code>, <code>Bed</code>, and <code>Event</code> dataclasses.", 'BulletItem'))
    story.append(p("• <code>store.py</code>: In-memory <code>Store</code> class handling dictionary/list storage and ID generation.", 'BulletItem'))
    story.append(p("• <code>priority_queue.py</code>: Min-heap implementation with dynamic priority rebuild.", 'BulletItem'))
    story.append(p("• <code>simulator.py</code>: Core <code>Simulator</code> engine handling ticks, resource matching, and snapshot generation.", 'BulletItem'))
    story.append(p("• <code>api.py</code>: FastAPI router serving global simulator instance <code>GLOBAL_SIM</code>.", 'BulletItem'))
    story.append(p("• <code>simulator_cli.py</code>: Terminal executable runner.", 'BulletItem'))

    story.append(p("<b>Frontend JavaScript Modules:</b>"))
    story.append(p("• <code>config.js</code>: Central API configuration (<code>API_BASE: 'http://10.42.8.6:8000'</code>).", 'BulletItem'))
    story.append(p("• <code>app.js</code>: Navigation highlights and global emergency polling.", 'BulletItem'))
    story.append(p("• <code>dashboard.js</code>: Main dashboard controller, metric calculation, and polling.", 'BulletItem'))
    story.append(p("• <code>patients.js</code>: Patient log rendering, search filtering, and CRUD operations.", 'BulletItem'))
    story.append(p("• <code>queue.js</code>: Queue card renderer and dispatch handler.", 'BulletItem'))
    story.append(p("• <code>resources.js</code>: Roster rendering and modal submission.", 'BulletItem'))
    story.append(p("• <code>reports.js</code>: Chart.js visualization manager and theme switcher.", 'BulletItem'))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 8: BACKEND & APIS ---
    story.append(p("8. Backend & API Endpoints", 'SectionHeader'))
    
    api_data = [
        [p("Method", 'TableHeader'), p("Endpoint Path", 'TableHeader'), p("Request Body", 'TableHeader'), p("Description & Function", 'TableHeader')],
        [p("POST", 'TableCellBold'), p("/api/patient", 'TableCell'), p("PatientIn", 'TableCell'), p("Admits new patient to GLOBAL_SIM & queue.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/patients", 'TableCell'), p("PatientIn", 'TableCell'), p("Integration alias for /api/patient.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/patients/quick", 'TableCell'), p("None", 'TableCell'), p("Instantly admits Level 1 Emergency patient.", 'TableCell')],
        [p("GET", 'TableCellBold'), p("/api/patients", 'TableCell'), p("None", 'TableCell'), p("Returns JSON array of all patients in store.", 'TableCell')],
        [p("DELETE", 'TableCellBold'), p("/patients/{id}", 'TableCell'), p("None", 'TableCell'), p("Deletes patient record by ID.", 'TableCell')],
        [p("GET", 'TableCellBold'), p("/api/queue", 'TableCell'), p("None", 'TableCell'), p("Returns priority-ordered queue snapshot.", 'TableCell')],
        [p("GET", 'TableCellBold'), p("/api/resources", 'TableCell'), p("None", 'TableCell'), p("Returns doctors, beds, and KPI metrics.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/assign_next", 'TableCell'), p("None", 'TableCell'), p("Pairs top queue patient with free doc & bed.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/discharge/{id}", 'TableCell'), p("None", 'TableCell'), p("Discharges patient and frees resources.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/tick", 'TableCell'), p("TickIn", 'TableCell'), p("Advances simulation time by N minutes.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/seed", 'TableCell'), p("Query (?n=5)", 'TableCell'), p("Seeds store with N random patients.", 'TableCell')],
        [p("GET", 'TableCellBold'), p("/api/events", 'TableCell'), p("None", 'TableCell'), p("Returns audit log of system events.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/simulate", 'TableCell'), p("SimPayload", 'TableCell'), p("Runs isolated Poisson arrival batch simulation.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/reset", 'TableCell'), p("None", 'TableCell'), p("Resets simulator back to 4 docs & 6 beds.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/resources/doctor", 'TableCell'), p("DoctorIn", 'TableCell'), p("Adds a new doctor to the active simulator.", 'TableCell')],
        [p("POST", 'TableCellBold'), p("/api/resources/bed", 'TableCell'), p("BedIn", 'TableCell'), p("Adds a new bed to the active simulator.", 'TableCell')]
    ]
    t_api = Table(api_data, colWidths=[0.8*inch, 1.7*inch, 1.2*inch, 3.3*inch])
    t_api.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_api)

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 9: DATABASE ---
    story.append(p("9. Database & Entity Models", 'SectionHeader'))
    story.append(p("The application utilizes an in-memory data store ([store.py](file:///Users/varshatm/EM-Queue--Emergency-ward-triage/EM-Queue--Emergency-ward-triage/src/store.py)) containing 4 dataclasses:"))
    story.append(p("1. <b>Patient:</b> <code>id</code> (int), <code>name</code> (str), <code>severity</code> (int 1-5), <code>arrived_at</code> (int), <code>status</code> (QUEUED|IN_TREATMENT|DISCHARGED), <code>treatment_remaining</code> (int).", 'BulletItem'))
    story.append(p("2. <b>Doctor:</b> <code>id</code> (int), <code>name</code> (str), <code>busy</code> (bool), <code>current_patient_id</code> (Optional[int]).", 'BulletItem'))
    story.append(p("3. <b>Bed:</b> <code>id</code> (int), <code>occupied</code> (bool), <code>current_patient_id</code> (Optional[int]).", 'BulletItem'))
    story.append(p("4. <b>Event:</b> <code>timestamp</code> (int), <code>event_type</code> (str), <code>patient_id</code> (int), <code>details</code> (str).", 'BulletItem'))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 10: USER FLOW ---
    story.append(p("10. Complete User Flow", 'SectionHeader'))
    story.append(p("1. <b>Onboarding / Config:</b> User visits index.html or onboarding.html to configure hospital profile and initial resources."))
    story.append(p("2. <b>Monitoring Command Center:</b> User opens dashboard.html, viewing live KPIs updated via 2-second background polling."))
    story.append(p("3. <b>Triage & Admission:</b> User admits patients on patients.html or clicks Quick Emergency for Level 1 critical care, triggering the glowing header banner."))
    story.append(p("4. <b>Queue & Dispatch:</b> User reviews queue.html, manually forcing patient assignments or triggering auto-dispatch."))
    story.append(p("5. <b>Simulation Progression:</b> User clicks +1m/+5m tick buttons on dashboard header, driving care progress, discharges, aging, and auto-pairing."))
    story.append(p("6. <b>Analytics Review:</b> User opens reports.html to inspect Chart.js wait-time and utilization graphs."))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 11: CURRENT STATE ---
    story.append(p("11. Current State of the Project", 'SectionHeader'))
    story.append(p("<b>Fully Implemented:</b> Complete Python simulation engine, dynamic priority heap with aging, FastAPI endpoints, responsive HTML/JS web interface, Chart.js reporting, Poisson batch runner, and CLI simulator tool."))
    story.append(p("<b>Incomplete / Mocked Features:</b> PDF/CSV export buttons in reports.js (show placeholder alerts); Aging toggle in settings.js (saved to localStorage but doesn't modify backend aging_coef); React JSX templates in src/pages (missing custom hooks in src/hooks)."))
    story.append(p("<b>Unused / Dead Code:</b> Duplicate root src/ vs inner directory structure; 0-byte orphan file <code>scheduler.ppy</code>; hardcoded API URL in config.js (<code>10.42.8.6:8000</code>)."))

    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceBefore=10, spaceAfter=10))

    # --- SECTION 12: DEVELOPER ONBOARDING ---
    story.append(p("12. Developer Onboarding & Execution", 'SectionHeader'))
    story.append(p("<b>How to Run the Application:</b>"))
    
    run_code = """# 1. Navigate to main inner project directory
cd EM-Queue--Emergency-ward-triage/EM-Queue--Emergency-ward-triage

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch FastAPI backend server
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000

# 4. Run CLI simulator (Optional)
python -m src.simulator_cli

# 5. Open Web UI
Update web/config.js to API_BASE: 'http://localhost:8000' and open web/dashboard.html in browser."""
    story.append(code(run_code))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF at: {filename}")

if __name__ == "__main__":
    out_pdf = sys.argv[1] if len(sys.argv) > 1 else "EM_Queue_Reverse_Engineered_Documentation.pdf"
    build_pdf(out_pdf)
