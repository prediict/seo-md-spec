---
spec: "0.1"
id: debouchage-laval-metas
title: Réécrire le title et la meta description de la page Débouchage à Laval
site: https://www.plomberie-riviere.example
cms: wordpress
cms_detail: Yoast SEO
language: fr-CA
action: metadata
scope: element
priority: P1
effort: minutes
target:
  status: existing
  url: https://www.plomberie-riviere.example/services/debouchage-laval/
evidence:
  source: [search-console]
  period: 2026-09-01/2026-11-30
  queries:
    - query: debouchage laval
      clicks: 14
      impressions: 2310
      position: 4.2
    - query: plombier debouchage laval
      clicks: 6
      impressions: 870
      position: 3.8
  note: La page est en haut de la première page mais son taux de clic reste sous 1 %, alors que la requête porte une urgence.
created: 2026-12-19
author: Prediict
---

## Why

Sur trois mois, la page reçoit 3 180 impressions pour les deux requêtes principales et seulement 20 clics, soit un taux de clic de 0,6 % à une position moyenne de 4. Le title actuel commence par le nom de l'entreprise et ne contient ni Laval ni la notion d'urgence, deux mots que les internautes tapent. On garde la page et l'URL, on change seulement ce qui s'affiche dans les résultats.

## Changes

| Element | Current | New |
|---|---|---|
| title | Plomberie Rivière - Services | Débouchage à Laval 24 h/24 - intervention en 1 h |
| meta description | Plomberie Rivière offre plusieurs services de plomberie. | Drain ou toilette bouché à Laval ? Un plombier arrive en moins d'une heure, jour et nuit, avec caméra d'inspection et prix annoncé avant de commencer. |

## Steps

1. Dans l'administration WordPress, ouvrir Pages, puis la page Débouchage à Laval.
2. Descendre jusqu'au bloc Yoast SEO et ouvrir l'onglet SEO.
3. Remplacer le champ Titre SEO par la valeur de la colonne New, sans variable `%%sitename%%`.
4. Remplacer le champ Méta description par la valeur de la colonne New.
5. Cliquer sur Mettre à jour, puis vider le cache du site si une extension de cache est active.

## Acceptance

- [ ] Le code source de https://www.plomberie-riviere.example/services/debouchage-laval/ contient `<title>Débouchage à Laval 24 h/24 - intervention en 1 h</title>`.
- [ ] La balise `meta name="description"` contient le nouveau texte, à l'identique.
- [ ] L'URL répond toujours 200 et la balise canonical pointe toujours vers elle-même.
- [ ] Dans 28 jours, comparer le taux de clic des deux requêtes dans Search Console à celui de la période de référence.

## Rollback

Remettre les deux valeurs de la colonne Current dans les champs Yoast SEO et enregistrer.
