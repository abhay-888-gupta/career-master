"""Static content: industries, landing-page features, FAQs, testimonials."""

INDUSTRIES = [
    {
        "id": "tech",
        "name": "Technology",
        "subIndustries": [
            "Software Development",
            "IT Services",
            "Cybersecurity",
            "Cloud Computing",
            "Artificial Intelligence/Machine Learning",
            "Data Science & Analytics",
            "Internet & Web Services",
            "Robotics",
            "Quantum Computing",
            "Blockchain & Cryptocurrency",
            "IoT (Internet of Things)",
            "Virtual/Augmented Reality",
            "Semiconductor & Electronics"
        ]
    },
    {
        "id": "finance",
        "name": "Financial Services",
        "subIndustries": [
            "Banking",
            "Investment Banking",
            "Insurance",
            "FinTech",
            "Wealth Management",
            "Asset Management",
            "Real Estate Investment",
            "Private Equity",
            "Venture Capital",
            "Cryptocurrency & Digital Assets",
            "Risk Management",
            "Payment Processing",
            "Credit Services"
        ]
    },
    {
        "id": "healthcare",
        "name": "Healthcare & Life Sciences",
        "subIndustries": [
            "Healthcare Services",
            "Biotechnology",
            "Pharmaceuticals",
            "Medical Devices",
            "Healthcare IT",
            "Telemedicine",
            "Mental Health Services",
            "Genomics",
            "Clinical Research",
            "Healthcare Analytics",
            "Elder Care Services",
            "Veterinary Services",
            "Alternative Medicine"
        ]
    },
    {
        "id": "manufacturing",
        "name": "Manufacturing & Industrial",
        "subIndustries": [
            "Automotive",
            "Aerospace & Defense",
            "Electronics Manufacturing",
            "Industrial Manufacturing",
            "Chemical Manufacturing",
            "Consumer Goods",
            "Food & Beverage Processing",
            "Textile Manufacturing",
            "Metal Fabrication",
            "3D Printing/Additive Manufacturing",
            "Machinery & Equipment",
            "Packaging",
            "Plastics & Rubber"
        ]
    },
    {
        "id": "retail",
        "name": "Retail & E-commerce",
        "subIndustries": [
            "E-commerce Platforms",
            "Retail Technology",
            "Fashion & Apparel",
            "Consumer Electronics",
            "Grocery & Food Retail",
            "Luxury Goods",
            "Sports & Recreation",
            "Home & Garden",
            "Beauty & Personal Care",
            "Pet Products",
            "Specialty Retail",
            "Direct-to-Consumer (D2C)",
            "Department Stores"
        ]
    },
    {
        "id": "media",
        "name": "Media & Entertainment",
        "subIndustries": [
            "Digital Media",
            "Gaming & Esports",
            "Streaming Services",
            "Social Media",
            "Digital Marketing",
            "Film & Television",
            "Music & Audio",
            "Publishing",
            "Advertising",
            "Sports Entertainment",
            "News & Journalism",
            "Animation",
            "Event Management"
        ]
    },
    {
        "id": "education",
        "name": "Education & Training",
        "subIndustries": [
            "EdTech",
            "Higher Education",
            "Professional Training",
            "Online Learning",
            "K-12 Education",
            "Corporate Training",
            "Language Learning",
            "Special Education",
            "Early Childhood Education",
            "Career Development",
            "Educational Publishing",
            "Educational Consulting",
            "Vocational Training"
        ]
    },
    {
        "id": "energy",
        "name": "Energy & Utilities",
        "subIndustries": [
            "Renewable Energy",
            "Clean Technology",
            "Oil & Gas",
            "Nuclear Energy",
            "Energy Management",
            "Utilities",
            "Smart Grid Technology",
            "Energy Storage",
            "Carbon Management",
            "Waste Management",
            "Water & Wastewater",
            "Mining",
            "Environmental Services"
        ]
    },
    {
        "id": "consulting",
        "name": "Professional Services",
        "subIndustries": [
            "Management Consulting",
            "IT Consulting",
            "Strategy Consulting",
            "Digital Transformation",
            "Business Advisory",
            "Legal Services",
            "Accounting & Tax",
            "Human Resources",
            "Marketing Services",
            "Architecture",
            "Engineering Services",
            "Research & Development",
            "Business Process Outsourcing (BPO)"
        ]
    },
    {
        "id": "telecom",
        "name": "Telecommunications",
        "subIndustries": [
            "Wireless Communications",
            "Network Infrastructure",
            "Telecom Services",
            "5G Technology",
            "Internet Service Providers",
            "Satellite Communications",
            "Data Centers",
            "Fiber Optics",
            "Mobile Technology",
            "VoIP Services",
            "Network Security",
            "Telecom Equipment",
            "Cloud Communications"
        ]
    },
    {
        "id": "transportation",
        "name": "Transportation & Logistics",
        "subIndustries": [
            "Electric Vehicles",
            "Autonomous Vehicles",
            "Logistics & Supply Chain",
            "Aviation",
            "Railways",
            "Maritime Transport",
            "Urban Mobility",
            "Fleet Management",
            "Last-Mile Delivery",
            "Warehousing",
            "Freight & Cargo",
            "Public Transportation",
            "Space Transportation"
        ]
    },
    {
        "id": "agriculture",
        "name": "Agriculture & Food",
        "subIndustries": [
            "AgTech",
            "Farming",
            "Food Production",
            "Sustainable Agriculture",
            "Precision Agriculture",
            "Aquaculture",
            "Vertical Farming",
            "Agricultural Biotechnology",
            "Food Processing",
            "Organic Farming",
            "Plant-Based Foods",
            "Agricultural Equipment",
            "Indoor Farming"
        ]
    },
    {
        "id": "construction",
        "name": "Construction & Real Estate",
        "subIndustries": [
            "Commercial Construction",
            "Residential Construction",
            "Real Estate Development",
            "Property Management",
            "Construction Technology",
            "Building Materials",
            "Infrastructure Development",
            "Smart Buildings",
            "Interior Design",
            "Facilities Management",
            "Real Estate Technology",
            "Sustainable Building",
            "Urban Planning"
        ]
    },
    {
        "id": "hospitality",
        "name": "Hospitality & Tourism",
        "subIndustries": [
            "Hotels & Resorts",
            "Restaurants & Food Service",
            "Travel Technology",
            "Tourism",
            "Event Planning",
            "Vacation Rentals",
            "Cruise Lines",
            "Catering",
            "Theme Parks",
            "Travel Agencies",
            "Hospitality Management",
            "Online Travel Booking",
            "Cultural Tourism"
        ]
    },
    {
        "id": "nonprofit",
        "name": "Non-Profit & Social Services",
        "subIndustries": [
            "Charitable Organizations",
            "Social Services",
            "Environmental Conservation",
            "Humanitarian Aid",
            "Education Non-Profits",
            "Healthcare Non-Profits",
            "Arts & Culture",
            "Community Development",
            "International Development",
            "Animal Welfare",
            "Youth Organizations",
            "Social Enterprise",
            "Advocacy Organizations"
        ]
    }
]

FEATURES = [
    {
        "icon": "🧠",
        "title": "AI-Powered Career Guidance",
        "description": "Get personalized career advice and insights powered by advanced AI technology.",
    },
    {
        "icon": "💼",
        "title": "Interview Preparation",
        "description": "Practice with role-specific questions and get instant feedback to improve your performance.",
    },
    {
        "icon": "📈",
        "title": "Industry Insights",
        "description": "Stay ahead with real-time industry trends, salary data, and market analysis.",
    },
    {
        "icon": "📜",
        "title": "Smart Resume Creation",
        "description": "Generate ATS-optimized resumes with AI assistance.",
    },
]

STATS = [
    ("50+", "Industries Covered"),
    ("1000+", "Interview Questions"),
    ("95%", "Success Rate"),
    ("24/7", "AI Support"),
]

HOW_IT_WORKS = [
    {
        "icon": "👤",
        "title": "Professional Onboarding",
        "description": "Share your industry and expertise for personalized guidance",
    },
    {
        "icon": "📝",
        "title": "Craft Your Documents",
        "description": "Create ATS-optimized resumes and compelling cover letters",
    },
    {
        "icon": "🎤",
        "title": "Prepare for Interviews",
        "description": "Practice with AI-powered mock interviews tailored to your role",
    },
    {
        "icon": "📊",
        "title": "Track Your Progress",
        "description": "Monitor improvements with detailed performance analytics",
    },
]

TESTIMONIALS = [
    {
        "quote": "The AI-powered interview prep was a game-changer. Landed my dream job at a top tech company!",
        "author": "Sarah Chen",
        "role": "Software Engineer",
        "company": "Tech Giant Co.",
    },
    {
        "quote": "The industry insights helped me pivot my career successfully. The salary data was spot-on!",
        "author": "Michael Rodriguez",
        "role": "Product Manager",
        "company": "StartUp Inc.",
    },
    {
        "quote": "My resume's ATS score improved significantly. Got more interviews in two weeks than in six months!",
        "author": "Priya Patel",
        "role": "Marketing Director",
        "company": "Global Corp",
    },
]

FAQS = [
    {
        "question": "What makes Career Master unique as a career development tool?",
        "answer": "Career Master combines AI-powered career tools with industry-specific insights to help you advance your career. Our platform offers three main features: an intelligent resume builder, a cover letter generator, and an adaptive interview preparation system. Each tool is tailored to your industry and skills, providing personalized guidance for your professional journey.",
    },
    {
        "question": "How does Career Master create tailored content?",
        "answer": "Career Master learns about your industry, experience, and skills during onboarding. It then uses this information to generate customized resumes, cover letters, and interview questions. The content is specifically aligned with your professional background and industry standards, making it highly relevant and effective.",
    },
    {
        "question": "How accurate and up-to-date are Career Master's industry insights?",
        "answer": "We update our industry insights weekly using advanced AI analysis of current market trends. This includes salary data, in-demand skills, and industry growth patterns. Our system constantly evolves to ensure you have the most relevant information for your career decisions.",
    },
    {
        "question": "Is my data secure with Career Master?",
        "answer": "Absolutely. Passwords are never stored in plain text: they are hashed with bcrypt, and your data is stored in your own MySQL database. We never share your personal information with third parties.",
    },
    {
        "question": "How can I track my interview preparation progress?",
        "answer": "Career Master tracks your performance across multiple practice interviews, providing detailed analytics and improvement suggestions. You can view your progress over time, identify areas for improvement, and receive AI-generated tips to enhance your interview skills based on your responses.",
    },
    {
        "question": "Can I edit the AI-generated content?",
        "answer": "Yes! While Career Master generates high-quality initial content, you have full control to edit and customize all generated resumes, cover letters, and other content. The built-in markdown editor makes it easy to refine the content to perfectly match your needs.",
    },
]


def industry_by_id(industry_id: str) -> dict | None:
    return next((i for i in INDUSTRIES if i["id"] == industry_id), None)


def make_industry_key(industry_id: str, sub_industry: str) -> str:
    """'tech' + 'Software Development' -> 'tech-software-development' (same as original)."""
    return f"{industry_id}-{sub_industry.lower().replace(' ', '-')}"


def split_industry_key(key: str | None) -> tuple[str | None, str | None]:
    """Reverse of make_industry_key, used to pre-fill the profile form."""
    if not key:
        return None, None
    for ind in INDUSTRIES:
        for sub in ind["subIndustries"]:
            if make_industry_key(ind["id"], sub) == key:
                return ind["id"], sub
    return None, None


def pretty_industry(key: str | None) -> str:
    ind_id, sub = split_industry_key(key)
    if ind_id:
        return f"{industry_by_id(ind_id)['name']} · {sub}"
    return (key or "").replace("-", " ").title()
