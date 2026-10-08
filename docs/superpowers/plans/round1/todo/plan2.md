# Plan 2 - animation non bloquante (passe de correction 1)

**Source.** audit.md, audit final, point 1 : `_animate_step` est appele de facon synchrone et s'appelle lui-meme, donc la fenetre se fige ou le robot arrive instantanement au lieu de se deplacer en direct.

1. Dans `app.py`, remplacer cette boucle par un minuteur matplotlib : dans __init__, creer `self.timer = self.fig.canvas.new_timer(interval=...)` puis `self.timer.add_callback(self._animate_step)`. `on_start` demarre le minuteur, `on_stop` l'arrete. `_animate_step` avance d'exactement UN echantillon par appel, ne s'appelle jamais lui-meme, ne fait jamais de pause, et arrete le minuteur apres le dernier echantillon. Supprimer tous les `time.sleep`.
2. Dans `config.json`, ajouter `time.frame_interval_ms` avec la valeur 50, lue explicitement dans `app.py`.
3. Dans `tests/test_app.py` : un appel a `_animate_step` augmente `current_index` d'exactement 1 ; `on_start` puis `on_stop` laisse `is_running` a False ; apres le dernier echantillon, `is_running` vaut False ; test d'echec : `on_start` avant Compute ne lance pas l'animation.

**Termine quand** toute la suite de tests passe.