import re

TECH_SKILLS = {
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "ruby", "php", "swift", "go", "rust", "kotlin", "scala", "shell", "bash", "powershell", "perl", "r", "sql", "html", "css", "matlab", "sas", "cobol", "fortran", "assembly",
    # Frontend
    "react", "next.js", "nextjs", "vue", "vuejs", "angular", "svelte", "tailwind", "tailwindcss", "bootstrap", "sass", "less", "webpack", "vite", "redux", "graphql", "jquery", "html5", "css3", "material-ui", "mui", "shadcn",
    # Backend / Frameworks
    "node.js", "nodejs", "express", "expressjs", "fastapi", "django", "flask", "spring boot", "spring", "asp.net", "dotnet", "laravel", "symfony", "ruby on rails", "rails", "nest.js", "nestjs", "gin", "fiber", "phoenix",
    # Cloud & DevOps
    "aws", "amazon web services", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s", "jenkins", "terraform", "ansible", "ci/cd", "github actions", "git", "github", "gitlab", "bitbucket", "linux", "unix", "nginx", "apache", "prometheus", "grafana",
    # Databases
    "postgresql", "postgres", "mysql", "mongodb", "redis", "sqlite", "oracle", "mariadb", "dynamodb", "cassandra", "elasticsearch", "neo4j", "firebase", "supabase",
    # Data & AI / ML
    "pandas", "numpy", "scikit-learn", "sklearn", "tensorflow", "pytorch", "keras", "opencv", "spark", "hadoop", "tableau", "power bi", "powerbi", "excel", "data analysis", "data science", "machine learning", "deep learning", "nlp", "computer vision",
    # Methodologies / Design / Tools
    "figma", "scrum", "agile", "jira", "confluence", "trello", "jest", "cypress", "selenium", "playwright", "junit", "mocha", "chai", "postman"
}

SKILL_DISPLAY_MAP = {
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "java": "Java",
    "c++": "C++",
    "c#": "C#",
    "ruby": "Ruby",
    "php": "PHP",
    "swift": "Swift",
    "go": "Go",
    "rust": "Rust",
    "kotlin": "Kotlin",
    "scala": "Scala",
    "shell": "Shell",
    "bash": "Bash",
    "powershell": "PowerShell",
    "perl": "Perl",
    "r": "R",
    "sql": "SQL",
    "html": "HTML",
    "css": "CSS",
    "matlab": "MATLAB",
    "sas": "SAS",
    "cobol": "COBOL",
    "fortran": "Fortran",
    "assembly": "Assembly",
    "react": "React",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "angular": "Angular",
    "svelte": "Svelte",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "bootstrap": "Bootstrap",
    "sass": "Sass",
    "less": "Less",
    "webpack": "Webpack",
    "vite": "Vite",
    "redux": "Redux",
    "graphql": "GraphQL",
    "jquery": "jQuery",
    "html5": "HTML5",
    "css3": "CSS3",
    "material-ui": "Material-UI",
    "mui": "Material-UI",
    "shadcn": "shadcn/ui",
    "node.js": "Node.js",
    "nodejs": "Node.js",
    "express": "Express",
    "expressjs": "Express",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "spring boot": "Spring Boot",
    "spring": "Spring",
    "asp.net": "ASP.NET",
    "dotnet": ".NET",
    "laravel": "Laravel",
    "symfony": "Symfony",
    "ruby on rails": "Ruby on Rails",
    "rails": "Ruby on Rails",
    "nest.js": "NestJS",
    "nestjs": "NestJS",
    "gin": "Gin",
    "fiber": "Fiber",
    "phoenix": "Phoenix",
    "aws": "AWS",
    "amazon web services": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "google cloud": "GCP",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "jenkins": "Jenkins",
    "terraform": "Terraform",
    "ansible": "Ansible",
    "ci/cd": "CI/CD",
    "github actions": "GitHub Actions",
    "git": "Git",
    "github": "GitHub",
    "gitlab": "GitLab",
    "bitbucket": "BitBucket",
    "linux": "Linux",
    "unix": "Unix",
    "nginx": "Nginx",
    "apache": "Apache",
    "prometheus": "Prometheus",
    "grafana": "Grafana",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mysql": "MySQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "sqlite": "SQLite",
    "oracle": "Oracle DB",
    "mariadb": "MariaDB",
    "dynamodb": "DynamoDB",
    "cassandra": "Cassandra",
    "elasticsearch": "Elasticsearch",
    "neo4j": "Neo4j",
    "firebase": "Firebase",
    "supabase": "Supabase",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scikit-learn": "Scikit-Learn",
    "sklearn": "Scikit-Learn",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "keras": "Keras",
    "opencv": "OpenCV",
    "spark": "Apache Spark",
    "hadoop": "Hadoop",
    "tableau": "Tableau",
    "power bi": "Power BI",
    "powerbi": "Power BI",
    "excel": "Excel",
    "data analysis": "Data Analysis",
    "data science": "Data Science",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "nlp": "NLP",
    "computer vision": "Computer Vision",
    "figma": "Figma",
    "scrum": "Scrum",
    "agile": "Agile",
    "jira": "Jira",
    "confluence": "Confluence",
    "trello": "Trello",
    "jest": "Jest",
    "cypress": "Cypress",
    "selenium": "Selenium",
    "playwright": "Playwright",
    "junit": "JUnit",
    "mocha": "Mocha",
    "chai": "Chai",
    "postman": "Postman"
}

SYNONYMS = {
    # Version Control
    "git": {"git", "github", "gitlab", "bitbucket", "version control", "vcs"},
    "version control": {"git", "github", "gitlab", "bitbucket", "version control", "vcs"},
    # Agile / Scrum
    "agile": {"agile", "scrum", "kanban", "sprints", "jira", "trello"},
    "scrum": {"agile", "scrum", "kanban", "sprints", "jira", "trello"},
    # Databases
    "sql": {"sql", "mysql", "postgresql", "postgres", "sqlite", "oracle", "mariadb", "relational database"},
    "relational database": {"sql", "mysql", "postgresql", "postgres", "sqlite", "oracle", "mariadb", "relational database"},
    "nosql": {"nosql", "mongodb", "redis", "cassandra", "dynamodb", "neo4j", "firebase", "document store"},
    # Machine Learning / AI
    "machine learning": {"machine learning", "ml", "deep learning", "dl", "artificial intelligence", "ai", "nlp", "computer vision", "neural networks"},
    "artificial intelligence": {"machine learning", "ml", "deep learning", "dl", "artificial intelligence", "ai", "nlp", "computer vision", "neural networks"},
    # Web Development
    "web development": {"html", "css", "javascript", "typescript", "frontend", "backend", "web development", "web dev"},
    # Project Management
    "project management": {"project management", "project coordination", "pm", "product management", "jira", "confluence"}
}

SKILL_CATEGORIES = {
    # Technical Skills (50% weight)
    "python": "technical", "javascript": "technical", "typescript": "technical", "java": "technical",
    "c++": "technical", "c#": "technical", "ruby": "technical", "php": "technical", "swift": "technical",
    "go": "technical", "rust": "technical", "kotlin": "technical", "scala": "technical", "shell": "technical",
    "bash": "technical", "powershell": "technical", "perl": "technical", "r": "technical", "sql": "technical",
    "html": "technical", "css": "technical", "matlab": "technical", "sas": "technical", "cobol": "technical",
    "fortran": "technical", "assembly": "technical",
    "react": "technical", "next.js": "technical", "nextjs": "technical", "vue": "technical", "vuejs": "technical",
    "angular": "technical", "svelte": "technical", "tailwind": "technical", "tailwindcss": "technical",
    "bootstrap": "technical", "sass": "technical", "less": "technical", "webpack": "technical", "vite": "technical",
    "redux": "technical", "graphql": "technical", "jquery": "technical", "html5": "technical", "css3": "technical",
    "material-ui": "technical", "mui": "technical", "shadcn": "technical",
    "node.js": "technical", "nodejs": "technical", "express": "technical", "expressjs": "technical",
    "fastapi": "technical", "django": "technical", "flask": "technical", "spring boot": "technical",
    "spring": "technical", "asp.net": "technical", "dotnet": "technical", "laravel": "technical",
    "symfony": "technical", "ruby on rails": "technical", "rails": "technical", "nest.js": "technical",
    "nestjs": "technical", "gin": "technical", "fiber": "technical", "phoenix": "technical",
    "aws": "technical", "amazon web services": "technical", "azure": "technical", "gcp": "technical",
    "google cloud": "technical", "docker": "technical", "kubernetes": "technical", "k8s": "technical",
    "jenkins": "technical", "terraform": "technical", "ansible": "technical", "nginx": "technical",
    "apache": "technical", "prometheus": "technical", "grafana": "technical",
    "postgresql": "technical", "postgres": "technical", "mysql": "technical", "mongodb": "technical",
    "redis": "technical", "sqlite": "technical", "oracle": "technical", "mariadb": "technical",
    "dynamodb": "technical", "cassandra": "technical", "elasticsearch": "technical", "neo4j": "technical",
    "firebase": "technical", "supabase": "technical",

    # Work / Operational Skills (30% weight)
    "git": "work", "github": "work", "gitlab": "work", "bitbucket": "work", "ci/cd": "work",
    "github actions": "work", "linux": "work", "unix": "work",
    "scrum": "work", "agile": "work", "jira": "work", "confluence": "work", "trello": "work",
    "jest": "work", "cypress": "work", "selenium": "work", "playwright": "work", "junit": "work",
    "mocha": "work", "chai": "work", "postman": "work", "testing": "work", "unit testing": "work",
    "version control": "work",

    # Resume / Soft Skills / Domain Competencies (20% weight)
    "figma": "resume", "pandas": "resume", "numpy": "resume", "scikit-learn": "resume", "sklearn": "resume",
    "tensorflow": "resume", "pytorch": "resume", "keras": "resume", "opencv": "resume", "spark": "resume",
    "hadoop": "resume", "tableau": "resume", "power bi": "resume", "powerbi": "resume", "excel": "resume",
    "data analysis": "resume", "data science": "resume", "machine learning": "resume", "deep learning": "resume",
    "nlp": "resume", "computer vision": "resume", "problem solving": "resume", "technical writing": "resume",
    "communication": "resume", "teamwork": "resume", "leadership": "resume"
}

def extract_skills_from_text(text: str) -> set[str]:
    """Extract known technical skills from text using boundary-safe regex matching."""
    if not text:
        return set()
    text_lower = f" {text.lower()} "
    cleaned = re.sub(r'[\(\)\[\]\{\}\,\;\:\!\?\n\r\t\/]', ' ', text_lower)
    
    found = set()
    for skill in TECH_SKILLS:
        escaped = re.escape(skill)
        pattern = r'(?<![a-zA-Z0-9_])' + escaped + r'(?![a-zA-Z0-9_])'
        if re.search(pattern, cleaned):
            display_name = SKILL_DISPLAY_MAP.get(skill, skill.capitalize())
            found.add(display_name)
    return found

def check_skill_match(user_skills_set: set[str], required_skill: str) -> bool:
    """Check if the user possesses the required skill, either exactly or via synonyms."""
    req_lower = required_skill.lower().strip()
    
    user_lower_set = {u.lower().strip() for u in user_skills_set}
    if req_lower in user_lower_set:
        return True
        
    for user_skill in user_skills_set:
        us_lower = user_skill.lower().strip()
        for group in SYNONYMS.values():
            if us_lower in group and req_lower in group:
                return True
    return False

def calculate_comprehensive_match(user_profile: dict, required_skills: set[str]) -> dict:
    """Perform a weighted, synonym-aware match across three skill categories."""
    req_tech = set()
    req_work = set()
    req_resume = set()
    
    for req in required_skills:
        req_clean = req.lower().strip()
        cat = SKILL_CATEGORIES.get(req_clean, "technical")
        if cat == "technical":
            req_tech.add(req)
        elif cat == "work":
            req_work.add(req)
        elif cat == "resume":
            req_resume.add(req)
            
    user_tech = set(user_profile.get("technical_skills", []))
    user_work = set(user_profile.get("work_skills", []))
    user_resume = set(user_profile.get("resume_skills", []))
    
    def calc_category_match(user_set, req_set):
        if not req_set:
            has_any_skills = any(len(user_profile[k]) > 0 for k in user_profile)
            return 100 if has_any_skills else 0
            
        matched = {r for r in req_set if check_skill_match(user_set, r)}
        return round((len(matched) / len(req_set)) * 100)
        
    score_tech = calc_category_match(user_tech, req_tech)
    score_work = calc_category_match(user_work, req_work)
    score_resume = calc_category_match(user_resume, req_resume)
    
    overall_score = (0.50 * score_tech) + (0.30 * score_work) + (0.20 * score_resume)
    
    missing_tech = [r for r in req_tech if not check_skill_match(user_tech, r)]
    missing_work = [r for r in req_work if not check_skill_match(user_work, r)]
    missing_resume = [r for r in req_resume if not check_skill_match(user_resume, r)]
    
    critical_gaps = sorted(missing_tech) + sorted(missing_work) + sorted(missing_resume)
    
    return {
        "overall_match_percentage": min(100, max(0, round(overall_score))),
        "category_breakdown": {
            "technical": score_tech,
            "work": score_work,
            "resume": score_resume
        },
        "missing_critical_skills": critical_gaps
    }

def match_user_skills(user_skills: list[str], job_title: str, job_description: str) -> dict:
    """Compare user flat skills list against internship requirements using categories and weights."""
    user_profile = {
        "technical_skills": [],
        "work_skills": [],
        "resume_skills": []
    }
    
    for skill in user_skills:
        skill_clean = skill.strip().lower()
        cat = SKILL_CATEGORIES.get(skill_clean, "technical")
        if cat == "technical":
            user_profile["technical_skills"].append(skill)
        elif cat == "work":
            user_profile["work_skills"].append(skill)
        elif cat == "resume":
            user_profile["resume_skills"].append(skill)
            
    job_text = f"{job_title}\n{job_description}"
    required = extract_skills_from_text(job_text)
    
    if not required:
        return {
            "match_score": 0,
            "matching_skills": [],
            "missing_skills": []
        }
        
    match_res = calculate_comprehensive_match(user_profile, required)
    
    all_user_set = set(user_skills)
    matching_skills = [r for r in required if check_skill_match(all_user_set, r)]
    missing_skills = [r for r in required if not check_skill_match(all_user_set, r)]
    
    return {
        "match_score": match_res["overall_match_percentage"],
        "matching_skills": sorted(matching_skills),
        "missing_skills": sorted(missing_skills)
    }
