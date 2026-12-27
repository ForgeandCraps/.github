# Comparer les branches des douze projets

Le script lit les références Git publiques avec `git ls-remote`. Il ne télécharge pas les fichiers du projet, ne pousse aucun changement et ne demande aucune clé. Prérequis : Git et Python 3.10 ou plus récent.

```sh
git clone https://github.com/ForgeandCraps/.github.git atelier-forge
cd atelier-forge
python3 scripts/check_forks.py
python3 scripts/check_forks.py --repo Le-vaisseau
python3 scripts/check_forks.py --all
```

Le contrôle standard compare `main` partout, `results` pour Omnitest, `lh-germes-playtest-01` pour LeGerme et toutes les branches du Vaisseau, de nimGen_pyGen et du noyau universel. L’option `--all` inclut chaque branche des deux côtés pour tous les projets. Une branche de travail présente seulement dans une organisation est attendue tant qu’elle reste indépendante.

| Sortie | Lecture | Suite |
| --- | --- | --- |
| 0 · OK | Toutes les références contrôlées concordent. | Conserver le SHA pour la reproduction. |
| 1 · DIFF | Les commits diffèrent ou une branche manque. Le tiret indique le côté absent. | Examiner les deux historiques avant de décider du sens de synchronisation. |
| 2 · ERROR | Un dépôt est inaccessible ou illisible. | Contrôler Git et la connexion. Le bilan est incomplet. |

Une différence ne suffit pas à identifier le côté en retard. Une branche de travail peut avoir des commits propres au fork. Ne pas la remplacer par celle du dépôt d’origine. Les lectures sont successives et un envoi simultané peut modifier les résultats.

Pour lancer les tests locaux sans accès réseau, utiliser `python3 scripts/test_check_forks.py`.
