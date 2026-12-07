import re
import httpx
from config import settings
from models.response import (
    ResumeAnalysisResponse,
    ContactInfo,
    SectionChecklist,
    ImprovementTip,
    SkillsCategorized
)
from services.match import TECH_SKILLS, SKILL_DISPLAY_MAP, SKILL_CATEGORIES

# Define skill clusters for role matching and gap analysis
SKILL_CLUSTERS = [
    {
        "role": "Full-Stack Developer",
        "keywords": ["react", "node.js", "nodejs", "express", "mongodb", "javascript", "typescript", "next.js", "nextjs", "graphql", "tailwind"]
    },
    {
        "role": "Data Engineer",
        "keywords": ["sql", "mongodb", "postgres", "postgresql", "mysql", "nosql", "hadoop", "spark", "redis", "cassandra", "elasticsearch", "supabase", "dynamodb"]
    },
    {
        "role": "Data Scientist / ML Engineer",
        "keywords": ["python", "pandas", "numpy", "scikit-learn", "sklearn", "tensorflow", "pytorch", "keras", "r", "machine learning", "deep learning", "nlp", "computer vision", "data science", "data analysis", "tableau", "power bi"]
    },
    {
        "role": "Frontend Developer",
        "keywords": ["react", "next.js", "nextjs", "vue", "angular", "svelte", "tailwind", "tailwindcss", "bootstrap", "html", "css", "sass", "webpack", "vite", "figma"]
    },
    {
        "role": "Backend Developer",
        "keywords": ["node.js", "nodejs", "express", "fastapi", "django", "flask", "spring boot", "spring", "asp.net", "dotnet", "laravel", "ruby on rails", "rails", "nestjs", "graphql"]
    },
    {
        "role": "DevOps Engineer",
        "keywords": ["aws", "azure", "gcp", "docker", "kubernetes", "k8s", "jenkins", "terraform", "ansible", "ci/cd", "github actions", "linux", "nginx"]
    }
]

async def analyze_resume_text(text: str, filename: str) -> ResumeAnalysisResponse:
    """Analyze resume text. Uses Gemini API if configured, otherwise falls back to heuristics."""
    if settings.GEMINI_API_KEY:
        try:
            return await _analyze_with_gemini(text, filename)
        except Exception as e:
            # Fall back to heuristic matching on Gemini failure
            print(f"Gemini resume analysis failed: {str(e)}. Falling back to heuristics.")
            return _analyze_with_heuristics(text, filename)
    else:
        return _analyze_with_heuristics(text, filename)

async def _analyze_with_gemini(text: str, filename: str) -> ResumeAnalysisResponse:
    """Invokes the Gemini API using structured JSON schema matching our response schema."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}"
    
    prompt = f"""
You are an expert ATS (Applicant Tracking System) parser and professional resume consultant.
Analyze the following resume text from the file "{filename}".
Extract and evaluate the resume structured precisely to match the requested JSON schema.

RESUME TEXT:
\"\"\"
{text}
\"\"\"

INSTRUCTIONS:
1. ATS Score: Provide a realistic rating (0 to 100) representing how optimized this resume is for modern tracking systems.
2. Contact Info: Extract name, email, phone, and profile links (LinkedIn, GitHub, Portfolio). If a field cannot be found, return null.
3. Summary: Provide a 2-3 sentence professional executive summary of the candidate's profile based on the resume.
4. Categorized Skills: Categorize skills into technical_skills (programming languages, libraries, frameworks), work_skills (dev tools, version control, project methodologies, testing tools), and resume_skills (analytical tools, soft skills, domain expertise like Machine Learning). Return them in display format (e.g. 'React', 'Python').
5. Section Checklist: Check if the resume contains clear sections for education, experience, projects, skills, summary, and contact_info.
6. Improvement Tips: Provide a list of 4-6 specific, actionable feedback recommendations. Categorize them ('Formatting', 'Content', 'Skills', 'Metrics') and rank by priority ('High', 'Medium', 'Low'). Ensure at least one refers to quantifying impact with metrics.
7. Recommended Roles: Identify 1-3 specific job titles/roles suitable for this profile (e.g. 'Frontend Developer', 'Data Scientist').
8. Skills Gap: Identify 3-5 key technologies or skills missing from the resume that would make the candidate highly competitive for the recommended roles.
"""

    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "ats_score": {"type": "INTEGER"},
                    "contact_info": {
                        "type": "OBJECT",
                        "properties": {
                            "name": {"type": "STRING"},
                            "email": {"type": "STRING"},
                            "phone": {"type": "STRING"},
                            "linkedin": {"type": "STRING"},
                            "github": {"type": "STRING"},
                            "website": {"type": "STRING"}
                        }
                    },
                    "summary": {"type": "STRING"},
                    "skills_categorized": {
                        "type": "OBJECT",
                        "properties": {
                            "technical_skills": {"type": "ARRAY", "items": {"type": "STRING"}},
                            "work_skills": {"type": "ARRAY", "items": {"type": "STRING"}},
                            "resume_skills": {"type": "ARRAY", "items": {"type": "STRING"}}
                        },
                        "required": ["technical_skills", "work_skills", "resume_skills"]
                    },
                    "section_checklist": {
                        "type": "OBJECT",
                        "properties": {
                            "education": {"type": "BOOLEAN"},
                            "experience": {"type": "BOOLEAN"},
                            "projects": {"type": "BOOLEAN"},
                            "skills": {"type": "BOOLEAN"},
                            "summary": {"type": "BOOLEAN"},
                            "contact_info": {"type": "BOOLEAN"}
                        },
                        "required": ["education", "experience", "projects", "skills", "summary", "contact_info"]
                    },
                    "improvements": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "priority": {"type": "STRING"},
                                "category": {"type": "STRING"},
                                "message": {"type": "STRING"}
                            },
                            "required": ["priority", "category", "message"]
                        }
                    },
                    "recommended_roles": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "skills_gap": {"type": "ARRAY", "items": {"type": "STRING"}}
                },
                "required": [
                    "ats_score", "contact_info", "summary", "skills_categorized", 
                    "section_checklist", "improvements", "recommended_roles", "skills_gap"
                ]
            }
        }
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=f"Gemini API Error: {response.text}")
        
        result_json = response.json()
        text_content = result_json["candidates"][0]["content"]["parts"][0]["text"]
        
        # Parse Pydantic validation
        return ResumeAnalysisResponse.model_validate_json(text_content)

def _analyze_with_heuristics(text: str, filename: str) -> ResumeAnalysisResponse:
    """Analyze resume locally using regex rules and heuristics."""
    text_lower = text.lower()
    
    # 1. Extract Contact Info
    email_match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
    email = email_match.group(0) if email_match else None
    
    phone_match = re.search(r'\+?\d{1,4}[-.\s]?\(?\d{1,3}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}', text)
    phone = phone_match.group(0) if phone_match else None
    
    linkedin_match = re.search(r'(linkedin\.com/in/[a-zA-Z0-9\-_]+)', text_lower)
    linkedin = f"https://{linkedin_match.group(1)}" if linkedin_match else None
    
    github_match = re.search(r'(github\.com/[a-zA-Z0-9\-_]+)', text_lower)
    github = f"https://{github_match.group(1)}" if github_match else None
    
    website_match = re.search(r'([a-zA-Z0-9\-_]+\.github\.io|[a-zA-Z0-9\-_]+\.dev|www\.[a-zA-Z0-9\-_]+\.[a-z]{2,})', text_lower)
    website = f"https://{website_match.group(1)}" if website_match else None
    
    # Guess name: Use the first non-empty line of the resume, cleaning common characters
    name = "Candidate"
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if lines:
        first_line = lines[0]
        # Make sure it's not a common title, email, or link
        if len(first_line) < 40 and not any(kw in first_line.lower() for kw in ["resume", "cv", "curriculum", "email", "@", "http"]):
            name = re.sub(r'[^a-zA-Z\s]', '', first_line).strip()
            
    contact_info = ContactInfo(
        name=name,
        email=email,
        phone=phone,
        linkedin=linkedin,
        github=github,
        website=website
    )
    
    # 2. Extract and Categorize Skills
    extracted_skills = set()
    cleaned_text = re.sub(r'[\(\)\[\]\{\}\,\;\:\!\?\n\r\t\/]', ' ', f" {text_lower} ")
    
    for skill in TECH_SKILLS:
        escaped = re.escape(skill)
        pattern = r'(?<![a-zA-Z0-9_])' + escaped + r'(?![a-zA-Z0-9_])'
        if re.search(pattern, cleaned_text):
            display_name = SKILL_DISPLAY_MAP.get(skill, skill.capitalize())
            extracted_skills.add((skill, display_name))
            
    tech_list = []
    work_list = []
    resume_list = []
    
    for skill, display in extracted_skills:
        cat = SKILL_CATEGORIES.get(skill, "technical")
        if cat == "technical":
            tech_list.append(display)
        elif cat == "work":
            work_list.append(display)
        elif cat == "resume":
            resume_list.append(display)
            
    skills_categorized = SkillsCategorized(
        technical_skills=sorted(tech_list),
        work_skills=sorted(work_list),
        resume_skills=sorted(resume_list)
    )
    
    # 3. Check Sections
    has_education = any(kw in text_lower for kw in ["education", "university", "college", "degree", "bachelor", "master", "phd"])
    has_experience = any(kw in text_lower for kw in ["experience", "work history", "employment", "professional experience", "internship"])
    has_projects = any(kw in text_lower for kw in ["projects", "personal projects", "academic projects"])
    has_skills = len(extracted_skills) > 0 or any(kw in text_lower for kw in ["skills", "technologies", "languages", "expertise"])
    has_summary = any(kw in text_lower for kw in ["summary", "objective", "profile", "about me"])
    has_contact = (email is not None) or (phone is not None)
    
    section_checklist = SectionChecklist(
        education=has_education,
        experience=has_experience,
        projects=has_projects,
        skills=has_skills,
        summary=has_summary,
        contact_info=has_contact
    )
    
    # 4. Calculate ATS Score
    score = 40  # Base score
    if has_education: score += 10
    if has_experience: score += 10
    if has_projects: score += 10
    if has_skills: score += 10
    if has_summary: score += 5
    if has_contact: score += 5
    if linkedin or github: score += 5
    
    word_count = len(text.split())
    if word_count > 250: score += 5
    
    # Bonus for skill volume
    skill_bonus = min(10, len(extracted_skills))
    score += skill_bonus
    
    # Cap score
    ats_score = min(100, score)
    
    # 5. Improvements Tips
    improvements = []
    if not has_summary:
        improvements.append(ImprovementTip(
            priority="High",
            category="Content",
            message="Add a Professional Summary section at the top of your resume. This introduces you and summarizes your core value in 2-3 sentences."
        ))
    if not has_projects:
        improvements.append(ImprovementTip(
            priority="High",
            category="Content",
            message="Add a Projects section. Focus on showcasing programming projects, websites, or technical challenges you completed, highlighting the tools used."
        ))
    if not has_experience:
        improvements.append(ImprovementTip(
            priority="Medium",
            category="Content",
            message="Consider adding an Experience or Professional History section. If you don't have job experience, include freelance, open-source, or volunteer coding work."
        ))
    if not (linkedin and github):
        improvements.append(ImprovementTip(
            priority="Medium",
            category="Formatting",
            message="Include active links to your LinkedIn profile and GitHub. Recruiters frequently look for live code samples and professional portfolios."
        ))
    if len(extracted_skills) < 5:
        improvements.append(ImprovementTip(
            priority="Medium",
            category="Skills",
            message="Expand your tech stack details. Explicitly list all languages, libraries, tools, and databases you are familiar with to bypass ATS keyword filters."
        ))
        
    # Check for quantitative metrics (numbers, percentages, dollar values)
    metrics_match = len(re.findall(r'\b\d+(?:%|\+|-|k|m|/)?\s', text_lower))
    if metrics_match < 4:
        improvements.append(ImprovementTip(
            priority="High",
            category="Metrics",
            message="Quantify your achievements! Instead of saying 'built websites', say 'developed 3 web apps, reducing page load times by 20% and serving 100+ active users'."
        ))
        
    # Standard quality checklist additions
    improvements.append(ImprovementTip(
        priority="Low",
        category="Formatting",
        message="Keep your layout clean and single-column. Double-column layouts can sometimes confuse ATS resume scanners."
    ))
    
    # 6. Recommended Roles & Skill Gaps
    all_user_skills = {s[0] for s in extracted_skills}
    role_matches = []
    
    for cluster in SKILL_CLUSTERS:
        matching_count = sum(1 for kw in cluster["keywords"] if kw in all_user_skills)
        if matching_count > 0:
            role_matches.append((cluster["role"], matching_count, cluster["keywords"]))
            
    # Sort roles by number of skill matches
    role_matches.sort(key=lambda x: x[1], reverse=True)
    
    recommended_roles = []
    skills_gap = set()
    
    if role_matches:
        # Take up to top 3 roles
        for r_name, m_count, keywords in role_matches[:3]:
            recommended_roles.append(r_name)
            # Gaps are keywords in that cluster the user does NOT have
            gaps = [kw for kw in keywords if kw not in all_user_skills]
            # Convert to display formats
            for gap in gaps[:3]:  # Top 3 missing key skills per role
                display_gap = SKILL_DISPLAY_MAP.get(gap, gap.capitalize())
                skills_gap.add(display_gap)
    else:
        # Default recommendation if no matches found
        recommended_roles = ["Software Engineer Intern", "Web Developer Intern"]
        skills_gap = {"Git", "React", "Python"}
        
    # Generate static summary
    skills_display = tech_list[:4]
    skills_phrase = ", ".join(skills_display) if skills_display else "programming tools"
    summary = f"A motivated aspiring professional with a foundation in {skills_phrase}. The resume showcases key competencies, projects, and learning agility, making them a strong candidate for internships in modern software development."
    if has_experience:
        summary = f"A professional with hands-on experience and a background in {skills_phrase}. Displays specialized project execution, collaborative achievements, and developer competencies tailored for modern technical challenges."
        
    return ResumeAnalysisResponse(
        ats_score=ats_score,
        contact_info=contact_info,
        summary=summary,
        skills_categorized=skills_categorized,
        section_checklist=section_checklist,
        improvements=improvements,
        recommended_roles=recommended_roles,
        skills_gap=sorted(list(skills_gap))
    )
