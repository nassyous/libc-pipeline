# Rapport du pipeline

## Résumé

| Run | Budget | Formateur | Fonctions | pass@1 | Validées | Tentatives moy. (validées) | Durée |
|---|---|---|---|---|---|---|---|
| results/2026-11-29_02-34-52_1_modele_seul | 1 | non | 13 | 5/13 (38 %) | 5/13 (38 %) | 1.00 | 76 s |
| results/2026-11-29_02-36-10_2_formateur | 1 | oui | 13 | 9/13 (69 %) | 9/13 (69 %) | 1.00 | 33 s |
| results/2026-11-29_02-43-01_3_boucle_complete | 5 | oui | 13 | 9/13 (69 %) | 10/13 (77 %) | 1.10 | 109 s |

## Détail par fonction — results/2026-11-29_02-34-52_1_modele_seul

| Fonction | Statut | Tentatives | Erreurs rencontrées | Durée |
|---|---|---|---|---|
| `my_atoi` | ❌ | 1/1 | norme:SPACE_REPLACE_TAB ×2, norme:DECL_ASSIGN_LINE ×2, norme:SPACE_BEFORE_FUNC, norme:NL_AFTER_VAR_DECL, norme:LINE_TOO_LONG, tests:tests | 17 s |
| `my_calloc` | ❌ | 1/1 | norme:SPACE_REPLACE_TAB ×15, norme:TOO_FEW_TAB ×13, norme:EMPTY_LINE_FUNCTION ×4, norme:SPACE_BEFORE_FUNC, norme:MISALIGNED_VAR_DECL, norme:FORBIDDEN_CS | 21 s |
| `my_isalpha` | ✅ | 1/1 | - | 1 s |
| `my_isdigit` | ✅ | 1/1 | - | 1 s |
| `my_memcpy` | ❌ | 1/1 | norme:SPACE_REPLACE_TAB ×7, norme:TOO_FEW_TAB ×5, norme:SPACE_BEFORE_FUNC, norme:MISALIGNED_VAR_DECL, norme:DECL_ASSIGN_LINE, norme:NL_AFTER_VAR_DECL, norme:RETURN_PARENTHESIS | 11 s |
| `my_memmove` | ❌ | 1/1 | norme:SPACE_BEFORE_FUNC, tests:tests | 6 s |
| `my_memset` | ❌ | 1/1 | norme:SPACE_BEFORE_FUNC, norme:SPACE_REPLACE_TAB, norme:DECL_ASSIGN_LINE, norme:NL_AFTER_VAR_DECL, norme:RETURN_PARENTHESIS | 4 s |
| `my_strchr` | ❌ | 1/1 | norme:SPACE_BEFORE_FUNC | 2 s |
| `my_strdup` | ✅ | 1/1 | - | 2 s |
| `my_strlcpy` | ❌ | 1/1 | norme:SPACE_BEFORE_FUNC, norme:SPACE_REPLACE_TAB, tests:tests | 6 s |
| `my_strlen` | ❌ | 1/1 | norme:SPACE_BEFORE_FUNC, norme:SPACE_REPLACE_TAB, norme:DECL_ASSIGN_LINE | 3 s |
| `my_strncmp` | ✅ | 1/1 | - | 2 s |
| `my_toupper` | ✅ | 1/1 | - | 1 s |

## Erreurs les plus fréquentes — results/2026-11-29_02-34-52_1_modele_seul

| Erreur | Occurrences |
|---|---|
| norme:SPACE_REPLACE_TAB | 27 |
| norme:TOO_FEW_TAB | 18 |
| norme:SPACE_BEFORE_FUNC | 8 |
| norme:DECL_ASSIGN_LINE | 5 |
| norme:EMPTY_LINE_FUNCTION | 4 |
| norme:NL_AFTER_VAR_DECL | 3 |
| tests:tests | 3 |
| norme:MISALIGNED_VAR_DECL | 2 |
| norme:RETURN_PARENTHESIS | 2 |
| norme:LINE_TOO_LONG | 1 |
| norme:FORBIDDEN_CS | 1 |

## Détail par fonction — results/2026-11-29_02-36-10_2_formateur

| Fonction | Statut | Tentatives | Erreurs rencontrées | Durée |
|---|---|---|---|---|
| `my_atoi` | ❌ | 1/1 | tests:tests | 6 s |
| `my_calloc` | ❌ | 1/1 | norme:FORBIDDEN_CS | 4 s |
| `my_isalpha` | ✅ | 1/1 | - | 1 s |
| `my_isdigit` | ✅ | 1/1 | - | 1 s |
| `my_memcpy` | ✅ | 1/1 | - | 2 s |
| `my_memmove` | ❌ | 1/1 | tests:tests | 5 s |
| `my_memset` | ✅ | 1/1 | - | 1 s |
| `my_strchr` | ✅ | 1/1 | - | 2 s |
| `my_strdup` | ✅ | 1/1 | - | 2 s |
| `my_strlcpy` | ❌ | 1/1 | tests:tests | 4 s |
| `my_strlen` | ✅ | 1/1 | - | 1 s |
| `my_strncmp` | ✅ | 1/1 | - | 2 s |
| `my_toupper` | ✅ | 1/1 | - | 1 s |

## Erreurs les plus fréquentes — results/2026-11-29_02-36-10_2_formateur

| Erreur | Occurrences |
|---|---|
| tests:tests | 3 |
| norme:FORBIDDEN_CS | 1 |

## Détail par fonction — results/2026-11-29_02-43-01_3_boucle_complete

| Fonction | Statut | Tentatives | Erreurs rencontrées | Durée |
|---|---|---|---|---|
| `my_atoi` | ❌ | 5/5 | tests:tests ×2, norme:TERNARY_FBIDDEN ×2, norme:TOO_MANY_LINES ×2, tests:compile | 35 s |
| `my_calloc` | ✅ | 2/5 | norme:FORBIDDEN_CS | 8 s |
| `my_isalpha` | ✅ | 1/5 | - | 1 s |
| `my_isdigit` | ✅ | 1/5 | - | 1 s |
| `my_memcpy` | ✅ | 1/5 | - | 2 s |
| `my_memmove` | ❌ | 5/5 | tests:tests ×5 | 27 s |
| `my_memset` | ✅ | 1/5 | - | 2 s |
| `my_strchr` | ✅ | 1/5 | - | 2 s |
| `my_strdup` | ✅ | 1/5 | - | 3 s |
| `my_strlcpy` | ❌ | 5/5 | tests:tests ×5 | 25 s |
| `my_strlen` | ✅ | 1/5 | - | 1 s |
| `my_strncmp` | ✅ | 1/5 | - | 2 s |
| `my_toupper` | ✅ | 1/5 | - | 1 s |

## Erreurs les plus fréquentes — results/2026-11-29_02-43-01_3_boucle_complete

| Erreur | Occurrences |
|---|---|
| tests:tests | 12 |
| norme:TERNARY_FBIDDEN | 2 |
| norme:TOO_MANY_LINES | 2 |
| tests:compile | 1 |
| norme:FORBIDDEN_CS | 1 |
