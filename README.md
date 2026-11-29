# libc-pipeline

Pipeline multi-agents qui fait écrire des fonctions de la libc en C par un LLM local, puis les **vérifie de façon déterministe** : conformité à la norme 42, compilation stricte, anti-triche sur les symboles, et comparaison avec la vraie libc sous AddressSanitizer et UBSan. En cas d'erreur, deux agents reviewers traduisent la sortie des outils en consignes de correction pour l'agent qui code, dans la limite d'un budget de tentatives par fonction.

Tout tourne en local avec [Ollama](https://ollama.com) et `qwen2.5-coder:7b` : pas d'API, pas de clé.

## Architecture

```
                 specs/<fonction>.yaml
                          │
                          ▼
              ┌───────────────────────┐
     ┌───────►│  Agent 1 — coder      │  LLM : écrit my_<fonction>.c
     │        └───────────┬───────────┘
     │                    ▼
     │        c_formatter_42 + header 42          (déterministe)
     │                    │
     │          ┌─────────┴──────────┐
     │          ▼                    ▼
     │   ┌─────────────┐     ┌───────────────────────────────────┐
     │   │ norminette  │     │ gcc -Werror → nm -u → ASan/UBSan   │  (déterministe :
     │   │             │     │ test C différentiel vs libc        │   donne le verdict)
     │   └──────┬──────┘     └────────────────┬──────────────────┘
     │          ▼                             ▼
     │   Agent 2 — reviewer norme      Agent 3 — reviewer tests     LLM : explique
     │          └──────────────┬──────────────┘                    l'erreur
     │                         ▼
     │            OK ? → fonction validée
     └─ KO et budget restant ← feedback fusionné (explication + sortie brute)
```

**Le verdict ne vient jamais d'un LLM.** Seuls les codes de retour de la norminette et du binaire de test décident si une fonction passe. Les agents 2 et 3 ne sont appelés qu'en cas d'échec, et leur seul rôle est de rédiger le feedback pour l'agent 1.

## Résultats

13 fonctions, `qwen2.5-coder:7b`, `seed 42`. Chaque ligne ajoute une brique au pipeline :

| Configuration | Validées | Ce que ça mesure |
|---|---|---|
| Modèle seul (1 tentative, sans formateur) | 5/13 (38 %) | le LLM brut |
| + `c_formatter_42` (1 tentative) | 9/13 (69 %) | les erreurs d'espacement éliminées de façon déterministe |
| + boucle de correction (5 tentatives) | **10/13 (77 %)** | l'apport des agents 2 et 3 |

- **Le formateur** fait passer 4 fonctions de plus. Sans lui, plus de 70 % des erreurs du modèle seul sont des tabulations ou des espaces (`SPACE_REPLACE_TAB`, `TOO_FEW_TAB`, `SPACE_BEFORE_FUNC`) : des erreurs mécaniques qu'un 7B ne corrige pas de façon fiable, même avec un feedback précis.
- **La boucle de correction** rattrape `calloc` : un `for` interdit à la tentative 1, réécrit en `while` à la tentative 2 grâce au feedback de l'agent 2.
- **Les trois échecs** sont des erreurs de logique que le 7B ne corrige pas :
  - `strlcpy` : il renvoie le nombre de caractères copiés au lieu de `strlen(src)` ;
  - `atoi` : il accumule en positif, ce qui fait déborder `-2147483648` (UBSan le détecte), puis il oscille entre ternaire interdit et fonction trop longue ;
  - `memmove` : l'agent 3 se trompe de branche dans son diagnostic, et le coder reste bloqué sur un mauvais conseil.

Le rapport complet, avec le détail par fonction et les erreurs les plus fréquentes, est dans [results/REPORT.md](results/REPORT.md). Les logs de chaque tentative (code, sorties brutes, feedbacks) sont dans `results/<run>/`.

## Choix techniques

**Vérification**
- **Anti-triche** : rien n'empêche un LLM d'écrire `return (strlen(s));`. Le code généré est compilé seul, puis `nm -u` liste ses symboles externes, comparés à la whitelist de la spec (`malloc` pour `strdup` et `calloc`, rien pour les autres). La compilation se fait en `-O0 -fno-builtin`, sinon gcc peut remplacer de lui-même une boucle par un appel à `strlen` ou `memset`, ce qui déclencherait l'anti-triche à tort.
- **Tests différentiels** : chaque test C appelle `my_<f>` et la vraie fonction sur les mêmes entrées. L'oracle est la libc, jamais le LLM. Les pièges sont couverts : octets non ASCII, `c` converti en `char`, chevauchement pour `memmove`, overflow de `nmemb * size` dans `calloc`, `INT_MIN` pour `atoi`, valeur de retour de `strlcpy` après troncature. Les tests de `strncmp`, `memmove`, `atoi` et `strlcpy` ajoutent 1000 entrées aléatoires avec un seed fixe.
- **Sanitizers** : ASan et UBSan avec `-fno-sanitize-recover=all`, pour qu'un comportement indéfini fasse vraiment échouer le test (par défaut, UBSan affiche l'erreur et continue). LeakSanitizer détecte les fuites de `strdup` et `calloc`.
- **Comportements indéfinis explicites** : `NULL`, overflow d'`atoi`, chevauchement pour `memcpy`… Ces cas sont décrits comme hors contrat dans la spec et ne sont pas testés : on ne compare pas des comportements indéfinis.

**Sandbox**
- Le binaire de test exécute du code écrit par un LLM. Il tourne sans réseau (`unshare -rn`, quand le système le permet), avec un timeout, une limite de temps CPU, aucun fichier de plus de 1 Mo, pas de core dump et un environnement minimal.
- Il n'y a pas de limite de mémoire virtuelle, car ASan réserve des téraoctets d'espace d'adressage.

**Agents**
- **Le header 42 est ajouté par le pipeline** : un 7B ne recopie pas 11 lignes alignées au caractère près. Les numéros de ligne de la norminette et d'ASan sont recalés sur le code sans header, celui que voit le coder.
- **L'historique du coder contient le code formaté**, pour que les numéros de ligne des feedbacks correspondent à ce qu'il croit avoir écrit.
- **Les feedbacks contiennent toujours la sortie brute** sous l'explication du reviewer : si le LLM se trompe de diagnostic, la vérité reste visible.
- **Les sorties des outils sont nettoyées** avant d'être données aux LLM : lignes longues coupées, rapport ASan arrêté à la ligne `SUMMARY`. Sans ça, les 40 lignes de shadow bytes noient le 7B : sur un off-by-one, il inventait un problème de `NULL`.
- **Les règles du prompt sont appliquées dans le code quand le modèle ne les respecte pas.** Le prompt des reviewers interdit de réécrire le code, mais un 7B le fait quand même. Les blocs de code sont donc retirés de leurs explications. Si le coder renvoie un code identique à la tentative précédente, l'orchestrateur le lui signale et augmente sa température.

## Installation

Prérequis : Linux (ou WSL2), `gcc`, Python 3.10+ et [Ollama](https://ollama.com).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

ollama pull qwen2.5-coder:7b
```

## Utilisation

```bash
# Générer et valider une ou plusieurs fonctions
python -m pipeline run strlen memcpy
python -m pipeline run all

# Options : budget, formateur, seed, modèle, nom du run
python -m pipeline run all --max-attempts 1 --no-format --seed 42 --label modele_seul
python -m pipeline run all --model qwen2.5-coder:14b

# Rapport sur le dernier run, ou comparaison de plusieurs runs
python -m pipeline.report
python -m pipeline.report results/<run_a> results/<run_b> -o results/REPORT.md

# Tests des outils du pipeline (sans LLM)
python -m pytest

# Lancer un test C à la main
make -C tests FUNC=strlen SRC=fixtures/ok.c
```

Chaque agent peut aussi être lancé seul :

```bash
python -m pipeline.agents.coder specs/strlen.yaml
python -m pipeline.agents.norm_reviewer workspace/my_strlen.c
python -m pipeline.agents.test_reviewer specs/strlen.yaml workspace/my_strlen.c
```

## Ajouter une fonction

1. Créer `specs/<fonction>.yaml` : nom, prototype, description (comportements indéfinis compris), includes, fonctions autorisées, fonction de référence et fichier de test.
2. Créer `tests/test_<fonction>.c`, qui compare `my_<fonction>` à la libc. Il affiche `[FAIL] ... expected=... got=...`, fait un `fflush(stdout)` après chaque ligne (sinon la sortie est perdue si ASan arrête le programme) et renvoie 0 si tous les tests passent.
3. Lancer `python -m pipeline run <fonction>`.

## Structure

```
config.yaml              modèles, températures, seed, budget, chemins
specs/                   contrat de chaque fonction (YAML)
prompts/                 system prompts des trois agents
pipeline/
  __main__.py            CLI : python -m pipeline run ...
  orchestrator.py        boucle de correction, budget, logs
  report.py              métriques et comparaison de runs
  agents/
    coder.py             agent 1 : génération du code (Ollama)
    norm_reviewer.py     agent 2 : norminette → feedback
    test_reviewer.py     agent 3 : tests → feedback
  tools/
    tester.py            compilation, nm, sandbox, exécution
    norm.py              norminette
    formatter.py         c_formatter_42
    header.py            header 42
tests/
  test_<fonction>.c      tests différentiels contre la libc
  test_tools.py          tests pytest des outils
  fixtures/              versions de my_strlen écrites à la main (correcte, buggées, hors norme)
results/                 logs JSON par run et REPORT.md
```

## Limites et pistes

- **Taille du modèle** : un 7B suit mal les règles complexes (pas de ternaire, 25 lignes max) et se trompe parfois de diagnostic en tant que reviewer. L'option `--model` permet de comparer avec un modèle plus gros, ou d'utiliser un modèle différent par agent dans `config.yaml`.
- **Une seule fonction par fichier** : la norme limite chaque fonction à 25 lignes, et autoriser des fonctions auxiliaires `static` aiderait pour `atoi`.
- **Sandbox** : les limites système et l'isolation réseau ne remplacent pas un conteneur. Un Dockerfile sans réseau serait l'étape suivante.
- **Reproductibilité** : le seed rend les réponses d'Ollama reproductibles sur une même machine, mais pas forcément d'une machine ou d'une version d'Ollama à l'autre.
- **glibc** : `strlcpy` n'existe dans la glibc que depuis la version 2.38.
