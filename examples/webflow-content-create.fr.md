---
spec: "0.1"
id: guide-thermopompe-froid-extreme
title: Créer l'article sur le rendement d'une thermopompe par grand froid
site: https://www.climatique-nord.example
cms: webflow
cms_detail: Collection Blog
language: fr-CA
action: content-create
scope: page
priority: P2
effort: days
target:
  status: to-create
  parent_url: https://www.climatique-nord.example/blog
  slug: /blog/thermopompe-grand-froid
  template: Blog Posts Template
evidence:
  source: [search-console, serp]
  period: 2026-06-01/2026-11-30
  queries:
    - query: thermopompe -30 degrés
      clicks: 0
      impressions: 1460
      position: 24.5
    - query: thermopompe fonctionne à quelle température
      clicks: 2
      impressions: 990
      position: 18.2
  note: Le site apparaît sur ces requêtes avec sa page de service, qui ne traite pas la question. Aucun contenu du site n'y répond.
created: 2026-12-19
---

## Why

Le site cumule 2 450 impressions en six mois sur des questions de rendement par grand froid, avec la page de service en deuxième ou troisième page parce qu'elle ne répond pas à la question. Les résultats en tête sont des articles explicatifs avec des chiffres de rendement par température. Un article dédié, relié à la page de service, peut capter ces requêtes sans affaiblir la page commerciale.

## Changes

| Element | Current | New |
|---|---|---|
| slug | - | /blog/thermopompe-grand-froid |
| title | - | Thermopompe par grand froid : jusqu'à quelle température ? |
| meta description | - | À -15, -25 ou -30 °C, que reste-t-il du rendement d'une thermopompe ? Chiffres par modèle, rôle du chauffage d'appoint et réglages pour l'hiver québécois. |
| h1 | - | Une thermopompe fonctionne-t-elle encore à -30 °C ? |
| Plan des intertitres | - | Voir Plan de l'article |

### Plan de l'article

```text
H2 Ce que veut dire « fonctionner » à -30 °C
H2 Le rendement selon la température extérieure
   H3 Tableau : COP moyen à 8, -8, -15, -25 et -30 °C
H2 Thermopompe standard ou modèle grand froid
H2 Le chauffage d'appoint : quand il prend le relais
H2 Réglages à faire avant l'hiver
H2 FAQ
   H3 Faut-il éteindre la thermopompe quand il fait -30 ?
   H3 Le dégivrage consomme-t-il beaucoup ?
   H3 Une thermopompe peut-elle chauffer seule toute la maison ?
```

Les chiffres de rendement viennent des fiches techniques des fabricants et d'une source publique sur les essais par temps froid, citées avec leur lien dans l'article.

## Internal links

| From | Anchor | To |
|---|---|---|
| /blog/thermopompe-grand-froid | installation de thermopompe grand froid | https://www.climatique-nord.example/services/installation-thermopompe |
| https://www.climatique-nord.example/services/installation-thermopompe | rendement d'une thermopompe par grand froid | /blog/thermopompe-grand-froid |

## Steps

1. Dans le Designer Webflow, ouvrir CMS, puis la collection Blog, et cliquer sur New Blog Post.
2. Saisir le nom, puis le slug `thermopompe-grand-froid` (Webflow ajoute `/blog/` à partir de la collection).
3. Dans les champs SEO de l'article, coller le title et la meta description de la colonne New.
4. Rédiger le contenu dans le champ Rich Text selon le plan, le H1 dans le champ Titre affiché par le gabarit.
5. Ajouter le lien vers la page de service dans le paragraphe sur les modèles grand froid.
6. Ouvrir la page Installation de thermopompe et ajouter le lien inverse dans la section Questions fréquentes.
7. Publier sur le domaine principal.

## Acceptance

- [ ] https://www.climatique-nord.example/blog/thermopompe-grand-froid répond 200 et figure dans le sitemap.xml.
- [ ] La page contient un seul H1, identique à la valeur de la colonne New.
- [ ] Le tableau des COP cite au moins une source avec son lien.
- [ ] Les deux liens internes du tableau sont présents dans le HTML publié, avec ces ancres.
- [ ] Demander l'indexation de l'URL dans Search Console le jour de la publication.
