#!/usr/bin/env python3
"""Validate the documented front-matter and structured-data vocabulary."""
from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys at every depth."""


def _construct_unique_mapping(loader: UniqueKeyLoader, node, deep=False):
    loader.flatten_mapping(node)
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in result
        except TypeError as error:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark,
                "found an unhashable key", key_node.start_mark,
            ) from error
        if duplicate:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark,
                f"duplicate key {key!r}", key_node.start_mark,
            )
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)

COURSE_STATUSES = {"planned", "ongoing", "completed"}
WORK_STAGES = {"project", "preprint", "publication"}
PRESENTATIONS = {"card-grid", "publication-list", "chronological", "timeline", "structured-records", "long-form"}
SECTION_SOURCES = {"portfolio", "talks", "teaching", "coursework", "cv", "academic_records"}
TOPICS = {"Logic", "Algebra and Number Theory", "Analysis"}
COURSE_LEVELS = {"graduate", "upper-division", "lower-division", "stem-education", "directed-reading", "independent-study"}

DATA_KEYS = {
    "_data/academic_sections.yml": {"list": {"id", "active", "source", "presentation", "nav_order", "home"}},
    "_data/coursework.yml": {"list": {"category", "level", "status", "courses", "disclosure", "disclosure_open"}},
    "_data/academic.yml": {"mapping": {"profile", "homepage", "education", "interests_summary", "honors", "service", "skills", "cv"}},
}

COLLECTION_KEYS = {
    "_portfolio": {"title", "collection", "completed_on", "completion_term", "cv", "cv_summary", "cv_title", "date", "excerpt", "homepage", "mentor", "paperurl", "permalink", "project_order", "project_type", "published", "tags", "talkurl", "academic_context", "redirect_from"},
    "_talks": {"collection", "context", "cv", "date", "excerpt", "location", "paperurl", "permalink", "slidesurl", "summary", "title", "type", "venue", "redirect_from"},
    "_teaching": {"collection", "course", "cv", "date", "grade_levels", "location", "mentor", "permalink", "role", "summary", "tags", "term", "title", "type", "venue", "redirect_from"},
    "_academic_records": {"title", "collection", "permalink", "redirect_from", "section_ids", "record_type", "date", "status", "context", "venue", "completion_term", "summary", "tags", "resources", "homepage", "cv", "cv_title", "cv_summary", "work_id", "lifecycle", "mathematical", "mathjax", "excerpt", "published", "identifier", "paperurl", "pdfurl", "coursework_code", "coursework_term"},
}

PAGE_KEYS = {"title", "layout", "permalink", "author_profile", "section_id", "title_in_content", "navigation_label", "home_eyebrow", "description", "mathjax", "modified", "redirect_from", "sitemap", "collection", "published", "excerpt", "header", "image", "classes"}
COURSE_KEYS = {"code", "name", "term", "cv", "status", "instructor", "section", "schedule_url", "schedule_note", "subtitle", "description", "instructor_bio", "show_instructor_bio", "url", "mathematical_topics", "primary_mathematical_topic"}
ACADEMIC_RECORD_STAGE_KEYS = {"stage", "status", "date", "venue", "identifier", "resources", "url"}
RESOURCE_KEYS = {"label", "url", "primary"}


def load_yaml(text: str):
    return yaml.load(text, Loader=UniqueKeyLoader)


def _front_matter(path: Path):
    match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|\Z)", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise ValueError("missing YAML front matter")
    value = load_yaml(match.group(1))
    if not isinstance(value, dict):
        raise ValueError("front matter must be a mapping")
    return value


class Validator:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.errors: list[str] = []

    def error(self, path: str, message: str):
        self.errors.append(f"{path}: {message}")

    def read_data(self, relative: str):
        try:
            return load_yaml((self.root / relative).read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.error(relative, f"invalid or unavailable YAML ({error})")
            return None

    def keys(self, value, allowed: set[str], path: str):
        if not isinstance(value, dict):
            self.error(path, "expected a mapping")
            return False
        for key in sorted(set(value) - allowed, key=str):
            self.error(path, f"unknown field '{key}'")
        return True

    def url(self, value, path: str, *, local=False):
        if not isinstance(value, str) or not value.strip():
            self.error(path, "must be a non-empty URL string")
            return
        parsed = urlsplit(value)
        if parsed.scheme:
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                self.error(path, "URL scheme must be HTTP or HTTPS")
            return
        if value.startswith("//"):
            self.error(path, "protocol-relative URLs are not supported")
        elif local:
            candidate = (self.root / value.lstrip("/")).resolve()
            try:
                candidate.relative_to(self.root)
            except ValueError:
                self.error(path, "local resource path escapes the repository")
                return
            if not candidate.is_file():
                self.error(path, f"local resource does not exist: {value}")

    def validate_sections(self):
        path = "_data/academic_sections.yml"
        data = self.read_data(path)
        if not isinstance(data, list):
            self.error(path, "expected a list of section mappings")
            return
        ids, orders = set(), set()
        pages_by_section: dict[str, list[tuple[str, dict]]] = {}
        for page_path in sorted((self.root / "_pages").rglob("*")):
            if page_path.suffix.lower() not in {".md", ".html"}:
                continue
            try:
                meta = _front_matter(page_path)
            except (OSError, ValueError, yaml.YAMLError):
                continue
            section_id = meta.get("section_id")
            if isinstance(section_id, str):
                pages_by_section.setdefault(section_id, []).append((page_path.relative_to(self.root).as_posix(), meta))
        for index, section in enumerate(data, 1):
            label = f"{path} entry {index}"
            if not self.keys(section, DATA_KEYS[path]["list"], label):
                continue
            section_id = section.get("id")
            if not isinstance(section_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", section_id):
                self.error(label, "id must be a lowercase kebab-case string")
                continue
            if section_id in ids:
                self.error(label, f"duplicate section id '{section_id}'")
            ids.add(section_id)
            if not isinstance(section.get("active"), bool):
                self.error(label, "active must be true or false")
            if not isinstance(section.get("source"), str) or section.get("source") not in SECTION_SOURCES:
                self.error(label, f"unsupported source '{section.get('source')}'")
            if not isinstance(section.get("presentation"), str) or section.get("presentation") not in PRESENTATIONS:
                self.error(label, f"unsupported presentation '{section.get('presentation')}'")
            if "home" in section and not isinstance(section["home"], bool):
                self.error(label, "home must be true or false")
            if section.get("active") is True:
                if section.get("nav_order") is not None and (not isinstance(section["nav_order"], int) or isinstance(section["nav_order"], bool)):
                    self.error(label, "nav_order must be an integer")
                elif section.get("nav_order") is not None:
                    order = section["nav_order"]
                    if order in orders:
                        self.error(label, f"duplicate nav_order {order}")
                    orders.add(order)
                pages = pages_by_section.get(section_id, [])
                if len(pages) != 1:
                    self.error(label, f"active section must map to exactly one page with section_id (found {len(pages)})")
                elif section.get("nav_order") is not None and not (pages[0][1].get("title") or pages[0][1].get("navigation_label")):
                    self.error(pages[0][0], "active navigable section needs a title or navigation_label")
            elif pages_by_section.get(section_id):
                self.error(label, "inactive section must not have a production page")
        for section_id, pages in pages_by_section.items():
            if section_id not in ids:
                for page_path, _ in pages:
                    self.error(page_path, f"section_id '{section_id}' is not in the registry")

    def validate_coursework(self):
        path = "_data/coursework.yml"
        data = self.read_data(path)
        if not isinstance(data, list):
            self.error(path, "expected a list of category blocks")
            return
        category_config: dict[str, tuple[str, bool, bool]] = {}
        course_records: set[tuple[str, str]] = set()
        for index, block in enumerate(data, 1):
            label = f"{path} category {index}"
            if not self.keys(block, DATA_KEYS[path]["list"], label):
                continue
            for required in ("category", "level", "status", "courses"):
                if required not in block:
                    self.error(label, f"missing required field '{required}'")
            for key in ("category", "level"):
                if not isinstance(block.get(key), str) or not block[key].strip():
                    self.error(label, f"{key} must be a non-empty string")
            if not isinstance(block.get("status"), str) or block.get("status") not in COURSE_STATUSES:
                self.error(label, f"invalid status '{block.get('status')}' (use planned, ongoing, completed)")
            if isinstance(block.get("level"), str) and block.get("level") not in COURSE_LEVELS:
                self.error(label, f"unsupported level '{block.get('level')}'")
            for key in ("disclosure", "disclosure_open"):
                if key in block and not isinstance(block[key], bool):
                    self.error(label, f"{key} must be true or false")
            if block.get("disclosure_open") is True and block.get("disclosure") is not True:
                self.error(label, "disclosure_open requires disclosure: true")
            category = block.get("category")
            if isinstance(category, str):
                config = (block.get("level"), block.get("disclosure", False), block.get("disclosure_open", False))
                if category in category_config:
                    original = category_config[category]
                    if config[0] != original[0]:
                        self.error(label, f"repeated category '{category}' must keep the same level")
                    if any(key in block for key in ("disclosure", "disclosure_open")) and config[1:] != original[1:]:
                        self.error(label, f"repeated category '{category}' has conflicting disclosure configuration")
                else:
                    category_config[category] = config
            courses = block.get("courses")
            if not isinstance(courses, list):
                self.error(label, "courses must be a list")
                continue
            for course_index, course in enumerate(courses, 1):
                course_label = f"{label} course {course_index}"
                if not self.keys(course, COURSE_KEYS, course_label):
                    continue
                for required in ("name", "term"):
                    if not isinstance(course.get(required), str) or not course[required].strip():
                        self.error(course_label, f"{required} must be a non-empty string")
                for key in COURSE_KEYS & {"code", "instructor", "section", "schedule_note", "subtitle", "description", "instructor_bio"}:
                    if key in course and not isinstance(course[key], str):
                        self.error(course_label, f"{key} must be a string")
                if "code" in course and isinstance(course["code"], str) and not re.fullmatch(r"[A-Z][A-Z0-9-]*(?: [A-Z0-9]+)*", course["code"]):
                    self.error(course_label, "code must use an uppercase department and course identifier")
                identity = (str(course.get("code") or course.get("name") or "").strip().casefold(), str(course.get("term") or "").strip().casefold())
                if identity in course_records:
                    self.error(course_label, f"duplicate course record for {identity[0]} in {identity[1]}")
                course_records.add(identity)
                if "cv" in course and not isinstance(course["cv"], bool):
                    self.error(course_label, "cv must be true or false")
                if "status" in course and (not isinstance(course["status"], str) or course["status"] not in COURSE_STATUSES):
                    self.error(course_label, "status must be planned, ongoing, or completed")
                if "show_instructor_bio" in course and not isinstance(course["show_instructor_bio"], bool):
                    self.error(course_label, "show_instructor_bio must be true or false; publication requires owner approval")
                if "mathematical_topics" in course:
                    topics = course["mathematical_topics"]
                    if not isinstance(topics, list) or any(not isinstance(topic, str) or topic not in TOPICS for topic in topics) or len(set(topics)) != len(topics):
                        self.error(course_label, f"mathematical_topics must be a list of distinct supported values: {', '.join(sorted(TOPICS))}")
                if "primary_mathematical_topic" in course and (not isinstance(course["primary_mathematical_topic"], str) or course["primary_mathematical_topic"] not in TOPICS):
                    self.error(course_label, f"primary_mathematical_topic must be an explicitly approved value: {', '.join(sorted(TOPICS))}")
                if isinstance(course.get("primary_mathematical_topic"), str) and course.get("primary_mathematical_topic") in (course.get("mathematical_topics") or []):
                    self.error(course_label, "primary_mathematical_topic must not be repeated in secondary mathematical_topics")
                if "schedule_url" in course:
                    parsed = urlsplit(str(course["schedule_url"]))
                    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                        self.error(course_label, "schedule_url must be an absolute HTTP(S) URL")
                if "url" in course:
                    value = course["url"]
                    parsed = urlsplit(value) if isinstance(value, str) else None
                    if parsed and parsed.scheme in {"http", "https"} and parsed.netloc:
                        pass
                    elif isinstance(value, str) and value.startswith("/") and ".." not in Path(value).parts:
                        pass
                    else:
                        self.error(f"{course_label} url", "must be an absolute site path or HTTP(S) URL")

    def validate_academic_data(self):
        path = "_data/academic.yml"
        data = self.read_data(path)
        if not self.keys(data, DATA_KEYS[path]["mapping"], path):
            return
        nested = {
            "profile": {"headline", "cv_updated", "updated", "last_updated", "application_cv"},
            "homepage": {"eyebrow", "title", "introduction", "focus", "interests", "personal_interests"},
            "education": {"institution", "dates", "qualification", "details"},
            "service": {"title", "organization", "dates", "summary", "homepage", "cv"},
            "skills": {"summary"},
            "cv": {"coursework_mode", "coursework_groups", "coursework_subject_mode"},
            "coursework_groups": {"label", "status", "levels"},
            "coursework_subject_mode": {"enabled", "level_order", "subjects"},
            "coursework_subject": {"topic", "label"},
        }
        for key in ("profile", "homepage", "skills"):
            if key in data and self.keys(data[key], nested[key], f"{path} {key}"):
                for field, value in data[key].items():
                    if isinstance(value, (dict, list)):
                        continue
                    if not isinstance(value, str):
                        self.error(f"{path} {key}", f"{field} must be a string")
        profile = data.get("profile", {})
        application_cv = profile.get("application_cv") if isinstance(profile, dict) else None
        if application_cv is not None:
            allowed_application_keys = {"enabled", "sections", "include_talks", "include_project_order", "include_teaching_terms", "technical_skills", "teaching_summary", "project_summaries"}
            if self.keys(application_cv, allowed_application_keys, f"{path} profile application_cv"):
                if application_cv.get("enabled") is not True:
                    self.error(f"{path} profile application_cv", "enabled must be true")
                if not isinstance(application_cv.get("sections"), list) or not isinstance(application_cv.get("include_project_order"), list):
                    self.error(f"{path} profile application_cv", "sections and include_project_order must be lists")
                if not isinstance(application_cv.get("include_teaching_terms"), list):
                    self.error(f"{path} profile application_cv", "include_teaching_terms must be a list")
                for field in ("technical_skills", "teaching_summary"):
                    if not isinstance(application_cv.get(field), str):
                        self.error(f"{path} profile application_cv", f"{field} must be a string")
                summaries = application_cv.get("project_summaries", {})
                if not isinstance(summaries, dict) or any(not isinstance(value, str) for value in summaries.values()):
                    self.error(f"{path} profile application_cv", "project_summaries must map project order to strings")
                for field in ("technical_skills", "teaching_summary"):
                    if not str(application_cv.get(field, "")).strip():
                        self.error(f"{path} profile application_cv", f"{field} must not be empty")
        for key in ("honors", "education", "service"):
            if key not in data:
                continue
            if not isinstance(data[key], list):
                self.error(f"{path} {key}", "must be a list")
                continue
            for index, entry in enumerate(data[key], 1):
                label = f"{path} {key} entry {index}"
                if key == "honors":
                    if not isinstance(entry, str) or not entry.strip():
                        self.error(label, "must be a non-empty string")
                    continue
                fields = nested["education" if key == "education" else "service"]
                if self.keys(entry, fields, label):
                    required = ("institution", "dates", "qualification", "details") if key == "education" else ("title", "organization", "dates", "summary")
                    for field in required:
                        if not isinstance(entry.get(field), str):
                            self.error(label, f"{field} must be a string")
                    for field, value in entry.items():
                        if field in {"homepage", "cv"}:
                            continue
                        if value is not None and not isinstance(value, str):
                            self.error(label, f"{field} must be a string")
                    for flag in ("homepage", "cv"):
                        if flag in entry and not isinstance(entry[flag], bool):
                            self.error(label, f"{flag} must be true or false")
        if "homepage" in data and isinstance(data["homepage"], dict):
            interests = data["homepage"].get("interests")
            if interests is not None and (not isinstance(interests, list) or any(not isinstance(item, str) for item in interests)):
                self.error(f"{path} homepage", "interests must be a list of strings")
        if "cv" in data and self.keys(data["cv"], nested["cv"], f"{path} cv"):
            cv_mode = data["cv"].get("coursework_mode", "level_status")
            if not isinstance(cv_mode, str) or cv_mode not in {"level_status", "subject"}:
                self.error(f"{path} cv", "coursework_mode must be level_status or subject")
            groups = data["cv"].get("coursework_groups", [])
            if not isinstance(groups, list):
                self.error(f"{path} cv", "coursework_groups must be a list")
            else:
                for index, group in enumerate(groups, 1):
                    label = f"{path} cv coursework_groups entry {index}"
                    if self.keys(group, nested["coursework_groups"], label):
                        if not isinstance(group.get("label"), str) or not group["label"].strip():
                            self.error(label, "label must be a non-empty string")
                        if not isinstance(group.get("status"), str) or group.get("status") not in COURSE_STATUSES:
                            self.error(label, "status must be planned, ongoing, or completed")
                        levels = group.get("levels")
                        if not isinstance(levels, list) or any(not isinstance(level, str) or level not in COURSE_LEVELS for level in levels):
                            self.error(label, f"levels must be a list of supported values: {', '.join(sorted(COURSE_LEVELS))}")
            subject_mode = data["cv"].get("coursework_subject_mode")
            if subject_mode is not None and self.keys(subject_mode, nested["coursework_subject_mode"], f"{path} cv coursework_subject_mode"):
                if not isinstance(subject_mode.get("enabled"), bool):
                    self.error(f"{path} cv coursework_subject_mode", "enabled must be true or false")
                levels = subject_mode.get("level_order")
                if not isinstance(levels, list) or not levels or any(not isinstance(level, str) or level not in COURSE_LEVELS for level in levels) or len(levels) != len(set(levels)):
                    self.error(f"{path} cv coursework_subject_mode", "level_order must be a distinct ordered list of supported levels")
                elif levels[:3] != ["graduate", "upper-division", "lower-division"]:
                    self.error(f"{path} cv coursework_subject_mode", "level_order must begin graduate, upper-division, lower-division")
                subjects = subject_mode.get("subjects")
                expected = {"Algebra and Number Theory", "Logic", "Analysis"}
                if not isinstance(subjects, list):
                    self.error(f"{path} cv coursework_subject_mode", "subjects must be a list")
                else:
                    actual = set()
                    for index, subject in enumerate(subjects, 1):
                        label = f"{path} cv coursework_subject_mode subject {index}"
                        if self.keys(subject, nested["coursework_subject"], label):
                            topic = subject.get("topic")
                            if not isinstance(topic, str) or topic not in expected:
                                self.error(label, f"topic must be one of: {', '.join(sorted(expected))}")
                            elif topic in actual:
                                self.error(label, f"duplicate subject topic '{topic}'")
                            else:
                                actual.add(topic)
                            if not isinstance(subject.get("label"), str) or not subject["label"].strip():
                                self.error(label, "label must be a non-empty string")
                    if actual != expected:
                        self.error(f"{path} cv coursework_subject_mode", "subjects must configure Algebra and Number Theory, Logic, and Analysis exactly once")
                if subject_mode.get("enabled") is True and cv_mode == "subject" and isinstance(levels, list):
                    coursework = self.read_data("_data/coursework.yml")
                    selected_levels = {
                        block.get("level")
                        for block in coursework or [] if isinstance(block, dict)
                        for course in block.get("courses", []) or []
                        if isinstance(course, dict) and course.get("cv") is True
                    }
                    missing_levels = selected_levels - set(levels)
                    if missing_levels:
                        self.error(f"{path} cv coursework_subject_mode", f"level_order omits CV-selected coursework levels: {', '.join(sorted(missing_levels))}")

    def validate_front_matter(self):
        section_data = self.read_data("_data/academic_sections.yml")
        active_sections = {
            entry.get("id") for entry in section_data or []
            if isinstance(entry, dict) and isinstance(entry.get("id"), str) and entry.get("active") is True
        }
        work_ids: dict[str, str] = {}
        for directory, allowed in COLLECTION_KEYS.items():
            for path in sorted((self.root / directory).rglob("*.md")):
                relative = path.relative_to(self.root).as_posix()
                try:
                    meta = _front_matter(path)
                except (OSError, ValueError, yaml.YAMLError) as error:
                    self.error(relative, str(error))
                    continue
                self.keys(meta, allowed, relative)
                for flag in ("homepage", "cv", "published", "mathematical", "mathjax"):
                    if flag in meta and not isinstance(meta[flag], bool):
                        self.error(relative, f"{flag} must be true or false")
                if directory != "_academic_records":
                    continue
                for required in ("title", "permalink", "section_ids", "record_type", "summary"):
                    if meta.get(required) is None or (isinstance(meta.get(required), str) and not meta[required].strip()):
                        self.error(relative, f"missing required metadata '{required}'")
                for field in ("title", "permalink", "record_type", "summary", "context", "venue", "completion_term", "work_id", "cv_title", "cv_summary"):
                    if field in meta and meta[field] is not None and not isinstance(meta[field], str):
                        self.error(relative, f"{field} must be a string")
                for field in ("coursework_code", "coursework_term"):
                    if field in meta and (not isinstance(meta[field], str) or not meta[field].strip()):
                        self.error(relative, f"{field} must be a non-empty string")
                if ("coursework_code" in meta) != ("coursework_term" in meta):
                    self.error(relative, "coursework_code and coursework_term must be provided together")
                if "status" in meta and meta["status"] not in COURSE_STATUSES:
                    self.error(relative, "status must be planned, ongoing, or completed")
                if "date" in meta:
                    try:
                        dt.date.fromisoformat(meta["date"].isoformat() if isinstance(meta["date"], dt.date) else meta["date"])
                    except (AttributeError, TypeError, ValueError):
                        self.error(relative, "date must use YYYY-MM-DD")
                if "tags" in meta and (not isinstance(meta["tags"], list) or any(not isinstance(tag, str) for tag in meta["tags"])):
                    self.error(relative, "tags must be a list of strings")
                section_ids = meta.get("section_ids")
                if not isinstance(section_ids, list) or not section_ids or any(not isinstance(item, str) for item in section_ids):
                    self.error(relative, "section_ids must be a non-empty list of section ids")
                else:
                    for section_id in section_ids:
                        if section_id not in active_sections:
                            self.error(relative, f"section id '{section_id}' must reference an active registry section")
                if "work_id" in meta:
                    work_id = meta["work_id"]
                    if not isinstance(work_id, str) or not work_id.strip():
                        self.error(relative, "work_id must be a non-empty string")
                    elif work_id in work_ids:
                        self.error(relative, f"duplicate work_id '{work_id}' (also {work_ids[work_id]})")
                    else:
                        work_ids[work_id] = relative
                resources = meta.get("resources", [])
                if not isinstance(resources, list):
                    self.error(relative, "resources must be a list")
                    resources = []
                for index, resource in enumerate(resources, 1):
                    label = f"{relative} resources entry {index}"
                    if self.keys(resource, RESOURCE_KEYS, label):
                        if not isinstance(resource.get("label"), str) or not resource["label"].strip():
                            self.error(label, "label must be a non-empty string")
                        self.url(resource.get("url"), f"{label} url", local=True)
                        if "primary" in resource and not isinstance(resource["primary"], bool):
                            self.error(label, "primary must be true or false")
                lifecycle = meta.get("lifecycle", [])
                if not isinstance(lifecycle, list):
                    self.error(relative, "lifecycle must be a list")
                    lifecycle = []
                for index, stage in enumerate(lifecycle, 1):
                    label = f"{relative} lifecycle entry {index}"
                    if self.keys(stage, ACADEMIC_RECORD_STAGE_KEYS, label):
                        if not isinstance(stage.get("stage"), str) or stage.get("stage") not in WORK_STAGES:
                            self.error(label, "stage must be project, preprint, or publication")
                        if "status" in stage and (not isinstance(stage["status"], str) or stage["status"] not in COURSE_STATUSES):
                            self.error(label, "status must be planned, ongoing, or completed")
                        for key in ("resources",):
                            if key in stage and not isinstance(stage[key], list):
                                self.error(label, f"{key} must be a list")
                            elif key in stage:
                                for resource_index, resource in enumerate(stage[key], 1):
                                    resource_label = f"{label} resources entry {resource_index}"
                                    if self.keys(resource, RESOURCE_KEYS, resource_label):
                                        if not isinstance(resource.get("label"), str) or not resource["label"].strip():
                                            self.error(resource_label, "label must be a non-empty string")
                                        self.url(resource.get("url"), f"{resource_label} url", local=True)
                                        if "primary" in resource and not isinstance(resource["primary"], bool):
                                            self.error(resource_label, "primary must be true or false")

        for path in sorted((self.root / "_pages").rglob("*")):
            if path.suffix.lower() not in {".md", ".html"}:
                continue
            relative = path.relative_to(self.root).as_posix()
            try:
                meta = _front_matter(path)
            except (OSError, ValueError, yaml.YAMLError) as error:
                self.error(relative, str(error))
                continue
            self.keys(meta, PAGE_KEYS, relative)
            for flag in ("author_profile", "title_in_content", "mathjax", "sitemap", "published"):
                if flag in meta and not isinstance(meta[flag], bool):
                    self.error(relative, f"{flag} must be true or false")
            if "redirect_from" in meta and not isinstance(meta["redirect_from"], list):
                self.error(relative, "redirect_from must be a list")

        post_keys = PAGE_KEYS | {"date", "categories", "tags", "excerpt", "author", "header", "image"}
        for path in sorted((self.root / "_posts").glob("*.md")):
            relative = path.relative_to(self.root).as_posix()
            try:
                meta = _front_matter(path)
            except (OSError, ValueError, yaml.YAMLError) as error:
                self.error(relative, str(error))
                continue
            self.keys(meta, post_keys, relative)

    def validate(self):
        for path in sorted((self.root / "_data").rglob("*.yml")) + sorted((self.root / "_data").rglob("*.yaml")):
            if "_data/comments/" in path.relative_to(self.root).as_posix():
                continue
            try:
                load_yaml(path.read_text(encoding="utf-8"))
            except (OSError, yaml.YAMLError) as error:
                self.error(path.relative_to(self.root).as_posix(), f"invalid or duplicate-key YAML ({error})")
        self.validate_sections()
        self.validate_coursework()
        self.validate_academic_data()
        self.validate_front_matter()
        return self.errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = Validator(args.root).validate()
    if errors:
        print("Strict content schema validation failed:")
        for error in errors:
            print(f" - {error}")
        return 1
    print("Strict content schema validation passed: known fields, types, duplicate-key checks, registry references, and resource paths are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
