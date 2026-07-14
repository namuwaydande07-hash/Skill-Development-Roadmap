from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__, template_folder="templates")


def normalize_target(target: str) -> str:
    return target.strip().lower()


def get_domain_topics(target: str):
    mapping = {
        "web developer": {
            "foundation": ["HTML", "CSS", "JavaScript (ES6+)", "HTTP & Browsers", "Git"],
            "intermediate": ["Responsive Design", "DOM & Browser APIs", "Frontend Framework (React/Vue)"],
            "backend": ["Node.js / Python (Flask/Django)", "REST APIs", "Databases (SQL/NoSQL)"],
            "advanced": ["Testing", "CI/CD", "Performance Optimization", "Security Basics"],
            "projects": ["Personal portfolio site", "Full-stack CRUD app", "Deploy to cloud (Heroku/Vercel)"]
        },
        "data scientist": {
            "foundation": ["Python", "NumPy", "Pandas", "Statistics basics"],
            "intermediate": ["Data Visualization", "Feature Engineering", "Modeling basics (Linear/Tree models)"],
            "advanced": ["Machine Learning (sklearn)", "Deep Learning basics", "Model evaluation & deployment"],
            "projects": ["Exploratory analysis project", "Prediction project", "Deploy a model as API"]
        },
        "devops engineer": {
            "foundation": ["Linux basics", "Scripting (bash/python)", "Git"],
            "intermediate": ["Containers (Docker)", "CI tools (GitHub Actions/Jenkins)", "Cloud basics (AWS/Azure/GCP)"],
            "advanced": ["Kubernetes", "Infrastructure as Code (Terraform)", "Monitoring & Logging"],
            "projects": ["Containerize app", "Setup CI/CD pipeline", "Provision infra with IaC"]
        },
        "mobile developer": {
            "foundation": ["Programming fundamentals", "UI/UX basics", "Git"],
            "intermediate": ["Android (Kotlin) or iOS (Swift) or React Native/Flutter", "Networking", "Local storage"],
            "advanced": ["Performance tuning", "Platform integrations", "Testing & Deployment to stores"],
            "projects": ["Simple app", "Feature-rich app with API", "Publish to Play/App Store"]
        }
    }
    return mapping.get(target, {
        "foundation": ["Core concepts related to the target", "Programming basics", "Version control (Git)"],
        "intermediate": ["Domain-specific libraries & frameworks", "APIs & Data handling"],
        "advanced": ["Testing", "Optimization", "Deployment"],
        "projects": ["Capstone projects demonstrating end-to-end skills"]
    })


def allocate_phase_durations(total_months: int):
    if total_months <= 0:
        total_months = 3
    total_weeks = total_months * 4
    weights = {"foundation": 0.25, "intermediate": 0.35, "advanced": 0.25, "projects": 0.15}
    if total_months <= 2:
        weights = {"foundation": 0.4, "intermediate": 0.4, "advanced": 0.15, "projects": 0.05}
    weeks = {k: max(1, int(math.floor(total_weeks * w))) for k, w in weights.items()}
    diff = total_weeks - sum(weeks.values())
    keys = list(weeks.keys())
    i = 0
    while diff > 0:
        weeks[keys[i % len(keys)]] += 1
        diff -= 1
        i += 1
    return weeks


def generate_roadmap_payload(target: str, current_level: str, available_months: int, goals: str):
    t = normalize_target(target)
    topics = get_domain_topics(t)
    durations = allocate_phase_durations(available_months)

    phases = []
    phases.append({
        "name": "Foundation",
        "duration_weeks": durations["foundation"],
        "objectives": [
            "Learn core concepts and tools",
            "Set up dev environment and version control workflow"
        ],
        "topics": topics.get("foundation", []),
        "resources": [
            "Official docs, freeCodeCamp, MDN (for web)",
            "Beginner courses on Coursera/edX/YouTube",
            "Practice exercises & small hands-on labs"
        ],
        "milestones": ["Completed basics tutorials", "Created a simple demo project"]
    })

    phases.append({
        "name": "Intermediate",
        "duration_weeks": durations["intermediate"],
        "objectives": [
            "Build practical skills with libraries and frameworks",
            "Understand common patterns and best practices"
        ],
        "topics": topics.get("intermediate", []),
        "resources": ["Intermediate courses, documentation, and guided projects", "Build 1-2 medium complexity projects"],
        "milestones": ["Completed at least one intermediate project", "Can use main libraries/frameworks for the domain"]
    })

    phases.append({
        "name": "Advanced",
        "duration_weeks": durations["advanced"],
        "objectives": [
            "Master advanced topics and prepare for real-world scenarios",
            "Testing, scalability, performance and security basics"
        ],
        "topics": topics.get("advanced", []),
        "resources": ["Advanced books/articles, deep-dive courses, hands-on labs", "Contribute to open-source or larger personal projects"],
        "milestones": ["Completed an advanced project or feature", "Implemented tests and CI for a project"]
    })

    phases.append({
        "name": "Projects & Portfolio",
        "duration_weeks": durations["projects"],
        "objectives": [
            "Apply everything in real projects and build a portfolio",
            "Polish resume, GitHub, and interview materials"
        ],
        "topics": topics.get("projects", []),
        "resources": ["Project hosting (GitHub), deployment guides, resume templates", "Mock interviews and coding challenge platforms (LeetCode/HackerRank)"],
        "milestones": ["Published at least one portfolio project", "Prepared a short presentation/demo of your project"]
    })

    level_tips = {
        "beginner": "Start slowly with fundamentals. Focus on small milestones and consistency.",
        "intermediate": "Work on end-to-end projects, strengthen understanding of architecture and tools.",
        "advanced": "Focus on system design, optimization, and leadership aspects. Mentor others and contribute to larger codebases."
    }
    tip = level_tips.get(current_level.lower(), "Study progressively and work on practical projects to solidify learning.")

    roadmap = {
        "title": f"{target.strip()} Skill Development Roadmap",
        "summary": f"A {available_months}-month plan to progress toward becoming a {target.strip()}. Goals: {goals.strip() or 'General skill growth'}",
        "phases": phases,
        "advice": tip,
        "next_steps": ["Break each phase into weekly tasks", "Schedule regular review sessions", "Seek feedback from peers or mentors"]
    }
    return roadmap


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json(force=True)
        target = data.get("target", "").strip()
        level = data.get("level", "beginner").strip()
        months = int(data.get("months", 3))
        goals = data.get("goals", "").strip()

        if not target:
            return jsonify({"error": "Please specify a target role or skill (e.g., 'Web Developer')."}), 400
        if months <= 0:
            months = 3

        roadmap = generate_roadmap_payload(target, level, months, goals)
        return jsonify(roadmap)
    except Exception as e:
        return jsonify({"error": "An error occurred while generating the roadmap.", "details": str(e)}), 500


if __name__ == "__main__":
    # Run app on localhost:5000
    app.run(host="127.0.0.1", port=5000, debug=True)