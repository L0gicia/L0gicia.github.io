---
layout: single
title: "Coursework"
permalink: /coursework/
author_profile: true
---

Selected mathematics and mathematics education coursework, directed reading, and independent study. Planned courses are listed separately and are subject to change.

{% for section in site.data.coursework %}
<h2>{{ section.category | escape }}</h2>
<ul>
  {% for course in section.courses %}
  <li>
    {% if course.code %}<strong>{{ course.code | escape }}:</strong> {% endif %}
    {% if course.url %}<a href="{{ course.url | relative_url }}">{{ course.name | escape }}</a>{% else %}{{ course.name | escape }}{% endif %}
    {% if course.term %} <em>({{ course.term | escape }})</em>{% endif %}
    {% if course.instructor %} — Instructor: {{ course.instructor | escape }}{% endif %}
    {% if course.description %}<br>{{ course.description | escape }}{% endif %}
  </li>
  {% endfor %}
</ul>
{% endfor %}
