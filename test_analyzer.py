import sys
import os

# Add parent directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.analyzer import _analyze_with_heuristics

sample_resume = """
Jane Doe
jane.doe@example.com | (123) 456-7890 | github.com/janedoe | linkedin.com/in/janedoe

PROFESSIONAL SUMMARY
Passionate Full-Stack Developer with 2+ years of experience building modern web applications. Expert in React and TypeScript.

EDUCATION
Bachelor of Science in Computer Science
University of Technology, 2022 - 2026

EXPERIENCE
Software Engineer Intern | Tech Solutions Inc. | Summer 2025
- Developed and maintained critical responsive user interfaces using React, NextJS, and Tailwind CSS.
- Optimized REST API endpoints in Node.js, reducing payload size by 30% and speeding up frontend rendering.
- Collaborated with 4 engineer peers in an Agile Scrum team.

PROJECTS
E-Commerce Dashboard
- Built a responsive next.js web application with a FastAPI backend.
- Integrated PostgreSQL database and Redis cache to improve query response times.
- Configured CI/CD using GitHub Actions and deployed to AWS using Docker containerization.

SKILLS
Programming Languages: Python, JavaScript, TypeScript, SQL, HTML, CSS
Frameworks & Libraries: React, Next.js, FastAPI, Node.js, Express, Tailwind CSS
Tools & Technologies: Git, GitHub, Docker, AWS, PostgreSQL, Redis, Jira, Scrum
"""

def test_heuristic_analysis():
    print("Running heuristic analysis test...")
    analysis = _analyze_with_heuristics(sample_resume, "jane_doe_resume.pdf")
    
    print("\n--- EXTRACTED CONTACT INFO ---")
    print(f"Name: {analysis.contact_info.name}")
    print(f"Email: {analysis.contact_info.email}")
    print(f"Phone: {analysis.contact_info.phone}")
    print(f"LinkedIn: {analysis.contact_info.linkedin}")
    print(f"GitHub: {analysis.contact_info.github}")
    
    print("\n--- SKILLS CATEGORIZATION ---")
    print(f"Technical: {analysis.skills_categorized.technical_skills}")
    print(f"Work: {analysis.skills_categorized.work_skills}")
    print(f"Resume: {analysis.skills_categorized.resume_skills}")
    
    print("\n--- SECTION CHECKLIST ---")
    print(f"Education: {analysis.section_checklist.education}")
    print(f"Experience: {analysis.section_checklist.experience}")
    print(f"Projects: {analysis.section_checklist.projects}")
    print(f"Skills: {analysis.section_checklist.skills}")
    print(f"Summary: {analysis.section_checklist.summary}")
    print(f"Contact Info: {analysis.section_checklist.contact_info}")
    
    print("\n--- ATS SCORE ---")
    print(f"ATS Score: {analysis.ats_score}/100")
    
    print("\n--- IMPROVEMENTS ---")
    for tip in analysis.improvements:
        print(f"[{tip.priority} - {tip.category}] {tip.message}")
        
    print("\n--- RECOMMENDED ROLES & SKILL GAPS ---")
    print(f"Recommended Roles: {analysis.recommended_roles}")
    print(f"Skills Gap: {analysis.skills_gap}")

    assert analysis.contact_info.name == "Jane Doe"
    assert analysis.contact_info.email == "jane.doe@example.com"
    assert "React" in analysis.skills_categorized.technical_skills
    assert "Git" in analysis.skills_categorized.work_skills
    assert analysis.ats_score > 70
    print("\nAll assertions passed successfully!")

if __name__ == "__main__":
    test_heuristic_analysis()
