# Plan 3 - le test de l'arc qui deborde (passe de correction 1)

**Source.** audit.md, audit final, point 2, et section plan4 : test_trajectory_collision_bulge va de la cellule (1,1) a la cellule (62,62), dont le segment droit traverse deja l'obstacle. Le cas sur lequel insiste spec.md (l'arc touche l'obstacle alors que le segment droit est libre) n'est donc jamais teste.

1. Dans `tests/test_arcs.py`, reecrire test_trajectory_collision_bulge avec les deux cellules (43, 11) et (11, 43). Leurs centres sont tous deux a environ 45.0 de l'origine polaire : r reste constant et la trajectoire parcourue est un arc de cercle de rayon 45 environ, qui traverse l'obstacle pres de (31.8, 31.8). La corde droite entre elles suit x + y = 55 et ne touche pas l'obstacle, qui commence a x + y = 62. Le test doit verifier LES DEUX : la fonction line_of_sight existante du module planner dit que le segment droit est libre, ET la verification de l'arc signale une collision.
2. Dans `tests/test_arcs.py`, ajouter un cas temoin : un court segment loin de l'obstacle, de la cellule (5, 5) a la cellule (10, 5), ne signale aucune collision.
3. Ne modifier `arcs.py` que si le nouveau test montre que la verification de l'arc rate cette collision.

**Termine quand** toute la suite de tests passe.