---
layout: single
title: "Curriculum Vitae"
description: "Curriculum vitae of David Ni, a mathematics undergraduate at the University of California, Berkeley."
permalink: /cv/
author_profile: true
mathjax: true
section_id: cv
redirect_from:
  - /resume
  - /cv-json/
  - /resume-json
---

{% assign academic = site.data.academic %}
<div class="academic-collection academic-cv">
  <div class="academic-panel-pair academic-cv__lead">
    <section class="academic-card academic-cv-download" aria-labelledby="cv-download-heading">
      <div>
        <p class="academic-card__eyebrow">Updated {{ academic.profile.cv_updated | escape }}</p>
        <h2 id="cv-download-heading">Downloadable Curriculum Vitae</h2>
        <p>The PDF provides a print-ready copy of this web CV.</p>
      </div>
      <a class="academic-button academic-button--primary" href="{{ '/files/cv.pdf' | relative_url }}">Download PDF CV</a>
    </section>

    <nav class="academic-card academic-cv-navigation" aria-label="CV sections">
      <h2>On This Page</h2>
      <ul>
        <li><a href="#education">Education</a></li>
        <li><a href="#interests">Mathematical Interests</a></li>
        <li><a href="#projects">Directed Reading and Academic Projects</a></li>
        <li><a href="#talks">Talks</a></li>
        <li><a href="#honors">Honors and Academic Activities</a></li>
        <li><a href="#coursework">Selected Mathematics Coursework</a></li>
        <li><a href="#teaching">Teaching Experience</a></li>
        <li><a href="#service">Academic Service</a></li>
        <li><a href="#skills">Technical Skills</a></li>
      </ul>
    </nav>
  </div>

  <section class="academic-cv-section" id="education" aria-labelledby="cv-education-heading">
    <h2 id="cv-education-heading">Education</h2>
    {% for item in academic.education %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3>{{ item.institution | escape }}</h3><span>{{ item.dates | escape }}</span></div>
        <p>{{ item.qualification | escape }}{% if item.details != empty %}, {{ item.details | escape }}{% endif %}</p>
      </article>
    {% endfor %}
  </section>

  <section class="academic-cv-section" id="interests" aria-labelledby="cv-interests-heading">
    <h2 id="cv-interests-heading">Mathematical Interests</h2>
    <p class="academic-cv-summary">{{ academic.interests_summary | escape }}</p>
  </section>

  <section class="academic-cv-section" id="projects" aria-labelledby="cv-projects-heading">
    <h2 id="cv-projects-heading">Directed Reading and Academic Projects</h2>
    {% assign cv_projects = site.portfolio | where: "cv", true | sort: "project_order" %}
    {% for project in cv_projects %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3><a href="{{ project.url | relative_url }}">{{ project.cv_title | default: project.title | escape }}</a></h3><span>{{ project.completion_term | escape }}</span></div>
        <p>{{ project.academic_context | escape }}{% if project.mentor %}; mentor: {{ project.mentor | escape }}{% endif %}. {{ project.cv_summary | default: project.excerpt | escape }} <a href="{{ project.paperurl | relative_url }}">Read the project PDF</a>.</p>
      </article>
    {% endfor %}
    {% assign cv_records = site.academic_records | where: "cv", true | sort: "date" | reverse %}
    {% for record in cv_records %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3><a href="{{ record.url | relative_url }}">{{ record.cv_title | default: record.title | escape }}</a></h3><span>{% if record.date %}{{ record.date | date: "%B %-d, %Y" }}{% else %}{{ record.completion_term | default: record.status | escape }}{% endif %}</span></div>
        <p>{{ record.record_type | escape }}{% if record.venue %} · {{ record.venue | escape }}{% elsif record.context %} · {{ record.context | escape }}{% endif %}. {{ record.cv_summary | default: record.summary | escape }}</p>
        {% include academic/resources.html resources=record.resources title=record.title %}
      </article>
    {% endfor %}
  </section>

  <section class="academic-cv-section" id="talks" aria-labelledby="cv-talks-heading">
    <h2 id="cv-talks-heading">Talks</h2>
    {% assign cv_talks = site.talks | where: "cv", true | sort: "date" | reverse %}
    {% for talk in cv_talks %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3><a href="{{ talk.url | relative_url }}">{{ talk.title | escape }}</a></h3><span>{{ talk.date | date: "%B %-d, %Y" }}</span></div>
        <p>{{ talk.venue | escape }}. {{ talk.summary | escape }}</p>
      </article>
    {% endfor %}
  </section>

  <section class="academic-cv-section" id="honors" aria-labelledby="cv-honors-heading">
    <h2 id="cv-honors-heading">Honors and Academic Activities</h2>
    <ul class="academic-cv-list">
      {% for honor in academic.honors %}<li>{{ honor | escape }}</li>{% endfor %}
    </ul>
  </section>

  <section class="academic-cv-section" id="coursework" aria-labelledby="cv-coursework-heading">
    <h2 id="cv-coursework-heading">Selected Mathematics Coursework</h2>
    {% if academic.cv.coursework_mode == "subject" and academic.cv.coursework_subject_mode.enabled %}
      {% assign subject_levels = academic.cv.coursework_subject_mode.level_order %}
      {% for subject in academic.cv.coursework_subject_mode.subjects %}
        {% assign subject_has_courses = false %}
        {% for level in subject_levels %}{% for block in site.data.coursework %}{% if block.level == level %}{% for course in block.courses %}{% if course.cv and course.primary_mathematical_topic == subject.topic %}{% assign subject_has_courses = true %}{% endif %}{% endfor %}{% endif %}{% endfor %}{% endfor %}
        {% if subject_has_courses %}
          <article class="academic-cv-entry">
            <p class="academic-card__eyebrow">{{ subject.label | escape }}</p>
            {% for level in subject_levels %}{% for block in site.data.coursework %}{% if block.level == level %}{% for course in block.courses %}{% if course.cv and course.primary_mathematical_topic == subject.topic %}
              {% assign course_status = course.status | default: block.status %}
              <p><strong>{{ course.code | escape }}</strong> ({{ course.name | escape }}){% if course.term %} · {{ course.term | escape }}{% endif %} · {{ course_status | capitalize }}{% if course.mathematical_topics.size > 0 %}<br><span>Also associated with: {{ course.mathematical_topics | join: ", " | escape }}</span>{% endif %}</p>
            {% endif %}{% endfor %}{% endif %}{% endfor %}{% endfor %}
          </article>
        {% endif %}
      {% endfor %}
      {% assign unassigned_has_courses = false %}
      {% for level in subject_levels %}{% for block in site.data.coursework %}{% if block.level == level %}{% for course in block.courses %}{% if course.cv and course.primary_mathematical_topic == nil %}{% assign unassigned_has_courses = true %}{% endif %}{% endfor %}{% endif %}{% endfor %}{% endfor %}
      {% if unassigned_has_courses %}
        <article class="academic-cv-entry">
          <p class="academic-card__eyebrow">Topic not assigned; review required</p>
          {% for level in subject_levels %}{% for block in site.data.coursework %}{% if block.level == level %}{% for course in block.courses %}{% if course.cv and course.primary_mathematical_topic == nil %}
            {% assign course_status = course.status | default: block.status %}
            <p><strong>{{ course.code | escape }}</strong> ({{ course.name | escape }}){% if course.term %} · {{ course.term | escape }}{% endif %} · {{ course_status | capitalize }}</p>
          {% endif %}{% endfor %}{% endif %}{% endfor %}{% endfor %}
        </article>
      {% endif %}
    {% else %}
      {% for group in academic.cv.coursework_groups %}
        {% assign group_has_courses = false %}
        {% for block in site.data.coursework %}
          {% if group.levels contains block.level %}
            {% for course in block.courses %}
              {% assign course_status = course.status | default: block.status %}
              {% if course.cv and course_status == group.status %}{% assign group_has_courses = true %}{% endif %}
            {% endfor %}
          {% endif %}
        {% endfor %}
        {% if group_has_courses %}
          <article class="academic-cv-entry">
            <p class="academic-card__eyebrow">{{ group.status | capitalize | escape }} · {{ group.label | escape }}</p>
            <p>
              {% assign first_course = true %}
              {% for block in site.data.coursework %}
                {% if group.levels contains block.level %}
                  {% for course in block.courses %}
                    {% assign course_status = course.status | default: block.status %}
                    {% if course.cv and course_status == group.status %}{% unless first_course %}; {% endunless %}<strong>{{ course.code | escape }}</strong> ({{ course.name | escape }}){% if course.term %} · {{ course.term | escape }}{% endif %} · {{ course_status | capitalize }}{% assign first_course = false %}{% endif %}
                  {% endfor %}
                {% endif %}
              {% endfor %}
            </p>
          </article>
        {% endif %}
      {% endfor %}
    {% endif %}
    <p>See the <a href="{{ '/coursework/' | relative_url }}">full coursework page</a> for STEM education courses, independent study, and directed reading.</p>
  </section>

  <section class="academic-cv-section" id="teaching" aria-labelledby="cv-teaching-heading">
    <h2 id="cv-teaching-heading">Teaching Experience</h2>
    {% assign cv_teaching = site.teaching | where: "cv", true | sort: "date" | reverse %}
    {% for experience in cv_teaching %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3><a href="{{ experience.url | relative_url }}">{{ experience.role | escape }} · {{ experience.venue | escape }}</a></h3><span>{{ experience.term | escape }}</span></div>
        <p>CalTeach fieldwork for {{ experience.course | escape }}{% if experience.mentor %}; mentor: {{ experience.mentor | escape }}{% endif %}. {{ experience.summary | escape }}</p>
      </article>
    {% endfor %}
  </section>

  <section class="academic-cv-section" id="service" aria-labelledby="cv-service-heading">
    <h2 id="cv-service-heading">Academic Service</h2>
    {% for activity in academic.service %}{% if activity.cv %}
      <article class="academic-cv-entry">
        <div class="academic-cv-entry__header"><h3>{{ activity.title | escape }} · {{ activity.organization | escape }}</h3><span>{{ activity.dates | escape }}</span></div>
        <p>{{ activity.summary | escape }}</p>
      </article>
    {% endif %}{% endfor %}
  </section>

  <section class="academic-cv-section" id="skills" aria-labelledby="cv-skills-heading">
    <h2 id="cv-skills-heading">Technical Skills</h2>
    <p class="academic-cv-summary">{{ academic.skills.summary | escape }}</p>
  </section>
</div>
