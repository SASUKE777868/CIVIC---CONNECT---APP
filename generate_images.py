import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

img_dir = "d:/CIVICAPP/report_images"
os.makedirs(img_dir, exist_ok=True)

# ----------------------------------------------------
# 1. FIG 1: Survey Grievance Distribution (High Quality Pie & Bar)
# ----------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=300)
categories = [
    'Road Potholes\n& Broken Roads',
    'Garbage Stagnation\n& Dumpsters',
    'Drainage Overflow\n& Open Sewage',
    'Streetlight Failures\n& Dark Spots',
    'Water Supply\nLeakages/Shortage'
]
percentages = [38.3, 26.7, 15.8, 12.5, 6.7]
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

bars = ax.barh(categories[::-1], percentages[::-1], color=colors[::-1], height=0.6, edgecolor='black', linewidth=1)
ax.set_xlabel('Percentage of Survey Respondents (%)', fontsize=11, fontweight='bold', fontfamily='DejaVu Sans')
ax.set_title('Field Survey: Distribution of Civic Grievances (N = 120)', fontsize=12, fontweight='bold', pad=12)
ax.set_xlim(0, 48)

for bar in bars:
    w = bar.get_width()
    ax.text(w + 1.0, bar.get_y() + bar.get_height()/2, f"{w:.1f}%", va='center', ha='left', fontsize=10, fontweight='bold')

ax.grid(axis='x', linestyle='--', alpha=0.5)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(img_dir, "fig1_survey_distribution.png"), dpi=300)
plt.close(fig)

# ----------------------------------------------------
# 2. FIG 2: System Architecture Diagram (High Res Schematic)
# ----------------------------------------------------
w, h = 1800, 1100
img2 = Image.new('RGB', (w, h), color='#FFFFFF')
draw = ImageDraw.Draw(img2)

# Helper box drawer
def draw_card(draw, x, y, cw, ch, title, items, fill_c='#F8F9FA', border_c='#000000', badge=None):
    draw.rectangle([x, y, x + cw, y + ch], fill=fill_c, outline=border_c, width=3)
    # Header bar
    draw.rectangle([x, y, x + cw, y + 45], fill='#E9ECEF', outline=border_c, width=2)
    draw.text((x + 15, y + 12), title, fill='#000000')
    if badge:
        draw.rectangle([x + cw - 140, y + 8, x + cw - 10, y + 36], fill='#D1E7DD', outline='#0F5132', width=1)
        draw.text((x + cw - 130, y + 14), badge, fill='#0F5132')
    
    cur_y = y + 60
    for it in items:
        draw.text((x + 18, cur_y), f"• {it}", fill='#212529')
        cur_y += 30

# Outer container
draw.rectangle([20, 20, w - 20, h - 20], outline='#000000', width=3)
draw.text((w//2 - 250, 40), "CIVICCONNECT: END-TO-END SYSTEM ARCHITECTURE", fill='#000000')

# Layer 1: Citizen Mobile App
draw_card(draw, 50, 110, 500, 360, "1. CITIZEN CLIENT LAYER (Flutter / Dart)", [
    "Trilingual Native UI (English / Telugu / Hindi)",
    "Camera Capture & EXIF GPS Geotag Engine",
    "Offline Draft Caching (SharedPreferences / SQLite)",
    "Civic Facilities Locator (Public Toilets, Bins)",
    "AI Civic Assistant Chatbot (FAQ & Rules)",
    "Digital Municipal E-Ticket Generation"
], fill_c='#E7F1FF', badge="Mobile Client")

# Layer 2: AI Cognitive Engine
draw_card(draw, 630, 110, 540, 360, "2. COGNITIVE AI LAYER (Google Gemini 1.5)", [
    "Multimodal Image Inspection & Defect Verification",
    "Automated Category Classification (Roads/Waste/Water)",
    "Quantitative Urgency & Hazard Scoring (1 - 10)",
    "Resolution SLA Estimation (24h - 72h)",
    "Citizen Phrasing Enhancement into Formal Petition",
    "Frivolous / Duplicate Grievance Filtering"
], fill_c='#FFF3CD', badge="Gemini Vision")

# Layer 3: Cloud Infrastructure
draw_card(draw, 1250, 110, 500, 360, "3. CLOUD BACKEND (Google Cloud / Firebase)", [
    "Cloud Firestore Distributed NoSQL Database",
    "Firebase Authentication (OTP Phone SMS & Email)",
    "Cloud Storage (High-Res Evidence Photos)",
    "Firebase Cloud Messaging (FCM Instant Alerts)",
    "Real-Time Snapshot Sync Listeners",
    "Zero-Egress Serverless Auto-Scaling"
], fill_c='#F8D7DA', badge="Cloud DB")

# Layer 4: Admin Portal
draw_card(draw, 50, 540, 820, 480, "4. MUNICIPAL AUTHORITY COMMAND CENTER (React 19 + TypeScript + Vite)", [
    "Real-Time KPI Dashboard: Received, In-Progress, Resolved, SLA Breaches",
    "5-Tier Role-Based Access Control (Commissioner, Zonal, EE, Ward, Field)",
    "Dedicated Departmental Queues (Road Works, Sanitation, Electrical, Drainage)",
    "Interactive Jurisdiction GIS Map with Ward Geofencing",
    "Mandatory Evidence-Based Resolution Gate (Before & After Photo Verification)",
    "Official Resolution Certificate & Work Order Dispatch"
], fill_c='#D1E7DD', badge="Admin Portal")

# Layer 5: Public Portal
draw_card(draw, 930, 540, 820, 480, "5. PUBLIC TRANSPARENT TRACKING PORTAL (Zero-Login Public Web)", [
    "Instant Web Tracking via Query Parameter: /track?ticket=MUNI-XX-TKT-XXXX",
    "Tamper-Evident Chronological Status Timeline (Submitted to Resolved)",
    "Side-by-Side Visual Proof: Citizen 'Before' vs Authority 'After' Photo",
    "Assigned Ward, Officer Name & Escalation Hierarchy Visibility",
    "Citizen Satisfaction Rating & Feedback Confirmation Mechanism",
    "Complete Transparency for Right to Information (RTI) Compliance"
], fill_c='#E2D9F3', badge="Public Web")

# Connecting lines
draw.line([(550, 250), (630, 250)], fill='#000000', width=4)
draw.polygon([(630, 250), (615, 240), (615, 260)], fill='#000000')

draw.line([(1170, 250), (1250, 250)], fill='#000000', width=4)
draw.polygon([(1250, 250), (1235, 240), (1235, 260)], fill='#000000')

draw.line([(1500, 470), (1500, 510), (460, 510), (460, 540)], fill='#000000', width=4)
draw.polygon([(460, 540), (450, 525), (470, 525)], fill='#000000')

draw.line([(1500, 470), (1500, 510), (1340, 510), (1340, 540)], fill='#000000', width=4)
draw.polygon([(1340, 540), (1330, 525), (1350, 525)], fill='#000000')

img2.save(os.path.join(img_dir, "fig2_system_architecture.png"))

# ----------------------------------------------------
# 3. FIG 3: 5-Tier Municipal Administrative Hierarchy
# ----------------------------------------------------
w3, h3 = 1600, 950
img3 = Image.new('RGB', (w3, h3), color='#FFFFFF')
draw3 = ImageDraw.Draw(img3)

draw3.rectangle([20, 20, w3 - 20, h3 - 20], outline='#000000', width=3)
draw3.text((w3//2 - 270, 40), "5-TIER MUNICIPAL ADMINISTRATIVE HIERARCHY", fill='#000000')

tiers = [
    ("TIER 1: MUNICIPAL COMMISSIONER (IAS) / WORSHIPFUL MAYOR", "City-Wide Oversight | Inter-Departmental Strategy | SLA Monitoring & Policy Enforcement", "#cfe2ff"),
    ("TIER 2: ZONAL COMMISSIONER (STATE CIVIL SERVICE)", "Zonal Jurisdiction (Zones 1 to 6) | Resource Mobilization | Inter-Ward Dispute Resolution", "#d1e7dd"),
    ("TIER 3: EXECUTIVE ENGINEER / DEPARTMENT SUPERINTENDENT", "Departmental Command (Engineering / Health / Electrical) | Contractor Sanctions & Equipment", "#fff3cd"),
    ("TIER 4: WARD ADMINISTRATIVE OFFICER / SANITARY INSPECTOR", "Ward Headquarters (Wards 14, 28, 42, etc.) | Ground Inspection & Field Squad Allocation", "#f8d7da"),
    ("TIER 5: FIELD CREW / LINEMAN / ROAD MAINTENANCE SQUAD", "On-Site Physical Execution | Repairs & Rectification | Captures Mandatory 'After' Photo Proof", "#e2d9f3")
]

cur_y = 100
for i, (title, desc, fill_c) in enumerate(tiers):
    bw = 1400 - (i * 80)
    bx = (w3 - bw) // 2
    draw3.rectangle([bx, cur_y, bx + bw, cur_y + 110], fill=fill_c, outline='#000000', width=3)
    draw3.text((bx + 30, cur_y + 25), title, fill='#000000')
    draw3.text((bx + 30, cur_y + 65), desc, fill='#333333')
    
    # Arrow
    if i < 4:
        mid_x = w3 // 2
        draw3.line([(mid_x, cur_y + 110), (mid_x, cur_y + 145)], fill='#000000', width=4)
        draw3.polygon([(mid_x, cur_y + 145), (mid_x - 10, cur_y + 130), (mid_x + 10, cur_y + 130)], fill='#000000')
    
    cur_y += 150

img3.save(os.path.join(img_dir, "fig3_municipal_hierarchy.png"))

# ----------------------------------------------------
# 4. FIG 4: Grievance Lifecycle State Machine Flowchart
# ----------------------------------------------------
w4, h4 = 1700, 750
img4 = Image.new('RGB', (w4, h4), color='#FFFFFF')
draw4 = ImageDraw.Draw(img4)

draw4.rectangle([20, 20, w4 - 20, h4 - 20], outline='#000000', width=3)
draw4.text((w4//2 - 250, 40), "GRIEVANCE TICKET LIFECYCLE & STATE MACHINE", fill='#000000')

states = [
    ("1. SUBMITTED", "Citizen logs photo & GPS\nE-Ticket generated", 60, 220),
    ("2. UNDER REVIEW", "Gemini AI validates defect\nCalculates SLA & Urgency", 380, 220),
    ("3. ASSIGNED", "Supervisor routes to Ward\nField officer alerted", 700, 220),
    ("4. IN PROGRESS", "Field crew dispatched\nOn-site repair active", 1020, 220),
    ("5. RESOLVED", "Evidence Gate verified\nAfter-photo uploaded", 1340, 220),
]

for title, sub, x, y in states:
    draw4.rectangle([x, y, x + 260, y + 160], fill='#E7F1FF', outline='#000000', width=3)
    draw4.rectangle([x, y, x + 260, y + 50], fill='#0D6EFD', outline='#000000', width=2)
    draw4.text((x + 20, y + 15), title, fill='#FFFFFF')
    draw4.text((x + 15, y + 70), sub, fill='#212529')

# Connect linear states
for i in range(4):
    sx = states[i][2] + 260
    ex = states[i+1][2]
    my = 300
    draw4.line([(sx, my), (ex, my)], fill='#000000', width=4)
    draw4.polygon([(ex, my), (ex - 15, my - 10), (ex - 15, my + 10)], fill='#000000')

# State 6: REJECTED (Branch from Under Review)
draw4.rectangle([380, 480, 640, 640], fill='#F8D7DA', outline='#842029', width=3)
draw4.rectangle([380, 480, 640, 530], fill='#DC3545', outline='#842029', width=2)
draw4.text((430, 495), "6. REJECTED", fill='#FFFFFF')
draw4.text((395, 550), "Invalid photo / duplicate\nAudit reason recorded", fill='#842029')

draw4.line([(510, 380), (510, 480)], fill='#DC3545', width=3)
draw4.polygon([(510, 480), (500, 465), (520, 465)], fill='#DC3545')

# State 7: CLOSED (From Resolved)
draw4.rectangle([1340, 480, 1600, 640], fill='#D1E7DD', outline='#0F5132', width=3)
draw4.rectangle([1340, 480, 1600, 530], fill='#198754', outline='#0F5132', width=2)
draw4.text((1400, 495), "7. CLOSED", fill='#FFFFFF')
draw4.text((1355, 550), "Citizen rate & feedback\nTicket formally archived", fill='#0F5132')

draw4.line([(1470, 380), (1470, 480)], fill='#198754', width=3)
draw4.polygon([(1470, 480), (1460, 465), (1480, 465)], fill='#198754')

img4.save(os.path.join(img_dir, "fig4_ticket_lifecycle.png"))

# ----------------------------------------------------
# 5. FIG 5: Performance Impact Comparison (Pre vs Post)
# ----------------------------------------------------
fig5, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.5, 3.8), dpi=300)

# Chart 1: Time Comparison (Hours)
metrics_time = ['Lodging Time\n(Hours)', 'Resolution Time\n(Days)']
pre_time = [72, 18.4] # 3 days (72 hrs) to lodge, 18.4 days to resolve
post_time = [0.016, 3.2] # 1 min (0.016 hr) to lodge, 3.2 days to resolve

x_pos = np.arange(len(metrics_time))
width = 0.35

rects1 = ax1.bar(x_pos - width/2, pre_time, width, label='Conventional System', color='#dc3545', edgecolor='black')
rects2 = ax1.bar(x_pos + width/2, post_time, width, label='CivicConnect Platform', color='#198754', edgecolor='black')

ax1.set_ylabel('Duration / Delay', fontsize=10, fontweight='bold')
ax1.set_title('Turnaround Time Reduction', fontsize=11, fontweight='bold')
ax1.set_xticks(x_pos)
ax1.set_xticklabels(metrics_time, fontsize=9.5, fontweight='bold')
ax1.legend(fontsize=9)
ax1.grid(axis='y', linestyle='--', alpha=0.5)

# Chart 2: Accuracy & Satisfaction (%)
metrics_perc = ['Triage Accuracy\n(%)', 'Citizen Satisfaction\n(%)']
pre_perc = [61, 22]
post_perc = [94.2, 88]

x_pos2 = np.arange(len(metrics_perc))
rects3 = ax2.bar(x_pos2 - width/2, pre_perc, width, label='Conventional System', color='#dc3545', edgecolor='black')
rects4 = ax2.bar(x_pos2 + width/2, post_perc, width, label='CivicConnect Platform', color='#0d6efd', edgecolor='black')

ax2.set_ylabel('Percentage (%)', fontsize=10, fontweight='bold')
ax2.set_title('Quality & Satisfaction Boost', fontsize=11, fontweight='bold')
ax2.set_xticks(x_pos2)
ax2.set_xticklabels(metrics_perc, fontsize=9.5, fontweight='bold')
ax2.set_ylim(0, 110)
ax2.legend(fontsize=9)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

for r in rects3 + rects4:
    h_val = r.get_height()
    ax2.text(r.get_x() + r.get_width()/2., h_val + 2, f'{h_val:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
fig5.savefig(os.path.join(img_dir, "fig5_performance_impact.png"), dpi=300)
plt.close(fig5)

# ----------------------------------------------------
# 6. FIG 6: Evidence-Based Resolution Gate Flowchart
# ----------------------------------------------------
w6, h6 = 1500, 750
img6 = Image.new('RGB', (w6, h6), color='#FFFFFF')
draw6 = ImageDraw.Draw(img6)

draw6.rectangle([20, 20, w6 - 20, h6 - 20], outline='#000000', width=3)
draw6.text((w6//2 - 270, 40), "EVIDENCE-BASED RESOLUTION GATE MECHANISM", fill='#000000')

draw_card(draw6, 60, 120, 380, 240, "STAGE 1: FIELD WORK DONE", [
    "Field crew completes physical repair",
    "Pothole filled or trash cleared",
    "Staff opens CivicConnect Admin"
], fill_c='#E7F1FF', badge="Physical Work")

draw_card(draw6, 520, 120, 460, 240, "STAGE 2: VALIDATION GATE", [
    "System checks: Has 'After' photo uploaded?",
    "If NO: Status transition BLOCKED",
    "If YES: Officer inputs resolution notes"
], fill_c='#FFF3CD', badge="Security Gate")

draw_card(draw6, 1060, 120, 380, 240, "STAGE 3: VERIFIED CLOSURE", [
    "Photo uploaded to Firebase Storage",
    "Public Ticket timeline updated",
    "Citizen sent push & SMS alert"
], fill_c='#D1E7DD', badge="Verified")

# Connecting arrows
draw6.line([(440, 240), (520, 240)], fill='#000000', width=4)
draw6.polygon([(520, 240), (505, 230), (505, 250)], fill='#000000')

draw6.line([(980, 240), (1060, 240)], fill='#000000', width=4)
draw6.polygon([(1060, 240), (1045, 230), (1045, 250)], fill='#000000')

# Warning box at bottom
draw6.rectangle([60, 440, 1440, 660], fill='#F8D7DA', outline='#842029', width=3)
draw6.text((100, 470), "ANTI-FRAUD COMPLIANCE ENFORCEMENT:", fill='#842029')
draw6.text((100, 520), "• Eliminates 'Ghost Closures' where corrupt or negligent supervisors mark petitions resolved without visiting the site.", fill='#000000')
draw6.text((100, 560), "• Both 'Before' and 'After' high-resolution photographs are displayed publicly side-by-side on the public tracker.", fill='#000000')
draw6.text((100, 600), "• Complete audit log tracks officer UID, timestamp, and IP address for Right to Information (RTI) compliance.", fill='#000000')

img6.save(os.path.join(img_dir, "fig6_resolution_gate.png"))
print("All 6 figures successfully generated in report_images!")
