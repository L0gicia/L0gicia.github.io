---
layout: single
title: "Coursework"
permalink: /coursework/
author_profile: true
---

<div class="academic-collection academic-coursework">
  <p class="academic-collection__intro">A structured view of completed, ongoing, and planned mathematics and STEM education coursework, directed reading, and independent study.</p>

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
  <p class="academic-collection__summary" aria-label="Coursework summary">
    <span><strong>{{ course_count }}</strong> courses and studies</span>
    <span><strong>{{ completed_count }}</strong> completed</span>
    <span><strong>{{ ongoing_count }}</strong> ongoing</span>
    <span><strong>{{ planned_count }}</strong> planned</span>
  </p>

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

  <div class="course-groups" id="course-groups">
    {% for section in site.data.coursework %}
      <section class="course-group" data-course-group aria-labelledby="course-group-{{ section.category | slugify }}-{{ section.status }}">
        <h2 class="course-group__title" id="course-group-{{ section.category | slugify }}-{{ section.status }}">{{ section.category | escape }} <span>{{ section.status | replace: "-", " " | capitalize | escape }}</span></h2>
        <div class="academic-card-list">
          {% for course in section.courses %}
            {% assign course_status = course.status | default: section.status %}
            {% include coursework-card.html course=course level=section.level status=course_status category=section.category %}
          {% endfor %}
        </div>
      </section>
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
        group.hidden = !group.querySelector("[data-course-card]:not([hidden])");
      });
      result.textContent = "Showing " + visibleCount + " of " + cards.length + " courses and studies.";
    }

    levelFilter.addEventListener("change", applyFilters);
    statusFilter.addEventListener("change", applyFilters);
    form.addEventListener("reset", function () { window.setTimeout(applyFilters, 0); });
  }());
</script>
