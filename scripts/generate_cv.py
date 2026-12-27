#!/usr/bin/env python3
"""Generate the LaTeX CV from the site's canonical academic records."""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MATH_PART = re.compile(r"(\$[^$]+\$|\\\(.+?\\\))", re.DOTALL)
TEX_ESCAPES = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    "–": "--", "—": "---", "·": r"$\cdot$", "’": r"\textquoteright{}",
    "ℂ": r"$\mathbb{C}$",
}


def read_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_collection(directory: str) -> list[dict]:
    records = []
    for path in sorted((ROOT / directory).glob("*.md")):
        source = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|\Z)", source, re.DOTALL)
        if not match:
            raise ValueError(f"{path.relative_to(ROOT)}: missing YAML front matter")
        metadata = yaml.safe_load(match.group(1))
        if metadata.get("cv") is True:
            records.append(metadata)
    return records


def tex(value: object) -> str:
    """Escape prose while preserving explicitly delimited LaTeX math."""
    parts = MATH_PART.split(str(value or ""))
    result = []
    for part in parts:
        if (part.startswith("$") and part.endswith("$")) or (part.startswith(r"\(") and part.endswith(r"\)")):
            result.append(part)
        else:
            result.append("".join(TEX_ESCAPES.get(char, char) for char in part))
    return "".join(result)


def href(url: object, label: object, site_url: str = "") -> str:
    value = str(url or "")
    if not value.startswith(("https://", "http://", "mailto:")):
        value = f"{site_url}{value}"
    return rf"\href{{\detokenize{{{value}}}}}{{{tex(label)}}}"


def entry(title: str, date: object, context: object, details: str) -> str:
    return rf"\cventry{{{title}}}{{{tex(date)}}}{{{tex(context)}}}{{{details}}}"


def display_date(value: object) -> str:
    if isinstance(value, (dt.date, dt.datetime)):
        return value.strftime("%B %-d, %Y")
    return str(value)


def sortable_date(record: dict) -> dt.date:
    value = record.get("date")
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError:
            return dt.date.min
    return dt.date.min


def date_key(record: dict) -> dt.date:
    """Normalize YAML date objects and ISO strings for stable future entries."""
    return sortable_date(record)


def courses_for(group: dict, coursework: list[dict]) -> list[dict]:
    selected = []
    for block in coursework:
        if block.get("level") not in group.get("levels", []):
            continue
        for course in block.get("courses", []):
            status = course.get("status", block.get("status"))
            if course.get("cv") is True and status == group.get("status"):
                selected.append({**course, "_status": status, "_level": block.get("level")})
    return selected


def display_course_term(value: object) -> str:
    """Compact a semester/year for the selected coursework PDF presentation."""
    term = str(value or "")
    match = re.fullmatch(r"(Fall|Spring|Summer)\s+(20\d{2})", term)
    if not match:
        return term
    season = {"Fall": "FA", "Spring": "SP", "Summer": "Su"}[match.group(1)]
    return f"{season} ’{match.group(2)[2:]}"


def display_course_code(value: object) -> str:
    """Omit the common math prefix in the selected coursework PDF only."""
    return re.sub(r"^MATH\s+", "", str(value or ""))


def courses_by_subject(subject_mode: dict, coursework: list[dict]) -> tuple[list[tuple[dict, list[dict]]], list[dict]]:
    """Place each selected course once by its approved primary topic."""
    topics = {item["topic"]: [] for item in subject_mode["subjects"]}
    unassigned = []
    for block in coursework:
        for course in block.get("courses", []):
            if course.get("cv") is not True:
                continue
            selected = {**course, "_status": course.get("status", block.get("status")), "_level": block.get("level")}
            primary = course.get("primary_mathematical_topic")
            if primary in topics:
                topics[primary].append(selected)
            else:
                unassigned.append(selected)
    level_order = subject_mode.get("level_order", ["graduate", "upper-division", "lower-division"])
    grouped = [(subject, [course for level in level_order for course in topics[subject["topic"]] if course["_level"] == level]) for subject in subject_mode["subjects"]]
    return grouped, [course for level in level_order for course in unassigned if course["_level"] == level]


def cv_course_text(course: dict, include_status: bool = True) -> str:
    term = display_course_term(course.get("term"))
    status = str(course.get("_status") or "") if include_status else ""
    term_text = " (" + tex(term) + ")" if term else ""
    status_text = " [" + tex(status) + "]" if status else ""
    return r"\textbf{" + tex(display_course_code(course["code"])) + r"}: " + tex(course["name"]) + term_text + status_text


def render_coursework(academic: dict, coursework: list[dict], link, site_url: str) -> str:
    cv = academic["cv"]
    if cv.get("coursework_subject_mode", {}).get("enabled", False):
        groups, unassigned = courses_by_subject(cv["coursework_subject_mode"], coursework)
        rows = []
        for subject, courses in groups:
            if courses:
                entries = []
                for course in courses:
                    secondary = course.get("mathematical_topics", [])
                    suffix = " (also associated with " + tex(", ".join(secondary)) + ")" if secondary else ""
                    entries.append(cv_course_text(course) + suffix)
                rows.append(r"\textbf{" + tex(subject["label"]) + r":} " + "; ".join(entries) + r".\\")
        if unassigned:
            rows.append(r"\textbf{Topic not assigned; review required:} " + "; ".join(cv_course_text(course) for course in unassigned) + r".\\")
    else:
        rows = [
            r"\textbf{" + tex(group["status"].capitalize() + " · " + group["label"]) + r":} " + ", ".join(cv_course_text(course, include_status=False) for course in courses_for(group, coursework)) + r".\\"
            for group in cv["coursework_groups"] if courses_for(group, coursework)
        ]
    site_label = site_url.removeprefix("https://").removeprefix("http://") + "/coursework"
    return "\\section{Selected Mathematics Coursework}\n" + "\n".join(rows) + "\nSee the full coursework page at " + link("/coursework/", site_label) + " for STEM education courses, independent study, and directed reading."


def render_application_cv(academic: dict, config: dict, coursework: list[dict], projects: list[dict], teaching: list[dict]) -> str:
    """Render the owner's canonical condensed application presentation from approved records."""
    from functools import partial
    settings = academic["profile"]["application_cv"]
    site_url = str(config["url"]).rstrip("/") + str(config.get("baseurl", "")).rstrip("/")
    link = partial(href, site_url=site_url)
    author = config["author"]
    ordered_projects = sorted(projects, key=lambda item: item.get("project_order", 0))
    wanted = settings["include_project_order"]
    selected_projects = [item for order in wanted for item in ordered_projects if item.get("project_order") == order]
    project_entries = []
    for project in selected_projects:
        summary = settings.get("project_summaries", {}).get(project.get("project_order"), project.get("cv_summary", project["excerpt"]))
        project_entries.append(
            entry(link(project["permalink"], project.get("cv_title", project["title"])), project["completion_term"],
                  "; ".join(filter(None, [project.get("academic_context"), f"Mentor: {project['mentor']}" if project.get("mentor") else None])),
                  tex(summary) + " " + link(project["paperurl"], "Project PDF") + ".")
        )
    selected_terms = settings["include_teaching_terms"]
    selected_teaching = [item for term in selected_terms for item in sorted(teaching, key=date_key, reverse=True) if item.get("term") == term]
    # Preserve the compact application layout: list only the three completed math courses plus existing planned entries.
    completed = [item for block in coursework for item in block.get("courses", []) if item.get("cv") is True and item.get("status", block.get("status")) == "completed" and block.get("level") in {"upper-division", "lower-division"}]
    planned = [item for block in coursework for item in block.get("courses", []) if item.get("cv") is True and item.get("status", block.get("status")) == "planned" and block.get("level") in {"graduate", "upper-division"}]
    coursework_lines = []
    for label, courses in (("Completed", completed), ("Planned", planned)):
        if courses:
            coursework_lines.append(r"\textbf{" + label + r" · Mathematics:} " + ", ".join(cv_course_text(course, include_status=False) for course in courses) + ".")
    sections = {
        "EDUCATION": "\\section{Education}\n" + "\n".join(entry(tex(item["institution"]), item["dates"], item["qualification"], tex(item.get("details", ""))) for item in academic["education"]),
        "INTERESTS": "\\section{Mathematical Interests}\n" + tex(academic["interests_summary"]),
        "PROJECTS": "\\section{Directed Reading and Academic Projects}\n" + "\n".join(project_entries),
        "COURSEWORK": "\\section{Selected Mathematics Coursework}\n" + r"\\".join(coursework_lines) + "\nSee the full coursework page at " + link("/coursework/", site_url.removeprefix("https://").removeprefix("http://") + "/coursework") + " for STEM education courses, independent study, and directed reading.",
        "HONORS": "\\section{Honors and Academic Activities}\n" + r"\\".join(tex(item) for item in academic["honors"]),
        "TEACHING": "\\section{Teaching \\& Academic Service}\n" + r"\\".join(
            entry(tex(f"{item['title']}, {item['organization']}"), item["dates"], "", tex(item["summary"]))
            for item in academic["service"] if item.get("cv") is True
        ) + "\n" + tex(settings["teaching_summary"]),
        "SKILLS": "\\section{Technical Skills}\n" + tex(settings["technical_skills"]),
    }
    template = (ROOT / "scripts/templates/cv_application.tex.template").read_text(encoding="utf-8")
    header = "\\\\[3pt]\n".join([r"{\LARGE\bfseries " + tex(author["name"]) + "}", tex(academic["profile"]["headline"]), link(f"mailto:{author['email']}", author["email"]) + r"\quad\textbar\quad" + link(site_url + "/", site_url.removeprefix("https://").removeprefix("http://"))])
    template = template.replace("@@PDF_TITLE@@", tex(f"{author['name']} - Curriculum Vitae")).replace("@@AUTHOR@@", tex(author["name"]))
    template = template.replace("@@HEADER@@", header)
    for key, value in sections.items():
        template = template.replace(f"@@{key}@@", value)
    template = template.replace("@@FOOTER@@", r"{\footnotesize\color{gray} Last updated: " + tex(academic["profile"]["cv_updated"]) + r"\hfill" + link("/cv/", "Web CV") + "}")
    return template


def render(academic: dict, config: dict, coursework: list[dict], projects: list[dict], talks: list[dict], teaching: list[dict], academic_records: list[dict] | None = None) -> str:
    from functools import partial
    academic_records = sorted(academic_records or [], key=sortable_date, reverse=True)
    site_url = str(config["url"]).rstrip("/") + str(config.get("baseurl", "")).rstrip("/")
    link = partial(href, site_url=site_url)
    author = config["author"]
    name = author["name"]
    chunks: dict[str, str] = {
        "PDF_TITLE": tex(f"{name} - Curriculum Vitae"),
        "AUTHOR": tex(name),
        "HEADER": "\\\\[3pt]\n".join([
            r"{\LARGE\bfseries " + tex(name) + "}",
            tex(academic["profile"]["headline"]),
            link(f"mailto:{author['email']}", author["email"]) + r"\quad\textbar\quad" + link(site_url + "/", site_url.removeprefix("https://").removeprefix("http://")),
        ]),
        "EDUCATION": "\\section{Education}\n" + "\n".join(
            entry(tex(item["institution"]), item["dates"], item["qualification"], tex(item.get("details", "")))
            for item in academic["education"]
        ),
        "INTERESTS": "\\section{Mathematical Interests}\n" + tex(academic["interests_summary"]),
        "PROJECTS": "\\section{Directed Reading and Academic Projects}\n" + "\n".join(
            entry(
                link(project["permalink"], project.get("cv_title", project["title"])),
                project["completion_term"],
                "; ".join(filter(None, [project.get("academic_context"), f"Mentor: {project['mentor']}" if project.get("mentor") else None])),
                tex(project.get("cv_summary", project["excerpt"])) + " " + link(project["paperurl"], "Project PDF") + ".",
            )
            for project in sorted(projects, key=lambda item: item.get("project_order", 0))
        ) + ("\n" if projects and academic_records else "") + "\n".join(
            entry(
                link(record["permalink"], record.get("cv_title", record["title"])),
                display_date(record["date"]) if record.get("date") else record.get("completion_term", record.get("status", "")),
                "; ".join(filter(None, [record.get("record_type"), record.get("venue") or record.get("context")])),
                tex(record.get("cv_summary", record["summary"])) + (" " + " ".join(link(resource["url"], resource["label"]) for resource in record.get("resources", [])) if record.get("resources") else ""),
            )
            for record in academic_records
        ),
        "COURSEWORK": render_coursework(academic, coursework, link, site_url),
        "TALKS": "\\section{Talks}\n" + "\n".join(
            entry(link(talk["permalink"], talk["title"]), display_date(talk["date"]), talk["venue"], tex(talk["summary"]))
            for talk in sorted(talks, key=date_key, reverse=True)
        ),
        "HONORS": "\\section{Honors and Academic Activities}\n" + "\\\\\n".join(tex(item) for item in academic["honors"]),
        "TEACHING": "\\section{Teaching Experience}\n" + "\n".join(
            entry(
                link(record["permalink"], f"{record['role']} · {record['venue']}"), record["term"],
                f"CalTeach fieldwork for {record['course']}" + (f"; Mentor: {record['mentor']}" if record.get("mentor") else ""),
                tex(record["summary"]),
            )
            for record in sorted(teaching, key=date_key, reverse=True)
        ),
        "SERVICE": "\\section{Academic Service}\n" + "\n".join(
            entry(tex(f"{item['title']} · {item['organization']}"), item["dates"], "", tex(item["summary"]))
            for item in academic["service"] if item.get("cv") is True
        ),
        "SKILLS": "\\section{Technical Skills}\n" + tex(academic["skills"]["summary"]),
        "FOOTER": r"{\footnotesize\color{gray} Last updated: " + tex(academic["profile"]["cv_updated"]) + r"\hfill" + link("/cv/", "Web CV") + "}",
    }
    template = (ROOT / "scripts/templates/cv.tex.template").read_text(encoding="utf-8")
    for key, value in chunks.items():
        template = template.replace(f"@@{key}@@", value)
    if re.search(r"@@[A-Z_]+@@", template):
        raise ValueError("LaTeX template contains an unfilled placeholder")
    return template


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if files/cv.tex differs from generated source")
    parser.add_argument("--full", action="store_true", help="generate the detailed web CV source for isolated scenario checks")
    args = parser.parse_args()
    academic = read_yaml(ROOT / "_data/academic.yml")
    config = read_yaml(ROOT / "_config.yml")
    coursework = read_yaml(ROOT / "_data/coursework.yml")
    projects, talks, teaching, records = read_collection("_portfolio"), read_collection("_talks"), read_collection("_teaching"), read_collection("_academic_records")
    output = render(academic, config, coursework, projects, talks, teaching, records) if args.full else render_application_cv(academic, config, coursework, projects, teaching)
    target = ROOT / "files/cv.tex"
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != output:
            raise SystemExit("files/cv.tex is out of date; run python3 scripts/generate_cv.py")
        print("Generated LaTeX CV is current.")
    else:
        target.write_text(output, encoding="utf-8")
        print("Generated files/cv.tex from academic data and collection metadata.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
