<p align="center">
<img src="https://github.com/prediict.png" width="72" alt="Prediict">
</p>

<h1 align="center">seo-md-spec</h1>

<p align="center">
Un format ouvert pour les briefs d'action SEO : un fichier Markdown, un changement, prêt à être exécuté et vérifié par une personne ou un agent IA.
</p>

<p align="center">
<a href="SPEC.md"><b>Lire la spécification</b></a> ·
<a href="README.md">English</a> ·
<a href="examples/">Exemples</a> ·
<a href="schema/brief.schema.json">Schéma JSON</a> ·
<a href="AGENTS.md">Avec un agent</a>
</p>

---

Les audits SEO finissent en PDF que personne n'exécute. Les agents IA savent désormais modifier une page WordPress ou un thème Shopify, mais il leur faut des consignes assez précises pour agir sans deviner, et un moyen de savoir s'ils ont bien fait.

Un brief dans ce format dit quelle page, quel champ, quelle valeur coller, pourquoi (les chiffres Search Console derrière), comment le faire dans le CMS du site, comment le vérifier sur la page en ligne et comment revenir en arrière. Il refuse les deux erreurs classiques des recommandations SEO générées : viser une URL qui n'existe pas, et recommander une redirection ou un noindex sans preuve que la page a disparu.

Exemple complet : [examples/wordpress-metadata.fr.md](examples/wordpress-metadata.fr.md).

## Contenu du dépôt

| Chemin | Ce que c'est |
|---|---|
| [SPEC.md](SPEC.md) | Le format : champs de l'en-tête, types d'action, sections du corps, règles pour les agents (en anglais). |
| [schema/brief.schema.json](schema/brief.schema.json) | Schéma JSON (draft 2020-12) de l'en-tête. |
| [seomd/](seomd/) | `seomd`, un validateur Python sans dépendance. Il contrôle l'en-tête, les sections, la longueur du title et de la description, la syntaxe du JSON-LD, les cibles des liens internes et la preuve exigée pour les actions destructives. |
| [examples/](examples/) | Six briefs en français et en anglais pour WordPress, Shopify, Webflow, Wix et Squarespace, sur des sites fictifs. Tous passent le validateur. |
| [TEMPLATE.md](TEMPLATE.md) | Un brief vierge à copier. |
| [AGENTS.md](AGENTS.md) | Les consignes à donner à un agent IA qui exécute des briefs. |

## Valider un brief

```bash
pip install git+https://github.com/prediict/seo-md-spec
seomd examples/
seomd mon-brief.md --json
```

## Ce que le format impose

| Règle | Pourquoi |
|---|---|
| La cible est une URL du site, ou une page à créer avec sa page parente et son slug. | Les recommandations générées visent souvent des URL que personne n'a vérifiées. |
| Chaque valeur à coller est écrite en entier dans le tableau `Changes`. | Celui qui exécute ne doit jamais inventer de formulation. |
| La preuve et sa période figurent dans l'en-tête. | Un relecteur peut refuser un brief sans ouvrir un autre outil. |
| Une redirection exige un 404 ou un 410 constaté et sa date de vérification. Un noindex exige un code HTTP constaté. | Une page qui reçoit encore des clics ne se redirige pas parce que son nom ressemble à une autre. |
| Les critères d'acceptation doivent s'observer sur la page en ligne. | « Plus beau » ne se vérifie pas. |
| Une action, une cible par brief. | De petits briefs se relisent, se planifient et s'annulent un par un. |

## Qui écrit ces briefs

Le format vient des briefs d'action que [Prediict](https://prediict.ai/) rédige à partir de 100 % des données Search Console d'un site : une page cible, des valeurs prêtes à coller, des étapes adaptées au CMS. Les analyses et les prompts qui décident quoi changer restent dans Prediict ; ce dépôt publie la forme du livrable, pour que n'importe quel outil puisse en produire et que n'importe quel agent ou humain puisse les vérifier.

On peut écrire ces briefs à la main, les générer avec ses propres scripts ou demander à un LLM de remplir [TEMPLATE.md](TEMPLATE.md). Le validateur ne regarde pas d'où ils viennent.

## Licence

Spécification, schéma et exemples sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code du validateur sous licence MIT. Voir [LICENSE](LICENSE).

Du même auteur : [leak-atlas](https://github.com/blackcat-seo/leak-atlas) et [seo-humanizer](https://github.com/blackcat-seo/seo-humanizer) chez [BlackCat SEO](https://github.com/blackcat-seo).
