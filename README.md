# NeuroExplorer — Professional ADHD Assessment Platform

An interactive web application designed for children aged 8–12 to assess cognitive performance across four key domains: **Memory**, **Attention Focus**, **Visual Perception**, and **Logic & Reasoning**.

Built with **HTML5, CSS3, JavaScript, Python (Flask & SQLite), and Java**.

---

## 🌟 Features & Screenshots Coverage

| PDF Page & Figure | Page Name | Features Implemented | Route |
|---|---|---|---|
| **Fig 6.1** | Registration Page | Coral/red banner card, input fields (Full Name, Age, Email, Password with live strength indicator, Parent Contact, Grade Level, School Name), terms checkboxes, "Create Account" button | `/register` |
| **Fig 6.2** | Login Screen | Emerald green banner card, Email/Password login, "Remember me for 30 days", educator notice box, free account registration link | `/login` |
| **Fig 6.3** | Profile Dashboard | User profile info, 4 KPI stats cards (4 Completed, 78% Avg Score, 87% Top Score, 0 Pending), badges, Learning Journey progress chart, Personalized Recommendations, Recent Activity | `/profile` |
| **Fig 6.4** | Cognitive Assessment Dashboard | 4-step workflow banner, 4 test cards (Memory Challenge, Attention Focus, Visual Perception, Logic & Reasoning), stats & action buttons | `/dashboard` |
| **Fig 6.5 (Left)** | Memory Challenge | 5:00 countdown timer, Watch Phase vs. Remember Phase, 4x4 interactive tile grid, adaptive sequence flashing and player recall | `/test/memory` |
| **Fig 6.5 (Right)**| Attention Focus Test | 3:47 timer, 3 focus rounds, live KPI HUD (Targets Hit, Distractions, Accuracy %, Avg Speed), dynamic disc target spawning canvas | `/test/attention` |
| **Fig 6.6** | Visual Perception Test | 5:49 timer, 20 visual pattern completion puzzles, question counter, shape selection choices | `/test/perception` |
| **Fig 6.7** | Logic & Reasoning Test | 7:48 timer, 18 number sequence challenges, missing number cards, multiple choice options | `/test/logic` |
| **Fig 6.8** | Professional ADHD Assessment Report | Clinical report frame, Assessment Information table, 6 charts (Individual Assessment Scores Bar Chart, Cognitive Profile Radar, 87% Overall Gauge, Score Distribution Donut Chart, Performance vs. Expected Bar Chart, Score Progression Chart), Strengths & Areas for Improvement summary, Print/PDF export | `/report` |

---

## 🛠️ Technology Stack

- **Frontend**: 
  - HTML5 (Semantic templates with Jinja2 inheritance)
  - CSS3 (Responsive grid/flexbox layouts, custom themes matching screenshots, animations)
  - JavaScript (Interactive game engines for 4 cognitive tests, Chart.js visualizations, timers, HUD metrics)
- **Backend**:
  - Python (Flask web server & REST API)
  - SQLite (User profiles, test attempts, clinical scores database)
- **Java**:
  - `java/AssessmentScorer.java`: Standalone psychometric evaluation and cognitive classification algorithm for ADHD domain scoring.

---

## 🚀 How to Run

### 1. Start the Python Flask Server
```powershell
python app.py
```
Open your browser at: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

Default demo credentials:
- **Email**: `rutujwagh@gmail.com`
- **Password**: `password123`

### 2. Run the Java Psychometric Scorer (Optional)
```powershell
javac java/AssessmentScorer.java
java -cp java com.neuroexplorer.AssessmentScorer 12 22 25 22
```

### 3. Run Automated Tests
```powershell
python test_app.py
```
