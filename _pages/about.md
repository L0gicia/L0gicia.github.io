---
permalink: /
title: "About Me"
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

{% assign academic = site.data.academic %}
<div class="academic-collection academic-home">
  <section class="academic-card academic-home__intro" aria-labelledby="home-intro-heading">
    <p class="academic-card__eyebrow">{{ academic.homepage.eyebrow | escape }}</p>
    <h2 class="academic-home__title" id="home-intro-heading">{{ academic.homepage.title | escape }}</h2>
    <p>{{ academic.homepage.introduction | escape }}</p>
    <p>{{ academic.interests_summary | escape }}</p>
    <p class="academic-home__focus-inline"><strong>Current focus:</strong> {{ academic.homepage.focus | escape }}</p>
    <ul class="academic-tags" aria-label="Mathematical interests">
      {% for interest in academic.homepage.interests %}<li>{{ interest | escape }}</li>{% endfor %}
    </ul>
    <nav class="academic-resources academic-home__links" aria-label="Featured links">
      <a class="academic-button academic-button--primary" href="{{ '/files/cv.pdf' | relative_url }}">Download PDF CV</a>
      <a class="academic-button" href="{{ '/cv/' | relative_url }}">Web CV</a>
      <a class="academic-button" href="{{ '/portfolio/' | relative_url }}">Research &amp; Writing</a>
    </nav>
  </section>

  <section class="academic-home__navigation" aria-labelledby="home-navigation-heading">
    <h2 id="home-navigation-heading">Explore the Site</h2>
    <div class="academic-navigation-cards">
      <a class="academic-card academic-navigation-card" href="{{ '/portfolio/' | relative_url }}"><span class="academic-card__eyebrow">Papers and Projects</span><span class="academic-card__title">Research &amp; Writing</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/talks/' | relative_url }}"><span class="academic-card__eyebrow">Presentations</span><span class="academic-card__title">Talks</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/teaching/' | relative_url }}"><span class="academic-card__eyebrow">CalTeach</span><span class="academic-card__title">Teaching</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/coursework/' | relative_url }}"><span class="academic-card__eyebrow">Academic Record</span><span class="academic-card__title">Coursework</span></a>
    </div>
  </section>

  <section class="academic-home__highlights" aria-labelledby="home-highlights-heading">
    <h2 id="home-highlights-heading">Academic Activities and Recognition</h2>
    <ul class="academic-highlight-list">
      {% for honor in academic.honors %}<li>{{ honor | escape }}</li>{% endfor %}
      {% for activity in academic.service %}{% if activity.homepage %}<li>{{ activity.title | escape }} for the {{ activity.organization | escape }}, {{ activity.summary | escape }}</li>{% endif %}{% endfor %}
    </ul>
  </section>

  <section class="academic-home__projects" aria-labelledby="home-projects-heading">
    <h2 id="home-projects-heading">Selected Projects</h2>
    <div class="academic-card-list">
      {% assign featured_projects = site.portfolio | where: "homepage", true | sort: "project_order" %}
      {% for project in featured_projects %}{% include portfolio-card.html project=project compact=true %}{% endfor %}
    </div>
    <p><a class="academic-card__detail-link" href="{{ '/portfolio/' | relative_url }}">View all research and writing</a></p>
  </section>

  <section class="academic-home__personal" aria-labelledby="home-personal-heading">
    <h2 id="home-personal-heading">Other Interests</h2>
    <p>{{ academic.homepage.personal_interests | escape }}</p>
  </section>
</div>
