from app.services.ai_service import extract_candidate_information


sample_cv = """
JOHN DOE

Email: john@example.com
Phone: +2348000000000

Professional Summary:
Python developer with 3 years of experience
building backend applications.

Skills:
Python, FastAPI, PostgreSQL, Git, Docker.

Work Experience:
Backend Developer - ABC Technologies
2023 - 2026

Education:
BSc Computer Science
University of Lagos
2022

Certifications:
Python Programming Certificate
"""

result = extract_candidate_information(sample_cv)

print("\nAI EXTRACTION RESULT")
print("===================")


print(result.model_dump_json(indent=2))


