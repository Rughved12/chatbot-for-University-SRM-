import sys
import os

# Enable UTF-8 encoding for Windows terminals
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Ensure backend package can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.knowledge_engine import SRMKnowledgeEngine
from fastapi.testclient import TestClient
from backend.app import app

def test_knowledge_engine():
    print("Testing SRMKnowledgeEngine...")
    engine = SRMKnowledgeEngine()
    
    # 1. Test courses loading
    courses = engine.get_all_courses()
    assert len(courses) > 10, f"Expected >10 courses, got {len(courses)}"
    cse = next(c for c in courses if c["id"] == "btech-cse-core")
    assert cse["annual_tuition_fee"] == 475000, f"Unexpected fee: {cse['annual_tuition_fee']}"
    print(f"  [PASS] Loaded {len(courses)} courses. CSE Core Fee: ₹{cse['annual_tuition_fee']:,}")

    # 2. Test entrance exams
    exams = engine.get_all_exams()
    assert any(e["id"] == "srmjeee-ug" for e in exams), "SRMJEEE (UG) missing"
    assert any(e["id"] == "jee-main" for e in exams), "JEE Main missing"
    print(f"  [PASS] Loaded {len(exams)} entrance exams including SRMJEEE and JEE Main.")

    # 3. Test Fee calculation
    fee_calc = engine.calculate_annual_total("btech-cse-core", hostel_type_index=2, scholarship_pct=50.0)
    assert fee_calc["net_annual_tuition"] == 237500.0, f"Expected 237500, got {fee_calc['net_annual_tuition']}"
    print(f"  [PASS] Fee calculation (50% scholarship): Net Tuition = ₹{fee_calc['net_annual_tuition']:,}")

    # 4. Test Queries
    queries_to_test = [
        ("hi", "Welcome"),
        ("what is the fee for cse?", "4,75,000"),
        ("tell me about srmjeee exam pattern and negative marks", "NO NEGATIVE MARKING"),
        ("does srm accept jee mains?", "SRMJEEE vs JEE Main"),
        ("hostel fees in kattankulathur", "Hostel & Accommodation Fees"),
        ("founder scholarship criteria", "Founder's Scholarship")
    ]
    for q, expected_substr in queries_to_test:
        res = engine.process_query(q)
        assert expected_substr.lower() in res["response"].lower(), f"Query '{q}' failed to find '{expected_substr}'. Response: {res['response'][:100]}"
        print(f"  [PASS] Query '{q}' matched '{expected_substr}' correctly.")

def test_api_endpoints():
    print("\nTesting FastAPI Endpoints via TestClient...")
    client = TestClient(app)
    
    # Health check
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["campus"] == "SRMIST Kattankulathur (KTR)"
    print("  [PASS] GET /api/health returned 200 OK")

    # Chat endpoint
    chat_res = client.post("/api/chat", json={"message": "What is the fee for B.Tech CSE?"})
    assert chat_res.status_code == 200
    data = chat_res.json()
    assert "response" in data
    assert "4,75,000" in data["response"]
    print("  [PASS] POST /api/chat returned valid response with fee details")

    # Fee calculator endpoint
    calc_res = client.post("/api/calculate-fees", json={
        "course_id": "btech-cse-core",
        "hostel_type_index": 0,
        "scholarship_pct": 25.0
    })
    assert calc_res.status_code == 200
    calc_data = calc_res.json()
    assert calc_data["scholarship_savings"] == 118750.0
    print("  [PASS] POST /api/calculate-fees computed correct figures")

if __name__ == "__main__":
    test_knowledge_engine()
    test_api_endpoints()
    print("\n All unit and integration tests passed successfully!")
