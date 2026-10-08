pk c docs que signifie # Progress - passe de correction 1

## plan1.md
- [x] app.py : un axes par controle, Button(ax, label), TextBox(ax, label, initial)
- [x] config.json : rectangles des controles, lus avec des cles explicites
- [x] tests/test_app.py : test de construction et test d'echec sur cle absente

- [x] tests/test_app.py : mock du monde, noms r_dot/angle_dot, verifications reelles (corrige a la main)
- [x] tests pass

## plan2.md
- [x] app.py : minuteur matplotlib, un echantillon par appel, sans recursion ni pause
- [x] config.json : time.frame_interval_ms
- [x] tests/test_app.py : un pas, start/stop, fin de trajectoire, start avant compute
- [x] tests pass
- [x] audit: remove hardcoded heading fallback in app.py - utilise record.get('angle', 0.0) explicite
- [x] audit: add failure path tests for animation in test_app.py - tests sans trajectoire et trajectoire vide

## plan3.md
- [x] tests/test_arcs.py : arc (43,11)->(11,43) en collision alors que le segment droit est libre
- [x] tests/test_arcs.py : cas temoin sans collision
- [x] tests pass

## plan4.md
- [x] render_map.py : _on_resize garde les limites de toute la grille et l'aspect carre
- [x] tests/test_render_map.py : redimensionnement apres un chemin, et sans chemin
- [x] tests pass
- [x] audit: remove hardcoded robot vertices and color fallback in render_map.py
- [x] audit: improve error message for missing obstacle config in render_map.py (corrige a la main)
- [x] corrections a la main : rotation robot, paire (trajectoire, collisions), boutons, horloge, taille robot

## final audit
- [x] code audited and reviewed, problems listed (7 remarques dans audit.md, non bloquantes)
