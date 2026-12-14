---
permalink: /
title: "About Me"
author_profile: true
redirect_from:
  - /about/
  - /about.html
---

<div class="academic-collection academic-home">
  <section class="academic-card academic-home__intro" aria-labelledby="home-intro-heading">
    <p class="academic-card__eyebrow">Undergraduate Mathematics · UC Berkeley</p>
    <h2 class="academic-home__title" id="home-intro-heading">Mathematics, Logic, and Education</h2>
    <p>I am a second-year undergraduate studying mathematics at the University of California, Berkeley, with a CalTeach minor in progress. My interests include number theory, model theory, and set theory, especially connections between number theory and mathematical logic.</p>
    <ul class="academic-tags" aria-label="Mathematical interests">
      <li>Number Theory</li><li>Model Theory</li><li>Set Theory</li><li>Mathematical Logic</li>
    </ul>
    <nav class="academic-resources academic-home__links" aria-label="Featured links">
      <a class="academic-button academic-button--primary" href="{{ '/files/cv.pdf' | relative_url }}">Download PDF CV</a>
      <a class="academic-button" href="{{ '/cv/' | relative_url }}">Web CV</a>
      <a class="academic-button" href="{{ '/portfolio/' | relative_url }}">Research &amp; Writing</a>
    </nav>
  </section>

  <section class="academic-home__focus" aria-labelledby="home-focus-heading">
    <h2 id="home-focus-heading">Current Academic Focus</h2>
    <div class="academic-card">
      <p>I am preparing for planned graduate coursework in metamathematics of set theory, while completing mathematics courses and CalTeach fieldwork. I am also interested in how students share and revise mathematical conjectures.</p>
      <p class="academic-home__planned"><strong>Planned:</strong> MATH 236: Metamathematics of Set Theory (Spring 2027).</p>
    </div>
  </section>

  <section class="academic-home__navigation" aria-labelledby="home-navigation-heading">
    <h2 id="home-navigation-heading">Explore the Site</h2>
    <div class="academic-navigation-cards">
      <a class="academic-card academic-navigation-card" href="{{ '/portfolio/' | relative_url }}"><span class="academic-card__eyebrow">Papers and Projects</span><span class="academic-card__title">Research &amp; Writing</span><span class="academic-card__summary">Expository mathematics reports and education research.</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/talks/' | relative_url }}"><span class="academic-card__eyebrow">Presentations</span><span class="academic-card__title">Talks</span><span class="academic-card__summary">Research presentations and academic talks.</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/teaching/' | relative_url }}"><span class="academic-card__eyebrow">CalTeach</span><span class="academic-card__title">Teaching</span><span class="academic-card__summary">Classroom instruction, tutoring, and teaching support.</span></a>
      <a class="academic-card academic-navigation-card" href="{{ '/coursework/' | relative_url }}"><span class="academic-card__eyebrow">Academic Record</span><span class="academic-card__title">Coursework</span><span class="academic-card__summary">Completed, ongoing, and planned courses and studies.</span></a>
    </div>
  </section>

  <section class="academic-home__highlights" aria-labelledby="home-highlights-heading">
    <h2 id="home-highlights-heading">Academic Activities and Recognition</h2>
    <ul class="academic-highlight-list">
      <li class="academic-card">Runner-up, UC Berkeley Integration Bee (2026).</li>
      <li class="academic-card">Participant, William Lowell Putnam Mathematical Competition (2025, 2026).</li>
      <li class="academic-card">Problem writer and volunteer for the Berkeley Math Tournament, contributing to calculus and discrete mathematics problems and the Integration Bee.</li>
    </ul>
  </section>

  <section class="academic-home__projects" aria-labelledby="home-projects-heading">
    <h2 id="home-projects-heading">Selected Projects</h2>
    <div class="academic-card-list">
      {% assign featured_projects = site.portfolio | sort: "project_order" | slice: 0, 2 %}
      {% for project in featured_projects %}
        {% include portfolio-card.html project=project compact=true %}
      {% endfor %}
    </div>
    <p><a class="academic-card__detail-link" href="{{ '/portfolio/' | relative_url }}">View all research and writing</a></p>
  </section>

  <section class="academic-home__personal" aria-labelledby="home-personal-heading">
    <h2 id="home-personal-heading">Other Interests</h2>
    <p>Outside mathematics, I enjoy chess, including competing with the Berkeley Chess Team in the Collegiate Chess League, piano, philosophy, and creating videos.</p>
  </section>
</div>
