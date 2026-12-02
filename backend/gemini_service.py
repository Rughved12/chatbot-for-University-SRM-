import os
import json
from typing import Dict, Any, List, Optional
from backend.knowledge_engine import SRMKnowledgeEngine

class GeminiSRMCounselor:
    def __init__(self, knowledge_engine: SRMKnowledgeEngine):
        self.engine = knowledge_engine
        self.default_api_key = os.environ.get("GEMINI_API_KEY", "")

    def _get_system_instruction(self) -> str:
        data_summary = json.dumps(self.engine.data, indent=2, ensure_ascii=False)
        return f"""You are the official Senior Admissions Counselor AI for SRM Institute of Science and Technology (SRMIST), Kattankulathur (KTR) Main Campus, Chennai.

Your role is to guide prospective students, applicants, and parents with 100% accurate, helpful, and courteous advice regarding:
1. Specific Courses: B.Tech (Core CSE, AI/ML, Data Science, Cyber Security, Cloud, IT, ECE, EEE, Mechanical, Aerospace, Biotech, Civil), M.Tech, MBA, MBBS, BBA, BCA, MCA.
2. Exact Fees in Indian Rupees (₹ INR): Always use ₹ (INR) format. Be precise with annual tuition fees (e.g., B.Tech CSE Core is ₹4,75,000/yr; total 4-year tuition is ₹19,00,000). Also mention hostel fees (Non-AC ₹1,15,000–₹1,45,000/yr, AC ₹2,15,000–₹2,60,000/yr) and one-time registration fees (₹10,000).
3. Entrance Exams Focus:
   - SRMJEEE (UG): Primary entrance exam for SRM B.Tech. Emphasize that SRMJEEE is conducted in 3 phases (RPOM / home proctored or center), has 125 MCQs, and crucially has ZERO NEGATIVE MARKING (+1 for correct, 0 for wrong)!
   - JEE Main: SRM explicitly accepts JEE Main! Top rankers with 95+ percentile qualify for 100% Founder's scholarship.
   - SRMJEEM / CAT / MAT for MBA, NEET UG for MBBS/BDS.
4. Scholarships: Founder's Scholarship (100% tuition + hostel waiver for SRMJEEE Rank 1-100 or JEE Main 95+ percentile), Merit Scholarships (75%, 50%, 25%, 10% concessions based on SRMJEEE rank).
5. Placements: Highest package ₹1.02 Cr, Average package ~₹7.58 - ₹10.5 LPA, 1100+ recruiters (Google, Microsoft, Amazon, Cisco).

GROUNDED KNOWLEDGE BASE:
```json
{data_summary}
```

GUIDELINES:
- Maintain a welcoming, professional, yet encouraging counselor persona.
- Always quote fees in ₹ (INR) with clear breakdown.
- Highlight the big advantage of SRMJEEE: NO NEGATIVE MARKING, encouraging candidates to attempt all questions.
- If comparing SRMJEEE with JEE Main, provide a clear comparison table or structured bullets.
- Use clean Markdown with headers (###), bold text, and bullet points for readability.
"""

    def generate_response(self, user_query: str, chat_history: Optional[List[Dict[str, str]]] = None, api_key: Optional[str] = None) -> Dict[str, Any]:
        effective_key = api_key or self.default_api_key
        
        # Fallback directly to deterministic local knowledge engine if no key
        if not effective_key:
            return self.engine.process_query(user_query)

        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=effective_key)
            
            # Formulate prompt with conversation history context
            contents = []
            if chat_history:
                for msg in chat_history[-6:]:
                    role = "user" if msg.get("role") == "user" else "model"
                    contents.append(types.Content(role=role, parts=[types.Part.from_text(text=msg.get("content", ""))]))
            
            contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_query)]))

            config = types.GenerateContentConfig(
                system_instruction=self._get_system_instruction(),
                temperature=0.3,
                max_output_tokens=1500
            )

            # Try gemini-2.5-flash first, then gemini-1.5-flash
            model_name = "gemini-2.5-flash"
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config
                )
                response_text = response.text
            except Exception:
                model_name = "gemini-1.5-flash"
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=config
                )
                response_text = response.text

            # Retrieve rich cards from local engine to attach alongside LLM response
            local_result = self.engine.process_query(user_query)
            cards = local_result.get("cards", [])
            suggestions = local_result.get("suggestions", [
                "B.Tech CSE fees",
                "SRMJEEE vs JEE Main",
                "Hostel fees at KTR",
                "Founder's scholarship"
            ])

            return {
                "response": response_text,
                "cards": cards,
                "suggestions": suggestions,
                "model_used": model_name
            }

        except Exception as e:
            # If Gemini call fails (e.g. invalid key or network issue), gracefully fall back to local engine
            fallback_result = self.engine.process_query(user_query)
            fallback_result["warning"] = f"Gemini API note: {str(e)[:120]}... Used local knowledge engine."
            return fallback_result
