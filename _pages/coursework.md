---
layout: single
title: "Coursework"
description: "A curated view of selected completed, ongoing, and planned mathematics and STEM education coursework, directed reading, and independent study."
permalink: /coursework/
author_profile: true
section_id: coursework
home_eyebrow: Academic Record
title_in_content: true
---

<div class="academic-collection academic-coursework">
  {% assign course_count = 0 %}
  {% assign completed_count = 0 %}
  {% assign ongoing_count = 0 %}
  {% assign planned_count = 0 %}
  {% for section in site.data.coursework %}
    {% for course in section.courses %}
      {% assign course_count = course_count | plus: 1 %}
      {% assign course_status = course.status | default: section.status %}
      {% if course_status == "completed" %}{% assign completed_count = completed_count | plus: 1 %}{% endif %}
      {% if course_status == "ongoing" %}{% assign ongoing_count = ongoing_count | plus: 1 %}{% endif %}
      {% if course_status == "planned" %}{% assign planned_count = planned_count | plus: 1 %}{% endif %}
    {% endfor %}
  {% endfor %}

  <header class="academic-page-header academic-page-header--controls" aria-labelledby="coursework-page-title">
    <div class="academic-page-header__copy">
      <h1 class="page__title academic-page-header__title" id="coursework-page-title" itemprop="headline">{{ page.title | escape }}</h1>
      <p class="academic-page-header__description">A curated view of selected completed, ongoing, and planned mathematics and STEM education coursework, directed reading, and independent study.</p>
      <p class="academic-collection__summary academic-page-header__summary" aria-label="Coursework summary">
        <span><strong>{{ course_count }}</strong> courses and studies</span>
        <span><strong>{{ completed_count }}</strong> completed</span>
        <span><strong>{{ ongoing_count }}</strong> ongoing</span>
        <span><strong>{{ planned_count }}</strong> planned</span>
      </p>
    </div>
    <div class="academic-page-header__actions">
      <form class="course-filters" id="course-filters" aria-labelledby="course-filter-heading">
        <h2 id="course-filter-heading">Filter Coursework</h2>
        <div class="course-filters__controls">
          <div>
            <label for="course-level-filter">Academic Level</label>
            <select id="course-level-filter" name="level">
              <option value="all">All Levels</option>
              <option value="graduate">Graduate Mathematics</option>
              <option value="upper-division">Upper-Division Mathematics</option>
              <option value="lower-division">Lower-Division Mathematics</option>
              <option value="stem-education">STEM Education</option>
              <option value="directed-reading">Directed Reading</option>
              <option value="independent-study">Independent Study</option>
            </select>
          </div>
          <div>
            <label for="course-status-filter">Status</label>
            <select id="course-status-filter" name="status">
              <option value="all">All Statuses</option>
              <option value="completed">Completed</option>
              <option value="ongoing">Ongoing</option>
              <option value="planned">Planned</option>
            </select>
          </div>
          <button class="academic-button" type="reset">Reset Filters</button>
        </div>
        <p class="course-filters__result" id="course-filter-result" aria-live="polite">Showing all {{ course_count }} courses and studies.</p>
      </form>
      <noscript><p class="course-filters__noscript">Interactive filters need JavaScript; all coursework remains listed below.</p></noscript>
    </div>
  </header>

  <div class="course-groups" id="course-groups">
    {% assign rendered_categories = "||" %}
    {% for section in site.data.coursework %}
      {% assign category_marker = section.category | append: "||" %}
      {% unless rendered_categories contains category_marker %}
        {% assign group_count = 0 %}
        {% for related_section in site.data.coursework %}
          {% if related_section.category == section.category %}{% assign group_count = group_count | plus: related_section.courses.size %}{% endif %}
        {% endfor %}
        <section class="course-group academic-card" data-course-group aria-labelledby="course-group-{{ section.category | slugify }}">
          {% if section.disclosure %}<details class="course-group__disclosure" {% if section.disclosure_open %}open{% endif %}><summary>{% endif %}
          <h2 class="course-group__title" id="course-group-{{ section.category | slugify }}">{{ section.category | escape }} <span data-course-group-count>({{ group_count }})</span></h2>
          {% if section.disclosure %}</summary>{% endif %}
          <div class="course-rows">
            {% for related_section in site.data.coursework %}
              {% if related_section.category == section.category %}
                {% for course in related_section.courses %}
                  {% assign course_status = course.status | default: related_section.status %}
                  {% include coursework-card.html course=course level=related_section.level status=course_status %}
                {% endfor %}
              {% endif %}
            {% endfor %}
          </div>
          {% if section.disclosure %}</details>{% endif %}
        </section>
        {% assign rendered_categories = rendered_categories | append: category_marker %}
      {% endunless %}
    {% endfor %}
  </div>
</div>

<script>
  (function () {
    var form = document.getElementById("course-filters");
    if (!form) return;
    var levelFilter = document.getElementById("course-level-filter");
    var statusFilter = document.getElementById("course-status-filter");
    var result = document.getElementById("course-filter-result");
    var cards = Array.prototype.slice.call(document.querySelectorAll("[data-course-card]"));
    var groups = Array.prototype.slice.call(document.querySelectorAll("[data-course-group]"));

    function applyFilters() {
      var level = levelFilter.value;
      var status = statusFilter.value;
      var visibleCount = 0;
      cards.forEach(function (card) {
        var visible = (level === "all" || card.dataset.level === level) &&
          (status === "all" || card.dataset.status === status);
        card.hidden = !visible;
        if (visible) visibleCount += 1;
      });
      groups.forEach(function (group) {
        var visible = group.querySelectorAll("[data-course-card]:not([hidden])").length;
        group.hidden = !visible;
        group.querySelector("[data-course-group-count]").textContent = "(" + visible + ")";
      });
      result.textContent = "Showing " + visibleCount + " of " + cards.length + " courses and studies.";
    }

    levelFilter.addEventListener("change", applyFilters);
    statusFilter.addEventListener("change", applyFilters);
    form.addEventListener("reset", function () { window.setTimeout(applyFilters, 0); });
  }());
</script>
