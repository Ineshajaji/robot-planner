# Plan 1 - construction des controles (passe de correction 1)

**Source.** Suite de tests : les 6 tests de tests/test_app.py echouent tous a la ligne 73 de app.py, dans _setup_controls : "TypeError: Image data of dtype <U7 cannot be converted to float".

**Cause.** La signature est `matplotlib.widgets.Button(ax, label, image=None, color, hovercolor)`. Le code passe un tuple rectangle en 2e argument et le libelle en 3e, donc le texte 'Compute' est pris pour une IMAGE. De meme, `matplotlib.widgets.TextBox(ax, label, initial='')` ne prend pas de rectangle et n'a pas de mot-cle `val`. En matplotlib, chaque widget doit avoir SON PROPRE axes.

1. Dans `app.py`, `_setup_controls` : creer un axes par controle avec `self.fig.add_axes(rect)`, puis construire `Button(ax_compute, 'Compute')`, `Button(ax_start, 'Start')`, `Button(ax_stop, 'Stop')` et `TextBox(ax_final, 'Final time (s)', initial=str(temps final par defaut))`. Placer le texte du temps ecoule dans son propre axes, juste a droite de Stop. Ne jamais passer de rectangle a Button ni a TextBox.
2. Dans `config.json`, ajouter une section `controls` contenant cinq rectangles [left, bottom, width, height] en coordonnees de la figure : compute, start, stop, clock, final_time. Les lire dans `app.py` avec des cles explicites, pour qu'une cle absente leve une KeyError qui la nomme.
3. Dans `tests/test_app.py`, ajouter un test verifiant que l'application construit trois boutons nommes Compute, Start et Stop, et une zone de texte affichant le temps final par defaut de la configuration. Ajouter un test d'echec : une configuration sans `controls` leve une KeyError qui nomme cette cle.

**Termine quand** toute la suite de tests passe.