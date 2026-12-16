+++
title = "Atelier"
weight = 3
+++

## Objectif d'atelier

L'objectif de cet atelier est d'apprendre à :

- préparer un environnement reproductible (Docker + Dev Containers) pour du C++ et du Python ;
- comprendre pourquoi une liste chaînée classique ne protège pas ses données (étape 0, en C++) ;
- chaîner des blocs par leur empreinte SHA-256 et détecter une modification (étape 1) ;
- rendre la falsification coûteuse avec la preuve de travail (étape 2) ;
- signer des transactions et bloquer la double dépense (étape 3).

À la fin de l'atelier, un corrigé complet est fourni.

> [!info] Durée prévue
> De 2 h à 3 h. Les notions sont expliquées dans les [notes de cours](../notes_de_cours/) : gardez-les ouvertes pendant l'atelier.

## Scénario pédagogique

On vous fournit un petit projet presque complet. Le but n'est pas d'écrire une blockchain de zéro, mais de compléter les quelques fonctions qui la rendent sûre. Les seuls endroits à modifier sont marqués **`À COMPLÉTER`**.

Pour les étapes 1 à 3, un **vérificateur automatique** (`verifier.py`) vous dit si votre code est correct avant de passer à l'étape suivante.

| Fichier | Rôle | À modifier ? |
|---|---|---|
| `liste_chainee.cpp` | Étape 0 : une liste chaînée en C++ | **Oui** |
| `blockchain.py` | Étapes 1 à 3 : blocs, minage, signatures | **Oui** |
| `verifier.py` | Tests automatiques des étapes 1 à 3 | Non |
| `mesurer_minage.py` | Mesure du coût du minage (étape 2) | Non |

---

## Préparation 1 : récupérer les fichiers

Créez un dossier `atelier-blockchain` sur votre machine, puis téléchargez-y les fichiers suivants :

- [Dockerfile](Dockerfile) et [devcontainer.json](devcontainer.json)
- dossier `depart/` : [liste_chainee.cpp](depart/liste_chainee.cpp), [blockchain.py](depart/blockchain.py), [verifier.py](depart/verifier.py), [mesurer_minage.py](depart/mesurer_minage.py)

Placez `devcontainer.json` dans un sous-dossier nommé **`.devcontainer`** (avec le point). Vous devez obtenir cette arborescence :

```text
atelier-blockchain/
├── .devcontainer/
│   └── devcontainer.json
├── Dockerfile
└── depart/
    ├── blockchain.py
    ├── liste_chainee.cpp
    ├── mesurer_minage.py
    └── verifier.py
```

## Préparation 2 : installation et configuration (Docker + VS Code)

Nous utilisons **Dev Containers** afin d'avoir un environnement Linux complet, avec Python et g++, sans rien installer sur votre machine à part Docker et VS Code.

### Ouvrir le dossier dans un conteneur

Dans VS Code, ouvrez le dossier `atelier-blockchain`, puis :

1. Appuyez sur `CTRL + SHIFT + P`.
2. Tapez : `Dev Containers: Open Folder in Container`.
3. VS Code construit l'image Docker automatiquement. La première fois, cela prend une ou deux minutes.

Vous pouvez aussi utiliser « Rebuild and Reopen in Container » si le conteneur existe déjà.

### Dockerfile utilisé

```dockerfile
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        g++ \
        git \
    && rm -rf /var/lib/apt/lists/*

# ecdsa : signatures sur la courbe secp256k1 (la même que Bitcoin)
RUN pip install --no-cache-dir "ecdsa==0.19.*"

WORKDIR /workspace
CMD ["bash"]
```

Ce Dockerfile installe Python 3.12, le compilateur `g++` pour l'étape 0, et la bibliothèque `ecdsa` pour les signatures de l'étape 3.

> [!tip] Sans VS Code
> Ces commandes se lancent **sur votre machine**, pas dans le conteneur (il n'y a pas de Docker à l'intérieur). Si votre invite ressemble à `root@0b1a6083c801:/workspaces/...`, vous êtes déjà dans le conteneur : passez directement à « Tester l'installation ».
>
> Dans un terminal ouvert dans le dossier `atelier-blockchain` :
> ```bash
> docker build -t atelier-blockchain .
> docker run --rm -it -v "${PWD}:/workspace" atelier-blockchain
> ```
> Vous obtenez un terminal Linux dans le conteneur, avec vos fichiers dans `/workspace`.

### Tester l'installation

Dans le terminal du conteneur :

```bash
cd depart
python verifier.py 1
```

Vous devez voir quelques `OK`, puis un premier `ÉCHEC` : c'est normal, vous n'avez encore rien codé.

---

## Exercices

## Étape 0 : la liste chaînée classique

Vous connaissez déjà cette structure en C++ : chaque nœud contient une donnée et un pointeur vers le nœud suivant.

```cpp
struct Noeud {
    string donnee;       // une transaction, ex. "Alice paie 5 à Bob"
    Noeud* suivant;      // l'ADRESSE du nœud suivant en mémoire
};
```

Le programme `liste_chainee.cpp` utilise cette liste comme **registre de transactions**. Il ajoute trois transactions, les affiche, puis un tricheur modifie la première.

### Tâche

Dans `depart/liste_chainee.cpp`, complétez les deux fonctions marquées `À COMPLÉTER` :

1. `ajouter(tete, donnee)` : crée un nœud et l'accroche **à la fin** de la liste ;
2. `afficher(tete)` : affiche, pour chaque nœud, son numéro, son adresse, sa donnée et l'adresse du suivant.

Format attendu pour `afficher()` :

```text
  Nœud 0 (adresse 0x...) : Alice paie 5 à Bob  ->  suivant : 0x...
```

### Compiler et exécuter

```bash
cd depart
g++ -std=c++17 -o liste_chainee liste_chainee.cpp && ./liste_chainee
```

Tant que `ajouter()` n'est pas complétée, le programme affiche « La liste est vide ».

**Question 0.** Comparez l'affichage avant et après la modification. Qu'est-ce qui a changé ? Qu'est-ce qui n'a **pas** changé ? Pourquoi la liste ne peut-elle pas détecter la fraude ? Proposez une façon de la rendre détectable. *(Indice : ce que vous savez des fonctions de hachage.)*

---

## Étape 1 : chaîner les blocs par leur empreinte

L'idée de la blockchain : au lieu de pointer vers l'**adresse** du nœud précédent, chaque bloc contient l'**empreinte** (le hash SHA-256) du bloc précédent. C'est un *pointeur de hachage* (section 3 des notes).

Ouvrez `depart/blockchain.py` et lisez la classe `Bloc`. Un bloc contient un `index`, une liste de `transactions`, le `hash_precedent`, une `difficulte`, un `horodatage` et un `nonce`. La méthode `contenu()` (fournie) transforme tout cela en un texte JSON trié, pour qu'un même bloc donne toujours le même texte.

### Tâche 1.1 : calculer l'empreinte d'un bloc

Complétez `Bloc.calculer_hash()` : elle doit renvoyer l'empreinte SHA-256 de `self.contenu()`. La fonction `sha256(texte)` existe déjà en haut du fichier.

### Tâche 1.2 : valider la chaîne

Dans `Blockchain.chaine_valide()`, complétez les deux vérifications de l'étape 1, pour chaque bloc `i` :

1. le hash enregistré (`bloc.hash`) correspond-il au contenu actuel du bloc (`bloc.calculer_hash()`) ?
2. le bloc pointe-t-il bien vers le bloc précédent (`bloc.hash_precedent == precedent.hash`) ?

Si une vérification échoue, renvoyez `False` avec le message suggéré dans le commentaire.

### Vérifier

```bash
python verifier.py 1
```

**Question 1.** Le vérificateur modifie le bloc 1, puis **recalcule son hash**. Pourquoi la chaîne est-elle quand même invalide ? Que devrait faire un tricheur pour qu'elle redevienne valide ?

---

## Étape 2 : la preuve de travail

À l'étape 1, un tricheur peut simplement recalculer les hash de tous les blocs suivants : c'est très rapide. La **preuve de travail** rend ce recalcul coûteux. On n'accepte un bloc que si son hash commence par un certain nombre de zéros (la *difficulté*). Pour y arriver, le mineur change le `nonce` (un simple compteur) et recalcule le hash, encore et encore, jusqu'à tomber sur un hash valide (section 6 des notes).

### Tâche 2.1 : miner un bloc

Complétez `Bloc.miner()` :

1. mettre `self.nonce` à 0 et calculer le hash ;
2. tant que le hash ne commence pas par `cible` (`"0" * self.difficulte`), augmenter le nonce et recalculer ;
3. garder le hash trouvé dans `self.hash` et le renvoyer.

### Tâche 2.2 : refuser les blocs non minés

Dans `chaine_valide()`, complétez la vérification de l'étape 2 : le hash du bloc doit commencer par `"0" * bloc.difficulte`.

### Vérifier et mesurer

```bash
python verifier.py 2
python mesurer_minage.py
```

Le second script mine des blocs avec une difficulté de 1 à 5 et affiche le nonce moyen et le temps moyen. La difficulté 5 peut prendre quelques secondes par bloc.

**Question 2a.** Notez vos résultats. Par combien le nonce moyen est-il multiplié à chaque zéro supplémentaire ? Expliquez ce nombre. *(Un hash est écrit en hexadécimal.)*

**Question 2b.** La blockchain de l'atelier utilise la difficulté 4. Revenez à la question 1 : pourquoi le tricheur a-t-il maintenant un problème ?

---

## Étape 3 : portefeuilles et signatures

Pour l'instant, n'importe qui peut écrire « Alice paie 30 à Bob ». Il faut prouver que c'est **Alice** qui a autorisé le paiement. On utilise une signature numérique (section 4 des notes) :

- un **portefeuille** (fourni) contient une clé privée, gardée secrète, et une clé publique ;
- l'**adresse** est la clé publique compressée (66 caractères hexadécimaux) ;
- l'expéditeur **signe** la transaction avec sa clé privée ; n'importe qui peut **vérifier** la signature avec son adresse.

La première transaction de chaque bloc est spéciale : c'est la **récompense** du mineur (expéditeur `COINBASE`, 50 unités). C'est la seule façon de créer de l'argent.

### Tâche 3.1 : signer et vérifier

Dans la classe `Transaction`, complétez :

- `signer(portefeuille)` : signer `self.contenu()` avec `portefeuille.signer(...)` et ranger le résultat dans `self.signature` ;
- `signature_valide()` : reconstruire la clé publique à partir de `self.expediteur` et vérifier la signature. Les indices sont dans le commentaire. Attention, `verify()` **lève une exception** quand la signature est fausse : il faut l'attraper et renvoyer `False`.

### Tâche 3.2 : calculer un solde

Complétez `Blockchain.solde(adresse, inclure_en_attente)` : parcourez les transactions de tous les blocs (plus celles en attente si `inclure_en_attente` est vrai). Ajoutez ce que l'adresse a reçu et soustrayez ce qu'elle a envoyé.

### Tâche 3.3 : bloquer la double dépense

Complétez `Blockchain.ajouter_transaction(tx)`. Elle doit lever `ValueError` si :

1. la signature est invalide ;
2. l'expéditeur n'a pas assez d'argent, **en comptant les transactions déjà en attente**.

Le deuxième point est important : Alice a 50 et envoie 30 à Bob. Tant que le bloc n'est pas miné, cette transaction est seulement en attente. Si on ne la comptait pas, Alice pourrait envoyer 30 une seconde fois.

### Vérifier

```bash
python verifier.py 3
```

**Question 3a.** Un nœud malhonnête reçoit la transaction « Alice paie 30 à Bob » et change le montant à 300 avant de la rediffuser. Que se passe-t-il, et pourquoi ?

**Question 3b.** Le nœud malhonnête pourrait-il plutôt créer une **nouvelle** transaction « Alice paie 300 à moi » ? Qu'est-ce qui lui manque ?

---