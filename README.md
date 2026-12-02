# SRMIST Kattankulathur Admissions & Counseling Chatbot (EduAssist AI)

An intelligent, interactive AI counselor chatbot application tailored specifically for **SRM Institute of Science and Technology (SRMIST), Kattankulathur (KTR) Main Campus, Chennai**.

Provides instant, authentic details in **Indian Rupees (₹ INR)** regarding:
- **Courses & Programs**: B.Tech (Core CSE, AI/ML, Data Science, Cyber Security, Cloud Computing, IT, ECE, EEE, Mechanical, Aerospace, Biotech, Civil), M.Tech, MBA, MBBS, BBA, BCA, MCA.
- **Tuition & Living Costs**: Annual tuition fees, 4-year expenditure, AC/Non-AC hostels (3-sharing, 2-sharing, Deluxe single), mess meal plans, and one-time caution deposits.
- **Entrance Examinations**:
  - **SRMJEEE (UG)**: Complete breakdown of 125 MCQs, 150 minutes duration, Phase 1/2/3 schedules, and **ZERO NEGATIVE MARKING**.
  - **JEE Main Route**: Direct acceptance, counseling procedure, and percentile-based fee waivers.
  - **SRMJEEM & CAT**: MBA admissions and cutoffs.
  - **NEET UG**: MBBS and BDS admissions via MCC counselling.
- **Scholarships & Fee Waivers**: Founder's 100% Scholarship (Rank 1–100 or JEE Main 95+ percentile), Merit Scholarships (75%, 50%, 25%, 10% concessions).
- **Placements & Cutoffs**: Expected closing ranks, ₹1.02 Cr peak packages, top recruiters.

---

## 🚀 Quick Start (Windows)

### 1. Launch the Server
Double click on `run.bat` or run in terminal:
```bash
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Open in Browser
Open your browser at:
👉 **[http://localhost:8000](http://localhost:8000)**

---

## 🌟 Key Features

1. **Dual-Mode AI Architecture**:
   - **Zero-Config Factual Local Engine**: Fast deterministic NLP and search that works 100% offline with zero API keys required.
   - **Google Gemini Generative Counselor**: Optional integration with Gemini 2.5/1.5 Flash via the in-app Settings modal for human-like conversational reasoning.
2. **Interactive Fee Calculator**:
   - Select any course, room accommodation type (Non-AC/AC), and scholarship tier to calculate 1st-year grand total and subsequent annual expenses in ₹ (INR).
3. **SRMJEEE vs JEE Main Tracker**:
   - Side-by-side comparison matrix and countdown/phase tracker.
4. **Courses & Cutoff Catalog**:
   - Filterable table with instant search and one-click "Ask Bot" triggers.
5. **Voice Recognition**:
   - Built-in speech-to-text for hands-free voice inquiries.
6. **Dark & Light Modes**:
   - Tailored SRM sapphire and golden amber aesthetics.

---

## 📁 Project Structure

```
edubot-admission-counselor/
├── backend/
│   ├── app.py                # FastAPI endpoints & static file serving
│   ├── knowledge_engine.py   # Intent parsing, search & fee calculation
│   ├── gemini_service.py     # Gemini Flash integration with RAG prompt grounding
│   └── data/
│       └── admissions_data.json # Grounded factual database
├── frontend/
│   ├── index.html            # Web user interface
│   ├── styles.css            # Responsive glassmorphic styles
│   └── app.js                # Chat logic, modals, calculator, voice search
├── requirements.txt          # Python dependencies
├── run.bat                   # 1-click startup script
└── test_backend.py           # Automated unit & integration tests
```

---

## 🛠️ Customization

To add or update courses, tuition fees, or admission deadlines, edit `backend/data/admissions_data.json` directly or use the `POST /api/knowledge/add` API endpoint.
