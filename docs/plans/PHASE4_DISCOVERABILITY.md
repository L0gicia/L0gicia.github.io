# Phase 4 — Discoverability

Status: bounded implementation candidate; public activation limited to existing approved profile and academic records. Started from `origin/master` `76c4dc115f0d68418bce1ed94dff9b6242bf4a99`.

## Evidence and scope

Live inspection of `/`, `/coursework/`, `/cv/`, `/portfolio/lie-algebras-decompositions/`, `/sitemap.xml`, `/robots.txt`, `/basement/`, and `/images/profile.png` found canonical URLs on all representative pages, successful sitemap generation with coursework/CV/portfolio/teaching/talk URLs included, and no Basement URL in the sitemap. Basement returned HTTP 200 and the repository's rendered contract already emits `noindex, nofollow`; its sitemap exclusion and AI disclosure remain unchanged.

The title tags were route-specific. Home, coursework, and CV descriptions fell through to the generic site description; work pages used their truthful excerpts. Ordinary pages had no Open Graph image; the work page had neither `twitter:card` nor image because no Twitter account is configured. Person JSON-LD emitted `sameAs: null`; Organization/logo JSON-LD was dormant. Existing portrait assets are generic silhouettes, not approved portraits. This change uses the existing local favicon as a modest absolute preview image and does not activate those placeholders.

## Changes

- Add specific descriptions for homepage, coursework, and CV, preserving route and title values.
- Emit Open Graph descriptions for every route and a reusable absolute first-party image for indexable/public routes; suppress Open Graph and Twitter preview images on Basement.
- Populate Person identity metadata only with the configured name and public GitHub URL.
- Add minimal `ScholarlyArticle` JSON-LD to portfolio, teaching, talks, and academic-record detail routes using existing title, excerpt/description, canonical URL, and site author name/profile URL. No DOI, ORCID, citation export, journal/publisher status, or inferred identifiers are emitted.
- Add browser regression assertions for representative rendered metadata and the Basement exclusion contract.

## Acceptance and limits

Preserve permanent routes, canonical behavior, sitemap/robots contract, exact Basement disclosure, privacy behavior, and four browser projects plus existing required checks. Test emitted HTML and fetched first-party image bytes. Search engine indexing and social platform rendering are controlled by third parties and cannot be guaranteed. No Search Console ownership/verification or account settings are touched. No new service, dependency, tracking, hosting configuration, or academic facts are introduced.

## Deferred

An owner-approved personal/social preview image would improve share cards. No appropriate approved portrait exists among current assets. External profile identifiers beyond GitHub and all publication identifiers/statuses remain unclaimed. Search Console/Bing setup is out of scope absent owner account action.
