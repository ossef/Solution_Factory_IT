# FindME

Projet académique « Métro, Efrei, Dodo » visant à concevoir un moteur de calcul d’itinéraires et d’analyse du réseau de métro parisien, accompagné d’une interface Web développée avec Flask.

Les documents de référence, exemples et données du sujet sont conservés dans le dossier `ressources/`.

## Récupérer le projet

Clonez le dépôt puis placez-vous dans son dossier :

```bash
git clone https://github.com/Lekylouch/FindME.git
cd FindME
```

## Préparer l’environnement Python

Sous Windows, dans PowerShell :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sous Linux ou macOS :

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Organisation du travail

La branche `main` est la branche commune du projet et doit rester stable. Ne faites pas directement vos modifications sur `main`. Chacun crée une branche distincte pour chaque fonctionnalité ou correction, toujours à partir de la dernière version de `main`.

Avant de commencer une tâche, mettez `main` à jour puis créez votre branche :

```bash
git switch main
git pull --ff-only
git switch -c feature/nom-de-la-fonctionnalite
```

Exemples de noms de branches :

- `feature/recherche-itineraire`
- `feature/verification-connexite`
- `test/algorithme-dijkstra`

Travaillez et enregistrez vos changements sur votre branche. Avant de les proposer, vérifiez les fichiers modifiés et lancez les tests :

```bash
git status
python -m pytest
```

Ajoutez uniquement les fichiers liés à votre tâche, puis vérifiez ce qui sera inclus dans le commit :

```bash
git add chemin/du/fichier
git status
git diff --cached
```

Si les changements préparés sont corrects, créez le commit et envoyez votre branche sur GitHub :

```bash
git commit -m "Décrit brièvement la modification"
git push -u origin feature/nom-de-la-fonctionnalite
```

## Intégrer une fonctionnalité à `main`

Après avoir envoyé votre branche, ouvrez une pull request (PR) sur GitHub et demandez son intégration dans `main`. Un autre membre du groupe doit relire la PR et l’approuver. La fusion ne doit avoir lieu qu’après cette validation et la réussite des tests. Ne fusionnez pas une PR qui n’a pas été relue ou dont les tests échouent.

Après la fusion de la PR, mettez votre branche locale `main` à jour, puis supprimez la branche locale terminée :

```bash
git switch main
git pull --ff-only
git branch -d feature/nom-de-la-fonctionnalite
```

Si Git refuse de supprimer la branche parce que la PR a été fusionnée avec **Squash and merge**, vérifiez d’abord sur GitHub que la PR est bien fusionnée. Vous pourrez alors supprimer la branche locale avec `git branch -D feature/nom-de-la-fonctionnalite`.

GitHub peut également supprimer automatiquement la branche distante après la fusion. Pour activer cette option, un administrateur du dépôt ouvre **Settings > General > Pull Requests**, coche **Automatically delete head branches**, puis enregistre le réglage. Cette option ne supprime que la branche sur GitHub ; chaque membre supprime toujours sa branche locale avec la commande ci-dessus.
