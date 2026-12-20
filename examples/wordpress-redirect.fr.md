---
spec: "0.1"
id: redirection-ancienne-page-promo
title: Rediriger l'ancienne page de promotion hivernale qui répond 404
site: https://www.plomberie-riviere.example
cms: wordpress
cms_detail: extension Redirection
language: fr-CA
action: redirect
scope: element
priority: P2
effort: minutes
target:
  status: existing
  url: https://www.plomberie-riviere.example/promo-hiver-2025/
evidence:
  source: [http-check, search-console, crawl]
  http_status: 404
  checked_on: 2026-12-18
  period: 2026-09-01/2026-11-30
  queries:
    - query: plomberie riviere promo
      clicks: 9
      impressions: 140
      position: 2.1
  note: La page a été supprimée en mars. Elle reçoit encore des clics de recherche et trois liens externes, qui tombent sur une erreur.
created: 2026-12-19
---

## Why

L'URL répond 404 (vérifié le 18 décembre 2026), mais Search Console lui attribue encore 9 clics sur la période et le crawl trouve trois liens externes qui pointent vers elle. La promotion n'existe plus ; la page la plus proche pour ces visiteurs est la page des tarifs, qui reprend les offres en cours. Une redirection 301 récupère ces visites sans recréer un contenu périmé.

## Changes

| Element | Current | New |
|---|---|---|
| Réponse HTTP de /promo-hiver-2025/ | 404 | 301 vers https://www.plomberie-riviere.example/tarifs/ |

## Steps

1. Dans l'administration WordPress, ouvrir Outils, puis Redirection.
2. Ajouter une redirection : URL source `/promo-hiver-2025/`, URL cible `https://www.plomberie-riviere.example/tarifs/`, code 301.
3. Vérifier qu'aucune règle existante ne porte déjà sur cette URL source, pour éviter une chaîne.
4. Enregistrer.

## Acceptance

- [ ] `curl -I https://www.plomberie-riviere.example/promo-hiver-2025/` renvoie 301 avec `Location: https://www.plomberie-riviere.example/tarifs/`.
- [ ] https://www.plomberie-riviere.example/tarifs/ répond 200, sans autre redirection.
- [ ] L'URL n'apparaît plus dans le rapport Pages introuvables (404) de Search Console après la prochaine exploration.

## Rollback

Dans Outils, puis Redirection, désactiver la règle `/promo-hiver-2025/`. L'URL retrouvera sa réponse 404 d'origine.
