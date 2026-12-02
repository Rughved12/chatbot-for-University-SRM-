import json
import os
import re
from typing import Dict, Any, List, Optional, Tuple

class SRMKnowledgeEngine:
    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            data_path = os.path.join(base_dir, "data", "admissions_data.json")
        self.data_path = data_path
        self.data: Dict[str, Any] = self._load_data()

    def _load_data(self) -> Dict[str, Any]:
        with open(self.data_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_data(self) -> None:
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def add_custom_course(self, course_data: Dict[str, Any]) -> Dict[str, Any]:
        # Generate an id if not present
        if "id" not in course_data:
            course_data["id"] = course_data["name"].lower().replace(" ", "-")
        self.data["courses"].append(course_data)
        self.save_data()
        return course_data

    def get_all_courses(self) -> List[Dict[str, Any]]:
        return self.data.get("courses", [])

    def get_all_exams(self) -> List[Dict[str, Any]]:
        return self.data.get("entrance_exams", [])

    def get_hostel_options(self) -> Dict[str, Any]:
        return self.data.get("hostel_and_living_costs", {})

    def get_scholarships(self) -> List[Dict[str, Any]]:
        return self.data.get("scholarships", [])

    def format_indian_number(self, n: int) -> str:
        s = str(n)
        if len(s) <= 3:
            return s
        last3 = s[-3:]
        rem = s[:-3]
        chunks = []
        while rem:
            chunks.append(rem[-2:])
            rem = rem[:-2]
        chunks.reverse()
        return ",".join(chunks) + "," + last3

    def format_currency(self, amount: int) -> str:
        """Formats numbers in Indian numbering system (Lakhs / Crores with ₹)"""
        formatted_num = self.format_indian_number(int(amount))
        if amount >= 10000000:
            cr = amount / 10000000
            return f"₹{cr:.2f} Cr (₹{formatted_num})"
        elif amount >= 100000:
            lakhs = amount / 100000
            return f"₹{lakhs:.2f} Lakhs (₹{formatted_num})"
        else:
            return f"₹{formatted_num}"

    def find_matching_courses(self, query: str) -> List[Dict[str, Any]]:
        q = query.lower()
        matches = []
        
        # Specific alias checks
        aliases = {
            "cse": ["cse", "computer science"],
            "ai": ["ai & machine learning", "artificial intelligence", "aiml"],
            "data science": ["data science", "ds"],
            "cyber": ["cyber security", "cyber"],
            "cloud": ["cloud computing", "cloud"],
            "it": ["information technology"],
            "ece": ["ece", "electronics and communication"],
            "eee": ["eee", "electrical and electronics"],
            "mech": ["mechanical", "mech"],
            "aero": ["aerospace", "aero"],
            "biotech": ["biotechnology", "biotech"],
            "civil": ["civil"],
            "mba": ["mba", "management"],
            "bba": ["bba"],
            "bca": ["bca"],
            "mca": ["mca"],
            "mbbs": ["mbbs", "medicine", "medical"]
        }

        for course in self.data.get("courses", []):
            name_lower = course["name"].lower()
            dept_lower = course.get("department", "").lower()
            degree_lower = course.get("degree", "").lower()

            matched = False
            if course["id"] in q or name_lower in q:
                matched = True
            else:
                for key, terms in aliases.items():
                    if key in q:
                        for term in terms:
                            if term in name_lower:
                                matched = True
                                break
                    if matched:
                        break

            if not matched:
                words = [w for w in re.findall(r'\b\w+\b', q) if len(w) > 2]
                for word in words:
                    if word in name_lower or word in dept_lower or word in degree_lower:
                        matched = True
                        break

            if matched and course not in matches:
                matches.append(course)

        return matches

    def find_matching_exams(self, query: str) -> List[Dict[str, Any]]:
        q = query.lower()
        matches = []
        for exam in self.data.get("entrance_exams", []):
            name_lower = exam["name"].lower()
            id_lower = exam["id"].lower()
            full_name = exam.get("full_name", "").lower()

            if "srmjeee" in q and "srmjeee" in id_lower:
                matches.append(exam)
            elif "jee main" in q or "mains" in q or "jee" in q:
                if "jee-main" == exam["id"]:
                    matches.append(exam)
            elif "neet" in q and "neet" in id_lower:
                matches.append(exam)
            elif "gate" in q and "gate" in exam.get("focus", "").lower():
                matches.append(exam)
            elif "cat" in q or "mat" in q or "srmjeem" in q:
                if "srmjeem" in id_lower:
                    matches.append(exam)
            elif name_lower in q or id_lower in q or full_name in q:
                matches.append(exam)
        return matches

    def calculate_annual_total(self, course_id: str, hostel_type_index: int = 0, scholarship_pct: float = 0.0) -> Dict[str, Any]:
        """Calculates total annual expenditure for SRM Kattankulathur"""
        course = next((c for c in self.data["courses"] if c["id"] == course_id), None)
        if not course:
            return {"error": "Course not found"}

        tuition = course["annual_tuition_fee"]
        discount = tuition * (scholarship_pct / 100.0)
        net_tuition = tuition - discount

        hostels = self.data["hostel_and_living_costs"]["room_types"]
        hostel = hostels[min(hostel_type_index, len(hostels) - 1)]
        hostel_fee = hostel["annual_fee"]

        one_time = sum(f["amount"] for f in self.data["hostel_and_living_costs"]["mandatory_one_time_fees"])

        total_first_year = net_tuition + hostel_fee + one_time
        total_subsequent_year = net_tuition + hostel_fee

        return {
            "course_name": course["name"],
            "degree": course["degree"],
            "base_annual_tuition": tuition,
            "scholarship_percentage": scholarship_pct,
            "scholarship_savings": discount,
            "net_annual_tuition": net_tuition,
            "hostel_type": hostel["type"],
            "annual_hostel_fee": hostel_fee,
            "mandatory_one_time_and_amenity_fees": one_time,
            "first_year_grand_total": total_first_year,
            "subsequent_annual_total": total_subsequent_year,
            "currency": "INR (₹)"
        }

    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Local deterministic NLP & Knowledge retrieval processor.
        Returns markdown text, rich structured cards, and quick suggested chips.
        """
        q = query.strip().lower()
        campus = self.data["campus_info"]
        cards = []
        suggestions = []

        # 1. Greetings (use word boundary check so words like 'scholarship' don't trigger 'hi')
        if re.search(r'\b(hello|hi|hey|namaste|good morning|good evening|good afternoon|greetings)\b', q):
            msg = (
                f"### 👋 Welcome to SRMIST Kattankulathur Admissions Bot!\n\n"
                f"I am your dedicated academic advisor for **{campus['name']} - {campus['campus']}**.\n\n"
                f"I can provide you with comprehensive, authentic details in **Indian Rupees (₹)** regarding:\n"
                f"- 🎓 **Courses Offered**: B.Tech (Core & Specializations), M.Tech, MBA, MBBS, BBA, BCA\n"
                f"- 💰 **Fee Structures**: Annual tuition, AC/Non-AC hostels, mess fees & one-time charges\n"
                f"- 📝 **Entrance Exams**: **SRMJEEE 2026/2027** (Pattern, Phases, 0 Negative Marking) & **JEE Main** direct admission\n"
                f"- 🏆 **Scholarships**: Founder's 100% waiver, SRMJEEE ranks & JEE Main percentile benefits\n"
                f"- 📊 **Cutoffs & Placements**: Top packages (₹1.02 Cr), average CTC & hiring partners\n\n"
                f"How may I assist your admission journey today?"
            )
            return {
                "response": msg,
                "cards": [
                    {
                        "type": "quick_overview",
                        "title": "SRM Kattankulathur (KTR) Highlights",
                        "data": {
                            "Campus": "Kattankulathur Main Campus, Chennai",
                            "Accreditation": campus["accreditation"],
                            "Primary Entrance": "SRMJEEE (Phase 1, 2 & 3) + JEE Main accepted",
                            "Placements Peak": campus["placements"]["highest_package"],
                            "Placements Average": campus["placements"]["average_package"]
                        }
                    }
                ],
                "suggestions": [
                    "B.Tech CSE fees & cutoff",
                    "SRMJEEE exam pattern & dates",
                    "Does SRM accept JEE Main?",
                    "Hostel & mess fees at KTR",
                    "Founder's Scholarship details"
                ]
            }

        # 2. Check for SRMJEEE vs JEE Main / Entrance Exams query
        matched_exams = self.find_matching_exams(query)
        is_exam_query = any(word in q for word in ["exam", "entrance", "srmjeee", "jee", "mains", "neet", "pattern", "marks", "negative", "syllabus", "admit", "phase"])

        if is_exam_query or matched_exams:
            primary_exam = matched_exams[0] if matched_exams else self.data["entrance_exams"][0] # SRMJEEE default
            
            # Special comparison: SRMJEEE and JEE Main
            if ("jee" in q and "srmjeee" in q) or ("mains" in q and "srm" in q) or "difference" in q or "compare" in q:
                srmjeee = next(e for e in self.data["entrance_exams"] if e["id"] == "srmjeee-ug")
                jeemain = next(e for e in self.data["entrance_exams"] if e["id"] == "jee-main")
                msg = (
                    f"### 🎯 SRMJEEE vs JEE Main for SRM Kattankulathur Admissions\n\n"
                    f"Here is how both entrance exams work for **B.Tech admissions at SRM KTR Campus**:\n\n"
                    f"| Parameter | **SRMJEEE (UG)** | **JEE Main (NTA)** |\n"
                    f"| :--- | :--- | :--- |\n"
                    f"| **Type** | SRM's official dedicated entrance exam | National level engineering exam |\n"
                    f"| **Exam Mode** | Remote Proctored (Take from Home via PC/Laptop) | Computer-Based Test (Designated Test Centers) |\n"
                    f"| **Negative Marking** | **ZERO Negative Marks** (+1 for correct, 0 for wrong) | -1 Negative Mark for wrong answers |\n"
                    f"| **Total Questions** | 125 MCQs (Maths 40, Phys 35, Chem 35, Eng 5, Aptitude 10) | 90 Questions (Attempt 75) |\n"
                    f"| **Duration** | 2 Hours 30 Minutes | 3 Hours |\n"
                    f"| **Phases** | 3 Phases (Phase 1 in April, Phase 2 in June, Phase 3 in July) | 2 Sessions (Session 1 & Session 2) |\n"
                    f"| **SRM Acceptance** | Direct primary seat allotment | **Accepted directly!** Top percentiles get priority counseling |\n"
                    f"| **Scholarships** | Rank 1–100 get 100% Founder's Scholarship | **95+ percentile gets 100% Tuition Waiver!** |\n\n"
                    f"> 💡 **Key Pro-Tip**: Even if you are preparing for JEE Main, **it is strongly recommended to register for SRMJEEE**. Because SRMJEEE has **no negative marking**, you can freely attempt all 125 questions to maximize your rank for high-demand branches like B.Tech CSE Core at KTR!"
                )
                cards.append({
                    "type": "exam_comparison",
                    "title": "SRMJEEE vs JEE Main Comparison",
                    "srmjeee": srmjeee,
                    "jeemain": jeemain
                })
                suggestions = ["B.Tech CSE fees at KTR", "SRMJEEE eligibility criteria", "Founder's Scholarship criteria", "Calculate my total fees"]
                return {"response": msg, "cards": cards, "suggestions": suggestions}

            # Individual exam details
            msg_parts = [
                f"### 📝 {primary_exam['name']} - {primary_exam.get('full_name', '')}\n\n",
                f"- **Target Programs**: {', '.join(primary_exam.get('target_programs', []))}\n",
                f"- **Role**: {primary_exam.get('focus', '')}\n",
                f"- **Mode of Exam**: {primary_exam.get('mode', 'Online')}\n",
                f"- **Eligibility**: {primary_exam.get('eligibility', '')}\n"
            ]

            if "marking_scheme" in primary_exam:
                msg_parts.append(f"- **Marking Scheme**: 🟢 **{primary_exam['marking_scheme']}**\n")
            if "total_questions" in primary_exam:
                msg_parts.append(f"- **Total Questions & Duration**: {primary_exam['total_questions']} Questions | {primary_exam.get('exam_duration', '2.5 Hours')}\n")
            if "sections" in primary_exam:
                msg_parts.append("\n#### Section Breakdown:\n")
                for sec in primary_exam["sections"]:
                    msg_parts.append(f"- **{sec['subject']}**: {sec['questions']} Questions ({sec['marks']} Marks)\n")

            if "phases" in primary_exam:
                msg_parts.append("\n#### Exam Phases Schedule:\n")
                for phase in primary_exam["phases"]:
                    msg_parts.append(f"- **{phase['phase']}**: {phase['timeline']}\n")

            if primary_exam["id"] == "jee-main":
                msg_parts.append("\n#### 🌟 JEE Main Scholarship Benefits at SRM KTR:\n")
                for ben in primary_exam.get("scholarship_benefits", []):
                    msg_parts.append(f"- 🏆 {ben}\n")

            if "important_tips" in primary_exam:
                msg_parts.append(f"\n> 💡 **Important Advice**: {primary_exam['important_tips']}\n")

            cards.append({
                "type": "exam_card",
                "title": f"Entrance Details: {primary_exam['name']}",
                "data": primary_exam
            })
            suggestions = ["SRMJEEE vs JEE Main", "Fee structure for CSE", "Hostel accommodation details", "Scholarship rank cutoffs"]
            return {"response": "".join(msg_parts), "cards": cards, "suggestions": suggestions}

        # 3. Check for Fees / Cost / Hostel Query
        is_fee_query = any(w in q for w in ["fee", "fees", "cost", "price", "tuition", "rupee", "rupees", "inr", "expense", "hostel", "mess", "living"])
        matched_courses = self.find_matching_courses(query)

        if is_fee_query:
            if any(h in q for h in ["hostel", "mess", "room", "stay", "accommodation", "food"]):
                hostels = self.data["hostel_and_living_costs"]
                msg = (
                    f"### 🏢 Hostel & Accommodation Fees at SRM Kattankulathur (KTR)\n\n"
                    f"SRM KTR campus provides secure on-campus accommodation for over 15,000+ students across various blocks "
                    f"(Paari, Kaari, Oori, Adhiyaman, M-Block, Kalpana Chawla, Senbagam).\n\n"
                    f"#### 🛏️ Annual Hostel & Room Rates (Including Mess Meals):\n\n"
                    f"| Room Category | Annual Fee in ₹ (INR) | Facilities Included |\n"
                    f"| :--- | :--- | :--- |\n"
                )
                for room in hostels["room_types"]:
                    msg += f"| **{room['type']}** | **{self.format_currency(room['annual_fee'])}** | {room['features']} |\n"

                msg += (
                    f"\n#### 🍛 Mess Meal Options:\n"
                    f"- **South Indian Mess**: Authentic South Indian vegetarian & non-vegetarian meals (included in base fee).\n"
                    f"- **North Indian Mess**: Roti, chapati, dal, paneer, and non-veg gravies (no extra charge).\n"
                    f"- **Special / International Mess**: Multi-cuisine continental diet (nominal extra ~₹15,000–₹25,000/yr).\n\n"
                    f"#### 💳 Mandatory One-Time & Annual Miscellaneous Charges:\n"
                )
                for fee in hostels["mandatory_one_time_fees"]:
                    msg += f"- **{fee['name']}**: ₹{fee['amount']:,}\n"

                cards.append({
                    "type": "hostel_card",
                    "title": "SRM KTR Hostel Fee Matrix",
                    "data": hostels
                })
                suggestions = ["Calculate total fees with hostel", "B.Tech CSE fees", "Scholarships to reduce fees", "SRMJEEE exam pattern"]
                return {"response": msg, "cards": cards, "suggestions": suggestions}

            # Course fees
            if matched_courses:
                course = matched_courses[0]
                annual = course["annual_tuition_fee"]
                total = course.get("approx_total_tuition", annual * 4)
                msg = (
                    f"### 💰 Fee Structure: {course['name']}\n\n"
                    f"**Campus**: SRMIST Kattankulathur (KTR) Main Campus\n\n"
                    f"- 💵 **Annual Tuition Fee**: **{self.format_currency(annual)}** per year\n"
                    f"- 🎓 **Degree & Duration**: {course['degree']} ({course['duration']})\n"
                    f"- 📚 **Approx Total 4-Year Tuition**: **{self.format_currency(total)}**\n"
                    f"- 📝 **Accepted Entrance Exams**: {', '.join(course['entrance_exams'])}\n"
                    f"- 🎯 **Expected SRMJEEE Cutoff Rank**: **{course.get('expected_cutoff_rank', 'Top 10,000')}**\n"
                    f"- 📋 **Eligibility**: {course['eligibility']}\n\n"
                    f"#### 🏠 Estimated Total Cost with Hostel:\n"
                    f"- **Tuition**: {self.format_currency(annual)}/yr\n"
                    f"- **Non-AC Hostel (Shared + Mess)**: ~₹1,15,000/yr ➔ **Total: ~{self.format_currency(annual + 115000)}/yr**\n"
                    f"- **AC Hostel (Attached Bath + Mess)**: ~₹2,15,000/yr ➔ **Total: ~{self.format_currency(annual + 215000)}/yr**\n"
                    f"- *One-time Registration & Caution Deposit*: ₹20,000 (first year only)\n\n"
                    f"> 🏆 **Scholarship Opportunity**: If you secure **SRMJEEE Rank 1–100** or **JEE Main 95+ percentile**, you qualify for **100% Founder's Scholarship** (Zero tuition & zero hostel fees)!"
                )
                cards.append({
                    "type": "course_fee_card",
                    "title": f"Fee Card: {course['name']}",
                    "course": course,
                    "hostel_estimate_non_ac": annual + 115000,
                    "hostel_estimate_ac": annual + 215000
                })
                suggestions = [
                    f"Cutoff for {course['name']}",
                    "Calculate my total fees",
                    "Hostel accommodation details",
                    "SRMJEEE exam pattern"
                ]
                return {"response": msg, "cards": cards, "suggestions": suggestions}
            else:
                # Overview of B.Tech & top course fees
                courses = self.data["courses"]
                msg = (
                    f"### 💵 Annual Fee Structure Overview (SRM Kattankulathur Campus)\n\n"
                    f"All fees listed below are in **Indian Rupees (₹)** per academic year:\n\n"
                    f"| Program / Specialization | Annual Tuition (₹) | Duration | Entrance Exam |\n"
                    f"| :--- | :--- | :--- | :--- |\n"
                )
                for c in courses[:8]:
                    msg += f"| **{c['name']}** | **{self.format_currency(c['annual_tuition_fee'])}** | {c['duration']} | {', '.join(c['entrance_exams'])} |\n"

                msg += (
                    f"\n#### 💡 Looking for a specific branch?\n"
                    f"You can ask me specifically for:\n"
                    f"- *\"What is the fee for B.Tech CSE AI/ML?\"*\n"
                    f"- *\"How much is the fee for ECE or Mechanical?\"*\n"
                    f"- *\"Tell me MBA or MBBS fees\"*"
                )
                cards.append({
                    "type": "fee_overview_table",
                    "title": "SRM KTR Tuition Fees Summary",
                    "courses": courses[:8]
                })
                suggestions = ["B.Tech CSE fees", "B.Tech AI & ML fees", "Hostel fees at KTR", "Founder's scholarship"]
                return {"response": msg, "cards": cards, "suggestions": suggestions}

        # 4. Check for Scholarships
        if any(w in q for w in ["scholarship", "concession", "waiver", "discount", "founder", "merit", "free seat"]):
            scholarships = self.data["scholarships"]
            msg = (
                f"### 🏆 Scholarships at SRMIST Kattankulathur Campus\n\n"
                f"SRMIST distributes over ₹30+ Crores annually in merit and need-based scholarships. "
                f"Both **SRMJEEE rank holders** and **JEE Main percentile scorers** receive massive fee waivers:\n\n"
            )
            for sc in scholarships:
                msg += f"#### 🎖️ {sc['name']}\n"
                msg += f"- **Benefit / Waiver**: **{sc['waiver']}**\n"
                msg += f"- **Criteria**:\n"
                for cr in sc["eligibility_criteria"]:
                    msg += f"  - {cr}\n"
                msg += "\n"

            msg += (
                f"> 📌 **How to avail**: Scholarships are automatically offered during the official online counseling rounds "
                f"based on authenticated SRMJEEE ranks or NTA JEE Main scorecards."
            )
            cards.append({
                "type": "scholarship_card",
                "title": "SRM Scholarship Matrix",
                "scholarships": scholarships
            })
            suggestions = ["Founder's scholarship criteria", "Does SRM accept JEE Main?", "B.Tech CSE fees", "SRMJEEE exam pattern"]
            return {"response": msg, "cards": cards, "suggestions": suggestions}

        # 5. Check for Cutoffs & Placements
        if any(w in q for w in ["cutoff", "rank", "ranks", "placement", "package", "salary", "recruiter", "highest package"]):
            p = campus["placements"]
            msg = (
                f"### 📊 SRMJEEE Cutoffs & Placements at Kattankulathur Campus\n\n"
                f"#### 🎯 Expected SRMJEEE Closing Ranks for KTR Campus:\n"
                f"- **B.Tech CSE (Core)**: Rank 1 – 9,500\n"
                f"- **B.Tech CSE (AI & ML)**: Rank 1 – 11,000\n"
                f"- **B.Tech CSE (Data Science / Cyber Security)**: Rank 1 – 15,000\n"
                f"- **B.Tech Information Technology (IT)**: Rank 1 – 18,000\n"
                f"- **B.Tech Aerospace Engineering**: Rank 1 – 24,000\n"
                f"- **B.Tech ECE**: Rank 1 – 26,000\n"
                f"- **B.Tech Mechanical / EEE**: Rank 1 – 35,000 – 45,000\n\n"
                f"#### 💼 Placement Highlights at KTR:\n"
                f"- 🏆 **Highest International Package**: **{p['highest_package']}**\n"
                f"- 📈 **Average Package**: **{p['average_package']}**\n"
                f"- 🤝 **Total Offers**: **{p['total_offers']}**\n"
                f"- 🏢 **Marquee Recruiters**: {', '.join(p['top_recruiters'])}\n"
            )
            cards.append({
                "type": "placement_card",
                "title": "SRM KTR Placements & Cutoffs",
                "data": p
            })
            suggestions = ["B.Tech CSE fees", "SRMJEEE exam pattern", "SRMJEEE vs JEE Main", "Hostel accommodation details"]
            return {"response": msg, "cards": cards, "suggestions": suggestions}

        # 6. Specific Course Lookup
        if matched_courses:
            c = matched_courses[0]
            msg = (
                f"### 🎓 {c['name']}\n\n"
                f"- **Degree & Duration**: {c['degree']} | {c['duration']}\n"
                f"- **Department**: {c.get('department', 'Engineering')}\n"
                f"- **Annual Tuition**: **{self.format_currency(c['annual_tuition_fee'])}** per year\n"
                f"- **Entrance Exams**: {', '.join(c['entrance_exams'])}\n"
                f"- **Eligibility**: {c['eligibility']}\n"
                f"- **Expected SRMJEEE Cutoff**: {c.get('expected_cutoff_rank', 'Merit Based')}\n"
                f"- **Key Highlights**: {c.get('highlights', '')}\n"
                f"- **Career Scope**: {c.get('career_scope', '')}\n"
            )
            cards.append({
                "type": "course_card",
                "title": c["name"],
                "course": c
            })
            suggestions = [
                f"Fees for {c['name']}",
                "SRMJEEE exam pattern",
                "Hostel fees at KTR",
                "Scholarships for this course"
            ]
            return {"response": msg, "cards": cards, "suggestions": suggestions}

        # 7. Check for general FAQ match
        for faq in self.data.get("frequently_asked_questions", []):
            faq_q = faq["question"].lower()
            overlap = sum(1 for w in re.findall(r'\b\w+\b', q) if w in faq_q and len(w) > 3)
            if overlap >= 2:
                msg = f"### 💡 {faq['question']}\n\n{faq['answer']}"
                suggestions = ["B.Tech CSE fees", "SRMJEEE exam pattern", "Hostel accommodation", "Calculate fees"]
                return {"response": msg, "cards": cards, "suggestions": suggestions}

        # 8. Default fallback with helpful guidance
        msg = (
            f"### ℹ️ SRMIST Kattankulathur Admissions Counselor\n\n"
            f"I would be glad to help you with that! At **SRM Kattankulathur (KTR)**, we offer a comprehensive array of "
            f"undergraduate and postgraduate programs with admissions primarily via **SRMJEEE** and **JEE Main**.\n\n"
            f"Here are key topics you can ask me about:\n"
            f"1. 💰 **Tuition & Hostel Fees**: *\"What is the fee for B.Tech CSE or Mechanical?\"*, *\"Hostel fee options at KTR\"*\n"
            f"2. 📝 **Entrance Exams**: *\"Explain SRMJEEE exam pattern, questions and negative marking\"*, *\"SRMJEEE vs JEE Main\"*\n"
            f"3. 🏆 **Scholarships**: *\"Founder's scholarship criteria\"*, *\"JEE Main 90 percentile scholarship\"*\n"
            f"4. 🎯 **Cutoffs & Placements**: *\"Closing rank for CSE Core\"*, *\"Highest placement package\"*\n\n"
            f"What specific detail would you like to explore?"
        )
        suggestions = ["B.Tech CSE fees", "SRMJEEE vs JEE Main", "Hostel fees at KTR", "Founder's scholarship"]
        return {"response": msg, "cards": cards, "suggestions": suggestions}
