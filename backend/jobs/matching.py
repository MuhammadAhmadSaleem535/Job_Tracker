
import re
import math
from collections import Counter

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


# ============================================================
# SKILL AND REQUIREMENT DATABASE
# ============================================================
# job_aliases:
#   Detects whether a requirement exists in the job description.
#
# full_aliases:
#   Evidence that the candidate has directly performed the task.
#
# partial_aliases:
#   Related or transferable experience that provides partial evidence.
#
# Weights:
#   More important requirements contribute more to the final score.

SKILL_RULES = [

    # ========================================================
    # DIGITAL MARKETING
    # ========================================================

    {
        "label": "Digital marketing strategy",
        "weight": 3,
        "job_aliases": [
            "digital marketing",
            "digital marketing strategy",
            "online marketing",
            "marketing strategy",
            "digital campaigns",
            "online campaigns",
            "digital promotion",
            "online promotion",
            "digital growth",
            "marketing initiatives",
        ],
        "full_aliases": [
            "digital marketing strategy",
            "digital marketing campaigns",
            "online marketing strategy",
            "digital marketing",
            "online marketing",
            "marketing campaigns",
            "marketing strategy",
            "digital promotion",
        ],
        "partial_aliases": [
            "marketing",
            "marketing initiatives",
            "promotional campaigns",
            "market research",
            "competitor analysis",
            "business growth",
        ],
    },

    {
        "label": "Social media management",
        "weight": 3,
        "job_aliases": [
            "social media",
            "social media platforms",
            "social networking platforms",
            "social channels",
            "social media management",
            "social media marketing",
            "manage social platforms",
            "manage social accounts",
            "online communities",
        ],
        "full_aliases": [
            "social media management",
            "social media marketing",
            "managed social media",
            "social media platforms",
            "social media accounts",
            "social media campaigns",
            "content scheduling",
            "community management",
        ],
        "partial_aliases": [
            "social media",
            "online platforms",
            "digital platforms",
            "content management",
            "audience communication",
            "online engagement",
        ],
    },

    {
        "label": "Marketing content creation",
        "weight": 3,
        "job_aliases": [
            "marketing content",
            "marketing materials",
            "content creation",
            "create content",
            "content development",
            "content production",
            "promotional content",
            "advertising content",
            "content strategy",
            "content optimization",
            "optimize content",
        ],
        "full_aliases": [
            "content creation",
            "content development",
            "content production",
            "marketing content",
            "promotional content",
            "content strategy",
            "content writing",
            "copywriting",
            "content optimization",
            "content marketing",
        ],
        "partial_aliases": [
            "presentation creation",
            "prepare presentations",
            "document preparation",
            "written communication",
            "professional correspondence",
            "report preparation",
            "graphic design",
            "writing",
        ],
    },

    {
        "label": "Campaign management",
        "weight": 3,
        "job_aliases": [
            "campaign management",
            "marketing campaigns",
            "promotional campaigns",
            "advertising campaigns",
            "campaign planning",
            "plan campaigns",
            "campaign execution",
            "execute campaigns",
            "campaign optimization",
            "manage campaigns",
        ],
        "full_aliases": [
            "campaign management",
            "managed campaigns",
            "marketing campaigns",
            "advertising campaigns",
            "promotional campaigns",
            "campaign planning",
            "campaign execution",
            "campaign optimization",
        ],
        "partial_aliases": [
            "project coordination",
            "project planning",
            "event planning",
            "task coordination",
            "project support",
            "scheduling",
            "marketing research",
        ],
    },

    {
        "label": "Campaign performance analysis",
        "weight": 3,
        "job_aliases": [
            "campaign performance",
            "monitor campaign performance",
            "campaign analytics",
            "marketing analytics",
            "marketing performance",
            "performance monitoring",
            "track campaign results",
            "campaign reporting",
            "measure campaign results",
            "campaign metrics",
            "marketing metrics",
        ],
        "full_aliases": [
            "campaign performance analysis",
            "marketing analytics",
            "campaign analytics",
            "campaign reporting",
            "marketing performance",
            "advertising analytics",
            "campaign metrics",
            "conversion tracking",
            "google analytics",
            "performance marketing",
        ],
        "partial_aliases": [
            "kpi tracking",
            "performance tracking",
            "performance reporting",
            "data analysis",
            "report preparation",
            "spreadsheet management",
            "business reporting",
            "performance indicators",
            "data monitoring",
            "reporting",
        ],
    },

    {
        "label": "Audience engagement",
        "weight": 2,
        "job_aliases": [
            "audience engagement",
            "increase engagement",
            "customer engagement",
            "user engagement",
            "community engagement",
            "audience interaction",
            "customer interaction",
            "engage audiences",
            "engagement rates",
        ],
        "full_aliases": [
            "audience engagement",
            "customer engagement",
            "community engagement",
            "social media engagement",
            "user engagement",
            "audience interaction",
            "customer interaction",
            "community management",
        ],
        "partial_aliases": [
            "client relations",
            "customer relations",
            "customer communication",
            "stakeholder communication",
            "client communication",
            "respond to inquiries",
            "customer support",
            "communication skills",
        ],
    },

    {
        "label": "Brand management",
        "weight": 2,
        "job_aliases": [
            "brand management",
            "brand presence",
            "brand awareness",
            "brand consistency",
            "brand identity",
            "brand positioning",
            "brand development",
            "strengthen brand",
            "brand image",
        ],
        "full_aliases": [
            "brand management",
            "brand awareness",
            "brand positioning",
            "brand identity",
            "brand development",
            "brand consistency",
            "brand strategy",
            "brand promotion",
        ],
        "partial_aliases": [
            "marketing strategy",
            "competitor positioning",
            "market positioning",
            "business communication",
            "promotional activities",
            "market research",
        ],
    },

    {
        "label": "SEO and online visibility",
        "weight": 2,
        "job_aliases": [
            "search engine optimization",
            "seo",
            "search rankings",
            "organic traffic",
            "website traffic",
            "online visibility",
            "search engine marketing",
            "sem",
            "keyword research",
        ],
        "full_aliases": [
            "search engine optimization",
            "seo",
            "keyword research",
            "google search console",
            "organic search",
            "search engine marketing",
            "sem",
            "on page seo",
            "off page seo",
        ],
        "partial_aliases": [
            "website management",
            "website analytics",
            "web content",
            "content optimization",
            "online marketing",
            "digital platforms",
        ],
    },

    {
        "label": "Advertising and paid campaigns",
        "weight": 2,
        "job_aliases": [
            "paid advertising",
            "online advertising",
            "digital advertising",
            "paid campaigns",
            "google ads",
            "facebook ads",
            "meta ads",
            "advertising strategy",
            "ad campaigns",
            "paid media",
        ],
        "full_aliases": [
            "google ads",
            "facebook ads",
            "meta ads",
            "paid advertising",
            "paid media",
            "digital advertising",
            "online advertising",
            "ppc",
            "pay per click",
            "ad campaign management",
        ],
        "partial_aliases": [
            "promotional campaigns",
            "marketing campaigns",
            "campaign planning",
            "marketing research",
            "advertising",
        ],
    },

    {
        "label": "Lead generation and conversions",
        "weight": 2,
        "job_aliases": [
            "lead generation",
            "generate leads",
            "conversion optimization",
            "increase conversions",
            "conversion rates",
            "customer acquisition",
            "sales funnel",
            "marketing funnel",
            "generate customers",
        ],
        "full_aliases": [
            "lead generation",
            "conversion optimization",
            "conversion rate optimization",
            "customer acquisition",
            "sales funnel",
            "marketing funnel",
            "lead management",
            "lead nurturing",
        ],
        "partial_aliases": [
            "sales support",
            "client relations",
            "customer relations",
            "market research",
            "customer analysis",
            "business development",
        ],
    },

    # ========================================================
    # BUSINESS OPERATIONS AND ADMINISTRATION
    # ========================================================

    {
        "label": "Business operations",
        "weight": 2,
        "job_aliases": [
            "business operations",
            "daily operations",
            "day to day operations",
            "operational activities",
            "business activities",
            "operational management",
            "business processes",
            "workflow management",
        ],
        "full_aliases": [
            "business operations",
            "operational management",
            "daily operations",
            "business processes",
            "operations management",
            "workflow management",
            "operational activities",
        ],
        "partial_aliases": [
            "administrative support",
            "process coordination",
            "project coordination",
            "task management",
            "workflow improvement",
            "office administration",
        ],
    },

    {
        "label": "Process improvement",
        "weight": 2,
        "job_aliases": [
            "process improvement",
            "improve processes",
            "workflow improvement",
            "improve workflows",
            "operational efficiency",
            "improve efficiency",
            "process optimization",
            "optimize processes",
            "identify process gaps",
            "continuous improvement",
        ],
        "full_aliases": [
            "process improvement",
            "workflow improvement",
            "process optimization",
            "continuous improvement",
            "operational efficiency",
            "business process improvement",
            "improve workflows",
            "process analysis",
        ],
        "partial_aliases": [
            "identify process gaps",
            "recommend improvements",
            "efficiency improvements",
            "problem solving",
            "workflow management",
            "operations support",
            "performance improvement",
        ],
    },

    {
        "label": "Administrative support",
        "weight": 1,
        "job_aliases": [
            "administrative support",
            "administrative tasks",
            "office administration",
            "administrative activities",
            "office support",
            "clerical duties",
            "general administration",
        ],
        "full_aliases": [
            "administrative support",
            "office administration",
            "administrative tasks",
            "administrative activities",
            "clerical duties",
            "office management",
        ],
        "partial_aliases": [
            "document preparation",
            "record keeping",
            "data entry",
            "scheduling",
            "meeting coordination",
            "maintain records",
        ],
    },

    {
        "label": "Reporting and documentation",
        "weight": 2,
        "job_aliases": [
            "report preparation",
            "prepare reports",
            "reporting",
            "documentation",
            "maintain records",
            "technical documentation",
            "business reports",
            "management reports",
            "document activities",
        ],
        "full_aliases": [
            "report preparation",
            "prepare reports",
            "report writing",
            "business reporting",
            "technical documentation",
            "maintain records",
            "documentation",
            "management reporting",
        ],
        "partial_aliases": [
            "spreadsheets",
            "spreadsheet management",
            "data entry",
            "meeting notes",
            "project documentation",
            "record keeping",
            "document preparation",
        ],
    },

    {
        "label": "Data analysis",
        "weight": 2,
        "job_aliases": [
            "data analysis",
            "analyze data",
            "analyse data",
            "data analytics",
            "analyze business data",
            "business analysis",
            "data interpretation",
            "statistical analysis",
            "analyze trends",
        ],
        "full_aliases": [
            "data analysis",
            "data analytics",
            "business analysis",
            "statistical analysis",
            "data interpretation",
            "data visualization",
            "excel analysis",
            "analyze datasets",
        ],
        "partial_aliases": [
            "kpi tracking",
            "spreadsheet management",
            "report preparation",
            "performance indicators",
            "market research",
            "business performance analysis",
        ],
    },

    {
        "label": "Project coordination",
        "weight": 2,
        "job_aliases": [
            "project coordination",
            "coordinate projects",
            "project management",
            "project planning",
            "project execution",
            "project delivery",
            "project support",
            "manage projects",
            "track project progress",
        ],
        "full_aliases": [
            "project management",
            "project coordination",
            "project planning",
            "project execution",
            "project delivery",
            "managed projects",
            "coordinate projects",
        ],
        "partial_aliases": [
            "task tracking",
            "scheduling",
            "meeting coordination",
            "action items",
            "deadline management",
            "team coordination",
            "project documentation",
        ],
    },

    # ========================================================
    # COLLABORATION AND COMMUNICATION
    # ========================================================

    {
        "label": "Collaboration",
        "weight": 2,
        "job_aliases": [
            "collaborate",
            "collaboration",
            "work with teams",
            "work across teams",
            "cross functional",
            "teamwork",
            "coordinate with teams",
            "coordinate with colleagues",
            "work with colleagues",
            "collaborative environment",
            "team members",
        ],
        "full_aliases": [
            "cross functional collaboration",
            "cross functional teams",
            "team collaboration",
            "collaborate with teams",
            "worked across teams",
            "collaborated with",
            "teamwork",
            "worked with colleagues",
            "interdepartmental coordination",
        ],
        "partial_aliases": [
            "internal teams",
            "team members",
            "stakeholder coordination",
            "coordinate with",
            "colleague communication",
            "team coordination",
            "worked with",
            "work across teams",
            "meeting coordination",
        ],
    },

    {
        "label": "Communication",
        "weight": 2,
        "job_aliases": [
            "communication",
            "communicate",
            "client communication",
            "customer communication",
            "stakeholder communication",
            "written communication",
            "verbal communication",
            "professional correspondence",
            "respond to inquiries",
            "handle inquiries",
        ],
        "full_aliases": [
            "communication skills",
            "written communication",
            "verbal communication",
            "client communication",
            "customer communication",
            "stakeholder communication",
            "professional correspondence",
            "business communication",
        ],
        "partial_aliases": [
            "client relations",
            "customer relations",
            "respond to inquiries",
            "prepare presentations",
            "meeting coordination",
            "team coordination",
            "worked with clients",
        ],
    },

    {
        "label": "Stakeholder management",
        "weight": 2,
        "job_aliases": [
            "stakeholder management",
            "stakeholder coordination",
            "manage stakeholders",
            "stakeholder relationships",
            "client relationships",
            "vendor relationships",
            "external partners",
            "internal stakeholders",
        ],
        "full_aliases": [
            "stakeholder management",
            "stakeholder coordination",
            "stakeholder relationships",
            "client relationship management",
            "vendor management",
            "partner management",
        ],
        "partial_aliases": [
            "client relations",
            "vendor coordination",
            "customer relations",
            "team coordination",
            "professional correspondence",
            "communicate with clients",
        ],
    },

    # ========================================================
    # IT SUPPORT AND INFRASTRUCTURE
    # ========================================================

    {
        "label": "Technical support",
        "weight": 3,
        "job_aliases": [
            "technical support",
            "it support",
            "technology support",
            "user support",
            "help desk",
            "helpdesk",
            "service desk",
            "technical assistance",
            "support users",
            "support staff",
        ],
        "full_aliases": [
            "technical support",
            "it support",
            "help desk",
            "helpdesk",
            "service desk",
            "user support",
            "desktop support",
            "technical assistance",
            "end user support",
        ],
        "partial_aliases": [
            "customer support",
            "troubleshooting",
            "issue resolution",
            "software support",
            "hardware support",
            "user assistance",
        ],
    },

    {
        "label": "Hardware troubleshooting",
        "weight": 2,
        "job_aliases": [
            "hardware troubleshooting",
            "troubleshoot hardware",
            "hardware issues",
            "hardware problems",
            "computer hardware",
            "hardware related issues",
            "hardware maintenance",
            "pc maintenance",
            "computer diagnostics",
            "hardware diagnostics",
            "hardware",
        ],
        "full_aliases": [
            "hardware troubleshooting",
            "troubleshoot hardware",
            "hardware diagnostics",
            "computer diagnostics",
            "pc troubleshooting",
            "hardware maintenance",
            "computer hardware repair",
            "pc repair",
        ],
        "partial_aliases": [
            "hardware",
            "computer systems",
            "pc assembly",
            "peripheral setup",
            "printer setup",
            "computer maintenance",
        ],
    },

    {
        "label": "Software troubleshooting",
        "weight": 2,
        "job_aliases": [
            "software troubleshooting",
            "troubleshoot software",
            "software issues",
            "software problems",
            "software related issues",
            "application troubleshooting",
            "software support",
            "software errors",
            "software",
        ],
        "full_aliases": [
            "software troubleshooting",
            "troubleshoot software",
            "application troubleshooting",
            "software diagnostics",
            "software support",
            "debugging software",
            "resolve software issues",
        ],
        "partial_aliases": [
            "software",
            "application support",
            "software installation",
            "debugging",
            "testing",
            "application development",
        ],
    },

    {
        "label": "Network troubleshooting",
        "weight": 2,
        "job_aliases": [
            "network troubleshooting",
            "troubleshoot networks",
            "troubleshoot network",
            "network issues",
            "network problems",
            "network related issues",
            "network support",
            "network maintenance",
            "computer networks",
            "network",
        ],
        "full_aliases": [
            "network troubleshooting",
            "network diagnostics",
            "network support",
            "troubleshoot networks",
            "tcp ip",
            "dns configuration",
            "dhcp configuration",
            "lan troubleshooting",
            "wifi troubleshooting",
        ],
        "partial_aliases": [
            "network",
            "tcp ip",
            "dns",
            "dhcp",
            "wifi",
            "lan",
            "internet connectivity",
            "network configuration",
        ],
    },

    {
        "label": "System configuration",
        "weight": 2,
        "job_aliases": [
            "system configuration",
            "system configurations",
            "configure systems",
            "system setup",
            "computer setup",
            "system administration",
            "configure computers",
            "operating system configuration",
            "windows administration",
        ],
        "full_aliases": [
            "system configuration",
            "system configurations",
            "system administration",
            "windows administration",
            "computer configuration",
            "system setup",
            "operating system configuration",
        ],
        "partial_aliases": [
            "computer setup",
            "software configuration",
            "windows",
            "linux",
            "operating systems",
            "computer maintenance",
        ],
    },

    {
        "label": "Software installation",
        "weight": 2,
        "job_aliases": [
            "software installation",
            "software installations",
            "install software",
            "install applications",
            "application installation",
            "software deployment",
            "application deployment",
            "installing programs",
        ],
        "full_aliases": [
            "software installation",
            "install software",
            "application installation",
            "software deployment",
            "application deployment",
            "install applications",
        ],
        "partial_aliases": [
            "software configuration",
            "system setup",
            "computer setup",
            "application support",
        ],
    },

    {
        "label": "IT infrastructure",
        "weight": 2,
        "job_aliases": [
            "it infrastructure",
            "technology infrastructure",
            "network infrastructure",
            "computer infrastructure",
            "maintain infrastructure",
            "infrastructure management",
            "server management",
            "it systems",
        ],
        "full_aliases": [
            "it infrastructure",
            "technology infrastructure",
            "network infrastructure",
            "infrastructure management",
            "server administration",
            "server management",
            "it systems administration",
        ],
        "partial_aliases": [
            "computer networks",
            "network configuration",
            "hardware maintenance",
            "system administration",
            "computer systems",
            "it operations",
        ],
    },

    {
        "label": "System monitoring",
        "weight": 2,
        "job_aliases": [
            "system monitoring",
            "monitor systems",
            "monitor system performance",
            "system performance",
            "performance monitoring",
            "server monitoring",
            "network monitoring",
            "infrastructure monitoring",
            "monitor system health",
        ],
        "full_aliases": [
            "system monitoring",
            "server monitoring",
            "network monitoring",
            "infrastructure monitoring",
            "system performance monitoring",
            "performance monitoring",
        ],
        "partial_aliases": [
            "performance tracking",
            "system maintenance",
            "data monitoring",
            "kpi tracking",
            "monitoring",
        ],
    },

    {
        "label": "IT security",
        "weight": 2,
        "job_aliases": [
            "it security",
            "information security",
            "cybersecurity",
            "cyber security",
            "secure computing environment",
            "computer security",
            "network security",
            "data security",
            "security policies",
            "system security",
        ],
        "full_aliases": [
            "cybersecurity",
            "cyber security",
            "information security",
            "it security",
            "network security",
            "computer security",
            "security administration",
            "security policies",
        ],
        "partial_aliases": [
            "data protection",
            "user account management",
            "access control",
            "system administration",
            "secure environment",
        ],
    },

    {
        "label": "Issue resolution",
        "weight": 2,
        "job_aliases": [
            "issue resolution",
            "resolve issues",
            "resolve problems",
            "problem resolution",
            "troubleshooting",
            "diagnose problems",
            "diagnose issues",
            "incident management",
            "incident resolution",
            "technical queries",
        ],
        "full_aliases": [
            "issue resolution",
            "problem resolution",
            "incident management",
            "incident resolution",
            "troubleshooting",
            "diagnose problems",
            "resolve technical issues",
            "technical problem solving",
        ],
        "partial_aliases": [
            "problem solving",
            "debugging",
            "customer support",
            "technical support",
            "identify problems",
            "resolve errors",
        ],
    },

    # ========================================================
    # SOFTWARE DEVELOPMENT
    # ========================================================

    {
        "label": "Programming",
        "weight": 3,
        "job_aliases": [
            "programming",
            "software development",
            "application development",
            "coding",
            "write code",
            "develop software",
            "build applications",
            "software engineering",
            "backend development",
            "frontend development",
        ],
        "full_aliases": [
            "software development",
            "application development",
            "programming",
            "software engineering",
            "coding",
            "developed applications",
            "built applications",
            "backend development",
            "frontend development",
        ],
        "partial_aliases": [
            "python",
            "javascript",
            "java",
            "c++",
            "c#",
            "php",
            "typescript",
            "programming languages",
            "computer science",
        ],
    },

    {
        "label": "Frontend development",
        "weight": 3,
        "job_aliases": [
            "frontend development",
            "front end development",
            "user interface development",
            "ui development",
            "web interface",
            "responsive web design",
            "web development",
            "client side development",
        ],
        "full_aliases": [
            "frontend development",
            "front end development",
            "react",
            "angular",
            "vue",
            "html",
            "css",
            "responsive web design",
            "user interface development",
        ],
        "partial_aliases": [
            "javascript",
            "typescript",
            "web design",
            "website development",
            "user interface",
            "ui",
        ],
    },

    {
        "label": "Backend development",
        "weight": 3,
        "job_aliases": [
            "backend development",
            "back end development",
            "server side development",
            "api development",
            "rest api",
            "database driven applications",
            "server development",
        ],
        "full_aliases": [
            "backend development",
            "back end development",
            "api development",
            "rest api",
            "restful api",
            "django",
            "node js",
            "express js",
            "spring boot",
            "server side development",
        ],
        "partial_aliases": [
            "python",
            "java",
            "sql",
            "database management",
            "server",
            "web development",
        ],
    },

    {
        "label": "Database management",
        "weight": 2,
        "job_aliases": [
            "database management",
            "database development",
            "database administration",
            "database design",
            "database systems",
            "data storage",
            "sql databases",
            "manage databases",
        ],
        "full_aliases": [
            "database management",
            "database administration",
            "database design",
            "mysql",
            "postgresql",
            "mongodb",
            "sqlite",
            "sql server",
            "database optimization",
        ],
        "partial_aliases": [
            "sql",
            "data storage",
            "data management",
            "database",
            "data analysis",
        ],
    },

    {
        "label": "API development and integration",
        "weight": 2,
        "job_aliases": [
            "api development",
            "api integration",
            "rest api",
            "restful api",
            "web services",
            "integrate apis",
            "application programming interface",
            "third party integrations",
        ],
        "full_aliases": [
            "api development",
            "api integration",
            "rest api",
            "restful api",
            "web services",
            "third party integrations",
            "integrated apis",
        ],
        "partial_aliases": [
            "backend development",
            "javascript",
            "python",
            "http",
            "postman",
        ],
    },

    {
        "label": "Software testing",
        "weight": 2,
        "job_aliases": [
            "software testing",
            "application testing",
            "quality assurance",
            "qa testing",
            "test software",
            "test applications",
            "automated testing",
            "manual testing",
            "software quality",
        ],
        "full_aliases": [
            "software testing",
            "application testing",
            "quality assurance",
            "automated testing",
            "manual testing",
            "unit testing",
            "integration testing",
            "test automation",
        ],
        "partial_aliases": [
            "debugging",
            "troubleshooting",
            "testing",
            "bug fixing",
            "software development",
        ],
    },

    {
        "label": "Version control",
        "weight": 1,
        "job_aliases": [
            "version control",
            "source control",
            "git",
            "github",
            "code repository",
            "repository management",
        ],
        "full_aliases": [
            "version control",
            "git",
            "github",
            "gitlab",
            "bitbucket",
            "source control",
        ],
        "partial_aliases": [
            "code repository",
            "software development",
            "collaborative development",
        ],
    },

    # ========================================================
    # AI, MACHINE LEARNING AND DATA SCIENCE
    # ========================================================

    {
        "label": "Artificial intelligence",
        "weight": 3,
        "job_aliases": [
            "artificial intelligence",
            "ai development",
            "ai systems",
            "ai applications",
            "intelligent systems",
            "generative ai",
            "large language models",
            "llm",
        ],
        "full_aliases": [
            "artificial intelligence",
            "ai development",
            "generative ai",
            "large language models",
            "llm",
            "ai applications",
            "intelligent systems",
        ],
        "partial_aliases": [
            "machine learning",
            "deep learning",
            "python",
            "data science",
            "natural language processing",
        ],
    },

    {
        "label": "Machine learning",
        "weight": 3,
        "job_aliases": [
            "machine learning",
            "ml models",
            "predictive models",
            "predictive analytics",
            "model training",
            "train models",
            "model development",
            "supervised learning",
            "unsupervised learning",
        ],
        "full_aliases": [
            "machine learning",
            "predictive modeling",
            "predictive analytics",
            "model training",
            "model development",
            "supervised learning",
            "unsupervised learning",
            "scikit learn",
            "tensorflow",
            "pytorch",
        ],
        "partial_aliases": [
            "artificial intelligence",
            "deep learning",
            "python",
            "data analysis",
            "statistical modeling",
        ],
    },

    {
        "label": "Deep learning",
        "weight": 3,
        "job_aliases": [
            "deep learning",
            "neural networks",
            "convolutional neural networks",
            "cnn",
            "transformer models",
            "deep neural networks",
        ],
        "full_aliases": [
            "deep learning",
            "neural networks",
            "convolutional neural networks",
            "cnn",
            "transformers",
            "pytorch",
            "tensorflow",
        ],
        "partial_aliases": [
            "machine learning",
            "artificial intelligence",
            "model training",
            "python",
        ],
    },

    {
        "label": "Natural language processing",
        "weight": 2,
        "job_aliases": [
            "natural language processing",
            "nlp",
            "text processing",
            "language models",
            "text analytics",
            "sentiment analysis",
            "text classification",
        ],
        "full_aliases": [
            "natural language processing",
            "nlp",
            "sentiment analysis",
            "text classification",
            "text summarization",
            "language models",
            "text analytics",
        ],
        "partial_aliases": [
            "machine learning",
            "artificial intelligence",
            "python",
            "data analysis",
        ],
    },

    # ========================================================
    # SALES AND CUSTOMER SERVICE
    # ========================================================

    {
        "label": "Sales",
        "weight": 3,
        "job_aliases": [
            "sales",
            "sales management",
            "sales operations",
            "sell products",
            "sell services",
            "sales targets",
            "revenue generation",
            "business development",
            "sales strategy",
        ],
        "full_aliases": [
            "sales management",
            "sales operations",
            "sales strategy",
            "business development",
            "sales targets",
            "revenue generation",
            "account management",
            "sales representative",
        ],
        "partial_aliases": [
            "customer relations",
            "client communication",
            "negotiation",
            "market research",
            "customer service",
            "lead generation",
        ],
    },

    {
        "label": "Customer service",
        "weight": 2,
        "job_aliases": [
            "customer service",
            "customer support",
            "client support",
            "customer assistance",
            "customer inquiries",
            "customer satisfaction",
            "customer experience",
            "handle complaints",
            "resolve customer issues",
        ],
        "full_aliases": [
            "customer service",
            "customer support",
            "client support",
            "customer satisfaction",
            "customer experience",
            "customer relations",
            "complaint resolution",
        ],
        "partial_aliases": [
            "client relations",
            "communication skills",
            "respond to inquiries",
            "problem solving",
            "stakeholder coordination",
        ],
    },

    {
        "label": "Negotiation",
        "weight": 1,
        "job_aliases": [
            "negotiation",
            "negotiate contracts",
            "vendor negotiation",
            "client negotiation",
            "price negotiation",
            "contract negotiation",
        ],
        "full_aliases": [
            "negotiation",
            "contract negotiation",
            "vendor negotiation",
            "client negotiation",
        ],
        "partial_aliases": [
            "client relations",
            "vendor coordination",
            "stakeholder management",
            "communication",
        ],
    },

    # ========================================================
    # FINANCE AND ACCOUNTING
    # ========================================================

    {
        "label": "Financial analysis",
        "weight": 3,
        "job_aliases": [
            "financial analysis",
            "financial reporting",
            "financial planning",
            "financial forecasting",
            "budget analysis",
            "financial performance",
            "financial data",
            "analyze financial statements",
        ],
        "full_aliases": [
            "financial analysis",
            "financial reporting",
            "financial planning",
            "financial forecasting",
            "budget analysis",
            "financial modeling",
            "financial statements",
        ],
        "partial_aliases": [
            "data analysis",
            "excel",
            "spreadsheet management",
            "report preparation",
            "business analysis",
        ],
    },

    {
        "label": "Accounting",
        "weight": 3,
        "job_aliases": [
            "accounting",
            "bookkeeping",
            "accounts payable",
            "accounts receivable",
            "financial records",
            "account reconciliation",
            "general ledger",
            "financial transactions",
        ],
        "full_aliases": [
            "accounting",
            "bookkeeping",
            "accounts payable",
            "accounts receivable",
            "account reconciliation",
            "general ledger",
            "financial transactions",
        ],
        "partial_aliases": [
            "financial reporting",
            "financial records",
            "excel",
            "data entry",
            "record keeping",
        ],
    },

    {
        "label": "Budget management",
        "weight": 2,
        "job_aliases": [
            "budget management",
            "budget planning",
            "budget preparation",
            "cost management",
            "expense management",
            "financial budgeting",
            "budget monitoring",
        ],
        "full_aliases": [
            "budget management",
            "budget planning",
            "budget preparation",
            "cost management",
            "expense management",
            "budget monitoring",
        ],
        "partial_aliases": [
            "financial analysis",
            "financial reporting",
            "spreadsheet management",
            "excel",
            "resource planning",
        ],
    },

    # ========================================================
    # HUMAN RESOURCES
    # ========================================================

    {
        "label": "Recruitment",
        "weight": 3,
        "job_aliases": [
            "recruitment",
            "talent acquisition",
            "hiring",
            "candidate screening",
            "candidate selection",
            "interview coordination",
            "job interviews",
            "staff recruitment",
        ],
        "full_aliases": [
            "recruitment",
            "talent acquisition",
            "candidate screening",
            "candidate selection",
            "interview coordination",
            "hiring",
        ],
        "partial_aliases": [
            "scheduling",
            "administrative support",
            "communication",
            "record management",
            "coordination",
        ],
    },

    {
        "label": "Employee management",
        "weight": 2,
        "job_aliases": [
            "employee management",
            "employee relations",
            "staff management",
            "workforce management",
            "employee engagement",
            "personnel management",
            "manage employees",
        ],
        "full_aliases": [
            "employee management",
            "employee relations",
            "staff management",
            "workforce management",
            "employee engagement",
            "personnel management",
        ],
        "partial_aliases": [
            "team coordination",
            "team management",
            "communication",
            "administrative support",
            "project coordination",
        ],
    },

    # ========================================================
    # GENERAL WORKPLACE SKILLS
    # ========================================================

    {
        "label": "Problem solving",
        "weight": 2,
        "job_aliases": [
            "problem solving",
            "solve problems",
            "identify problems",
            "resolve challenges",
            "analytical thinking",
            "critical thinking",
            "troubleshooting",
            "decision making",
        ],
        "full_aliases": [
            "problem solving",
            "analytical thinking",
            "critical thinking",
            "decision making",
            "troubleshooting",
        ],
        "partial_aliases": [
            "identify process gaps",
            "recommend improvements",
            "issue resolution",
            "data analysis",
            "process improvement",
        ],
    },

    {
        "label": "Time management",
        "weight": 1,
        "job_aliases": [
            "time management",
            "manage deadlines",
            "meet deadlines",
            "deadline management",
            "manage competing priorities",
            "prioritize tasks",
            "task prioritization",
            "time planning",
        ],
        "full_aliases": [
            "time management",
            "deadline management",
            "task prioritization",
            "prioritize tasks",
            "manage competing priorities",
        ],
        "partial_aliases": [
            "scheduling",
            "task tracking",
            "project coordination",
            "meeting coordination",
            "complete assigned tasks",
        ],
    },

    {
        "label": "Leadership",
        "weight": 2,
        "job_aliases": [
            "leadership",
            "team leadership",
            "lead teams",
            "manage teams",
            "supervise employees",
            "team management",
            "supervision",
            "mentor team members",
        ],
        "full_aliases": [
            "leadership",
            "team leadership",
            "team management",
            "supervision",
            "managed teams",
            "led teams",
            "mentoring",
        ],
        "partial_aliases": [
            "team coordination",
            "project coordination",
            "collaboration",
            "meeting coordination",
            "stakeholder management",
        ],
    },

    {
        "label": "Research",
        "weight": 2,
        "job_aliases": [
            "research",
            "market research",
            "competitor research",
            "industry research",
            "research analysis",
            "conduct research",
            "customer research",
            "research findings",
        ],
        "full_aliases": [
            "market research",
            "competitor research",
            "industry research",
            "customer research",
            "conducted research",
            "research analysis",
        ],
        "partial_aliases": [
            "data analysis",
            "business analysis",
            "competitor analysis",
            "customer feedback",
            "analytical skills",
        ],
    },

    {
        "label": "Presentation skills",
        "weight": 1,
        "job_aliases": [
            "presentation skills",
            "prepare presentations",
            "deliver presentations",
            "present findings",
            "business presentations",
            "present reports",
        ],
        "full_aliases": [
            "presentation skills",
            "prepared presentations",
            "delivered presentations",
            "business presentations",
            "presented findings",
        ],
        "partial_aliases": [
            "report preparation",
            "communication skills",
            "professional correspondence",
            "documentation",
        ],
    },
]


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):
    """
    Standardizes text so that variations such as:
    'Cross-functional' and 'cross functional'
    can be compared.
    """

    if not text:
        return ""

    text = str(text).lower()

    # Preserve programming languages.
    text = text.replace("c++", "cplusplus")
    text = text.replace("c#", "csharp")

    # Normalize common technical terms.
    replacements = {
        "node.js": "node js",
        "react.js": "react",
        "vue.js": "vue",
        "next.js": "next js",
        "express.js": "express js",
        "restful apis": "rest api",
        "rest apis": "rest api",
        "apis": "api",
        "kpis": "kpi",
        "e-commerce": "ecommerce",
        "front-end": "frontend",
        "back-end": "backend",
        "cross-functional": "cross functional",
        "day-to-day": "day to day",
        "end-user": "end user",
        "full-time": "full time",
        "part-time": "part time",
        "problem-solving": "problem solving",
        "decision-making": "decision making",
        "time-management": "time management",
        "machine-learning": "machine learning",
        "deep-learning": "deep learning",
        "social-media": "social media",
        "search-engine": "search engine",
        "on-page": "on page",
        "off-page": "off page",
        "real-time": "real time",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = text.replace("cplusplus", "c++")
    text = text.replace("csharp", "c#")

    # Replace punctuation with spaces while preserving useful symbols.
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ============================================================
# PHRASE MATCHING
# ============================================================

def contains_phrase(text, phrase):
    """
    Matches complete phrases rather than arbitrary substrings.

    For example:
    'marketing' matches 'digital marketing strategy'
    but does not match 'marketing123'.
    """

    text = normalize_text(text)
    phrase = normalize_text(phrase)

    if not text or not phrase:
        return False

    pattern = r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])"

    return bool(re.search(pattern, text))


def has_any_alias(text, aliases):
    return any(
        contains_phrase(text, alias)
        for alias in aliases
    )


# ============================================================
# TEXT SIMILARITY
# ============================================================

def calculate_similarity(resume_text, job_text, corpus=None):
    """
    Calculates general text similarity.

    This is displayed separately from the requirement score.
    It should not determine the final match score.
    """

    resume_text = normalize_text(resume_text)
    job_text = normalize_text(job_text)

    if not resume_text or not job_text:
        return 0

    try:
        if SKLEARN_AVAILABLE:
            documents = [resume_text, job_text]

            vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                max_features=10000,
            )

            matrix = vectorizer.fit_transform(documents)

            similarity = cosine_similarity(
                matrix[0:1],
                matrix[1:2],
            )[0][0]

            return round(float(similarity) * 100)

    except (ValueError, TypeError):
        pass

    # Basic fallback if sklearn is unavailable.
    resume_words = set(resume_text.split())
    job_words = set(job_text.split())

    if not resume_words or not job_words:
        return 0

    common = resume_words.intersection(job_words)

    return round(
        len(common) / max(len(job_words), 1) * 100
    )


# ============================================================
# KEYWORD FALLBACK
# ============================================================

def keyword_fallback(resume_text, job_text):
    """
    Used when no predefined requirements can be extracted.

    Compares meaningful words from both documents.
    """

    stop_words = {
        "the", "and", "for", "with", "from", "this", "that",
        "have", "has", "had", "are", "was", "were", "will",
        "would", "should", "could", "can", "may", "might",
        "our", "their", "your", "you", "they", "them", "his",
        "her", "its", "who", "what", "when", "where", "which",
        "while", "about", "into", "onto", "over", "under",
        "through", "during", "between", "within", "across",
        "also", "such", "than", "then", "there", "here",
        "been", "being", "does", "doing", "done", "make",
        "made", "more", "most", "some", "many", "much",
        "very", "other", "each", "every", "both", "all",
        "not", "but", "out", "use", "using", "used",
        "work", "working", "role", "job", "company",
        "position", "responsibilities", "responsibility",
        "experience", "required", "requirements",
    }

    resume_words = {
        word for word in normalize_text(resume_text).split()
        if len(word) > 2 and word not in stop_words
    }

    job_words = {
        word for word in normalize_text(job_text).split()
        if len(word) > 2 and word not in stop_words
    }

    if not job_words:
        return {
            "score": 0,
            "similarity": 0,
            "matched": [],
            "partial": [],
            "missing": [],
            "method": "keyword_fallback",
        }

    matched = sorted(resume_words.intersection(job_words))
    missing = sorted(job_words.difference(resume_words))

    score = round(
        len(matched) / len(job_words) * 100
    )

    similarity = calculate_similarity(
        resume_text,
        job_text,
    )

    return {
        "score": score,
        "similarity": similarity,
        "matched": matched,
        "partial": [],
        "missing": missing[:15],
        "method": "keyword_fallback",
    }


# ============================================================
# MAIN RESUME MATCHING FUNCTION
# ============================================================

def score_resume(resume_text, job_text, corpus=None):
    """
    Compares resume experience against job requirements.

    Returns:
        score       - Weighted requirement match percentage.
        similarity  - General text similarity percentage.
        matched     - Directly supported requirements.
        partial     - Related or transferable requirements.
        missing     - Requirements without detected evidence.
        method      - Matching method used.

    The corpus argument is retained for backward compatibility.
    """

    if not resume_text or not job_text:
        return None

    normalized_resume = normalize_text(resume_text)
    normalized_job = normalize_text(job_text)

    if len(normalized_job.split()) < 5:
        return None

    matched = []
    partial = []
    missing = []

    total_weight = 0
    earned_weight = 0

    # Avoid duplicate requirement labels.
    seen_labels = set()

    # --------------------------------------------------------
    # Find requirements mentioned in the job description.
    # --------------------------------------------------------

    for rule in SKILL_RULES:

        label = rule["label"]

        if label in seen_labels:
            continue

        job_aliases = rule.get("job_aliases", [])

        if not has_any_alias(normalized_job, job_aliases):
            continue

        seen_labels.add(label)

        weight = rule.get("weight", 1)

        total_weight += weight

        full_aliases = rule.get("full_aliases", [])
        partial_aliases = rule.get("partial_aliases", [])

        # ----------------------------------------------------
        # Direct evidence.
        # ----------------------------------------------------

        if has_any_alias(normalized_resume, full_aliases):

            matched.append(label)
            earned_weight += weight

        # ----------------------------------------------------
        # Related or transferable evidence.
        # ----------------------------------------------------

        elif has_any_alias(normalized_resume, partial_aliases):

            partial.append(label)
            earned_weight += weight * 0.5

        # ----------------------------------------------------
        # No detected evidence.
        # ----------------------------------------------------

        else:

            missing.append(label)

    # --------------------------------------------------------
    # No predefined requirements found.
    # --------------------------------------------------------

    if total_weight == 0:
        return keyword_fallback(
            normalized_resume,
            normalized_job,
        )

    # --------------------------------------------------------
    # Calculate weighted match score.
    # --------------------------------------------------------

    score = round(
        (earned_weight / total_weight) * 100
    )

    similarity = calculate_similarity(
        normalized_resume,
        normalized_job,
        corpus,
    )

    return {
        "score": max(0, min(100, score)),
        "similarity": max(0, min(100, similarity)),
        "matched": matched,
        "partial": partial,
        "missing": missing,
        "method": "requirement_matching",
    }
