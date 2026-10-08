# Plan 4 - le redimensionnement garde la grille carree (passe de correction 1)

**Source.** audit.md, audit final, point 4 : `_on_resize` dans render_map appelle relim() et autoscale_view(), qui peuvent ecraser les limites de la grille et perdre l'aspect carre exige par spec.md.

1. Dans `render_map.py`, `_on_resize` ne doit appeler ni relim ni autoscale_view. Il reapplique set_xlim(0, cols * cell_size), set_ylim(0, rows * cell_size) et set_aspect('equal', adjustable='box'), puis demande un redessin.
2. Dans `tests/test_render_map.py`, ajouter un test : apres avoir dessine un chemin puis appele `_on_resize(None)`, les limites couvrent toute la grille et l'aspect est egal (get_aspect() peut renvoyer 'equal' ou 1.0, accepter les deux). Ajouter un test d'echec : `_on_resize(None)` fonctionne aussi quand aucun chemin n'a encore ete dessine.

**Termine quand** toute la suite de tests passe.