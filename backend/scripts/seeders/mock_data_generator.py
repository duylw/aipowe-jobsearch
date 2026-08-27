import random
from typing import List, Dict, Any, Tuple
from faker import Faker

fake = Faker()

CATEGORIES = [
    {"name": "Backend Development", "slug": "backend-development"},
    {"name": "Frontend Development", "slug": "frontend-development"},
    {"name": "Full-Stack Engineering", "slug": "fullstack-engineering"},
    {"name": "AI & Machine Learning", "slug": "ai-machine-learning"},
    {"name": "DevOps & Cloud Infrastructure", "slug": "devops-cloud"},
    {"name": "Data Engineering & Analytics", "slug": "data-engineering"},
    {"name": "Mobile App Development", "slug": "mobile-development"},
    {"name": "Search & Distributed Systems", "slug": "search-distributed-systems"},
    {"name": "Cybersecurity & InfoSec", "slug": "cybersecurity"},
    {"name": "QA & Software Testing", "slug": "qa-testing"}
]

SKILLS_BY_CATEGORY = {
    "Backend": ["Python", "FastAPI", "Django", "Go", "Java", "Spring Boot", "Node.js", "Rust", "C#", ".NET", "Ruby on Rails"],
    "Frontend": ["React", "TypeScript", "JavaScript", "Vue.js", "Next.js", "HTML5", "CSS3", "TailwindCSS", "Redux", "Angular"],
    "Database & Cache": ["PostgreSQL", "MongoDB", "Redis", "MySQL", "Cassandra", "DynamoDB"],
    "Search Engine": ["Apache Solr", "Elasticsearch", "OpenSearch", "Lucene", "Meilisearch"],
    "DevOps & Cloud": ["Docker", "Kubernetes", "AWS", "GCP", "Azure", "Terraform", "CI/CD", "GitHub Actions", "Linux", "Nginx"],
    "AI & Data": ["PyTorch", "TensorFlow", "Scikit-Learn", "LangChain", "LLMs", "RAG", "Vector Search", "Pandas", "Apache Spark", "Kafka"]
}

LOCATIONS = [
    "Ho Chi Minh",
    "Tokyo",
    "Hanoi",
    "Da Nang",
    "Remote",
    "Singapore"
]

EXPERIENCE_LEVELS = ["Junior", "Mid-Level", "Senior", "Lead", "Architect"]
EMPLOYMENT_TYPES = ["Full-time", "Contract", "Part-time"]

TITLE_TEMPLATES = [
    "{level} {tech} Developer",
    "{level} {tech} Engineer",
    "{level} Full-Stack Developer ({tech} + {tech2})",
    "{level} {tech} System Architect",
    "{level} DevOps Engineer ({tech})",
    "{level} AI & Search Platform Specialist ({tech})",
    "{level} Data Engineer ({tech} & {tech2})",
    "Lead {tech} Software Engineer"
]

SAMPLE_COMPANIES = [
    "ZIGExN VeNtura", "Tokyo Tech Labs", "CyberMatrix Innovations", "Nexus Global Media",
    "DataPulse Analytics", "ByteWave Interactive", "VinTech Systems", "CloudScale Networks",
    "SolrSearch Intelligence", "AlphaDev Vietnam", "AeroTech Digital", "Kobe AI Solutions",
    "Zenith Software Group", "OmniChannel Tech", "NovaLogic Systems", "PrimeStack Japan"
]

def get_salary_range(experience_level: str) -> Tuple[int, int]:
    if experience_level == "Junior":
        min_s = random.randint(600, 1000)
        max_s = min_s + random.randint(300, 700)
    elif experience_level == "Mid-Level":
        min_s = random.randint(1200, 2000)
        max_s = min_s + random.randint(500, 1000)
    elif experience_level == "Senior":
        min_s = random.randint(2200, 3500)
        max_s = min_s + random.randint(800, 1500)
    elif experience_level == "Lead":
        min_s = random.randint(3200, 4800)
        max_s = min_s + random.randint(1000, 2000)
    else:  # Architect
        min_s = random.randint(4500, 6500)
        max_s = min_s + random.randint(1500, 3000)
    return min_s, max_s

def generate_job_description(title: str, tech_list: List[str], location: str, level: str) -> Tuple[str, str]:
    tech_str = ", ".join(tech_list)
    description = (
        f"We are seeking an outstanding {title} to join our high-performing engineering team in {location}. "
        f"In this role, you will design, develop, and optimize mission-critical software systems using modern technologies including {tech_str}. "
        f"You will collaborate closely with product managers, data scientists, and DevOps engineers to deliver high-throughput, low-latency applications."
    )
    requirements = (
        f"- {random.randint(1, 8)}+ years of professional experience in software engineering.\n"
        f"- Deep expertise in {tech_str}.\n"
        f"- Solid understanding of Clean Architecture, MVC, OOP principles, and automated testing.\n"
        f"- Experience with database optimization, indexing strategies, and caching patterns.\n"
        f"- Strong analytical thinking, problem-solving mindset, and teamwork skills."
    )
    return description, requirements
