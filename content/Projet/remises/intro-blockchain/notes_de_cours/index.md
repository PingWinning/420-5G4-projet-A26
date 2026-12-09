+++
title = "Notes de cours"
weight = 2
math = true
+++

# Introduction

Une **blockchain** (chaîne de blocs) est un **registre** : une liste de transactions, comme un cahier de comptes. Sa particularité est qu'aucune personne ne le contrôle. Des milliers d'ordinateurs en gardent chacun une copie, et ils arrivent à se mettre d'accord sur son contenu même si certains d'entre eux trichent.

Ces notes expliquent comment cela fonctionne, en prenant Bitcoin comme exemple, puisque c'est la première blockchain et celle dont le fonctionnement est décrit dans un article court et public : le [livre blanc de Satoshi Nakamoto](https://bitcoin.org/files/bitcoin-paper/bitcoin_fr.pdf) (2008).

![Plan des notes : le problème de la double dépense (1) mène au hachage et aux blocs chaînés (2, 3) et aux signatures et transactions (4, 5), qui se rejoignent dans la preuve de travail (6), puis le réseau et le consensus (7) et la sécurité (8)](plan_des_notes.png)

*Les numéros correspondent aux sections des notes.*

Pour manipuler les notions au fil de la lecture, gardez ouverte la [démo interactive du MIT](https://blockchain.mit.edu/how-blockchain-works/) d'Anders Brownworth.

---

## 1. Le problème de la double dépense

Imaginez trois amis qui se prêtent souvent de l'argent. Au lieu de s'échanger des billets, ils notent chaque paiement dans un cahier, par exemple « Alice paie 5 dollars à Bob » ou « Bob paie 2 dollars à Carl ». À la fin du mois, ils font les comptes. Ce cahier, c'est un **registre**.

<!-- IMAGE À GÉNÉRER : double_depense.png
     Prompt ChatGPT :
     « Illustration pédagogique style flat design, fond blanc, trois amis autour
     d'une table avec un grand cahier de comptes ouvert. Une des personnes tend
     la même pièce de monnaie lumineuse à deux personnes en même temps, l'air
     malicieux. Couleurs douces, aucun texte dans l'image. »
     Puis décommentez :
-->
![Trois amis et un registre partagé](double_depense.png "Alice tente de dépenser deux fois la même pièce")

Ce système pose deux questions :

1. **Qui a le droit d'écrire ?** N'importe qui pourrait écrire « Alice paie 100 $ à Bob » sans l'accord d'Alice.
2. **Quelle est la bonne version ?** Si chacun garde sa propre copie du cahier, Alice peut promettre la même somme à Bob dans une copie et à Carl dans une autre.

Le second problème s'appelle la **double dépense**. Avec des billets, il n'existe pas : quand vous donnez un billet, vous ne l'avez plus. Mais une donnée numérique se copie sans effort. Rien n'empêche, d'envoyer deux fois le même « jeton » numérique.

La solution classique est un **tiers de confiance** : une banque tient le seul registre officiel et refuse les paiements sans provision. Ça fonctionne, mais tout le monde doit faire confiance à cet intermédiaire, payer ses frais, et accepter qu'il puisse bloquer ou annuler un paiement.

Le livre blanc de Bitcoin propose de s'en passer : un système de paiement fondé sur la **preuve cryptographique** plutôt que sur la confiance (section 1). Pour y arriver, il faut que toutes les transactions soient **publiques** et que les participants s'entendent sur **un seul ordre** de ces transactions (section 2). Si deux transactions dépensent le même argent, seule la première compte.

---

## 2. Le hachage SHA-256

Une **fonction de hachage** transforme des données de n'importe quelle taille en une **empreinte** (*hash*) de taille fixe. Bitcoin utilise SHA-256, normalisée par le NIST dans [FIPS 180-4](https://doi.org/10.6028/NIST.FIPS.180-4) : l'empreinte fait 256 bits, soit 64 caractères hexadécimaux.

![SHA-256 transforme « Bonjour » (7 octets), le livre blanc (184 Ko) ou un film (4 Go) en une empreinte de même longueur : 256 bits, soit 64 caractères hexadécimaux](sha256.png)

Une bonne fonction de hachage cryptographique a quatre propriétés :

| Propriété | Signification |
|---|---|
| **Déterministe** | Les mêmes données donnent toujours la même empreinte. |
| **Rapide** | Calculer une empreinte prend une fraction de microseconde. |
| **À sens unique** | À partir d'une empreinte, on ne peut pas retrouver les données, sauf en essayant des entrées au hasard. |
| **Sans collision connue** | Personne ne sait trouver deux données différentes qui ont la même empreinte. |

Une conséquence pratique est l'**effet avalanche** : changer un seul caractère produit une empreinte complètement différente, sans ressemblance avec la précédente.

| Données | SHA-256 |
|---|---|
| `Bonjour` | `9172e8eec99f144f72eca9a568759580edadb2cfd154857f07e657569493bc44` |
| `bonjour` | `2cb4b1431b84ec15d35ed83bb927e27e8967d75f4bcd9cc4b25c8d879ae23e18` |
| `Alice paie 5 à Bob` | `f1c85e344a4b062ad0f4499bb59f623ca79f03f06745d83532cad6004ff34333` |
| `Alice paie 6 à Bob` | `71f254dad19a72ff8adde91c473a1e67ce765e511e0ba804d03ffa56365e2092` |

En Python, une ligne suffit :

```python
import hashlib

print(hashlib.sha256("Bonjour".encode("utf-8")).hexdigest())
# 9172e8eec99f144f72eca9a568759580edadb2cfd154857f07e657569493bc44
```

Si on garde l'empreinte de données, on détecte immédiatement toute modification de ces données. Essayez-le dans l'onglet [Hash](https://blockchain.mit.edu/hash/) de la démo du MIT.

> [!note] À retenir
> Un hash est une empreinte de taille fixe. Il ne chiffre rien et n'utilise aucune clé : il sert seulement à **détecter une modification**.

---

## 3. De la liste chaînée à la blockchain

### Le pointeur de hachage

Dans une liste chaînée, chaque nœud contient un pointeur vers le nœud voisin. Ce pointeur indique **où** se trouve le nœud, mais rien sur **ce qu'il contient** : on peut modifier une donnée sans que la liste s'en aperçoive.

Une blockchain remplace ce pointeur par un **pointeur de hachage** : chaque bloc contient l'empreinte du bloc **précédent**.

![Liste chaînée et blockchain : dans les deux cas, le champ « précédent » pointe vers l’élément précédent ; dans la blockchain, ce lien est l’empreinte du bloc précédent](pointeur_de_hachage.png)

Le livre blanc reprend ce principe sous le nom de *serveur d'horodatage* (section 3) : chaque empreinte inclut la précédente, ce qui prouve que les données existaient à ce moment-là.

### L'anatomie d'un bloc

Un bloc Bitcoin a deux parties : un **en-tête** de 80 octets, et la liste des **transactions**. L'empreinte du bloc est calculée sur l'en-tête seulement (avec SHA-256 appliqué deux fois).

![Anatomie d’un bloc : en-tête de 80 octets et transactions](anatomie_bloc.png)

*Seul l’en-tête est haché. Les transactions y sont quand même prises en compte grâce à la racine de Merkle, qui les résume en 32 octets : modifier une seule transaction change la racine, donc le hash du bloc.*

Voici une version simplifiée en Python, celle de l'[atelier](../atelier/). Elle hache tout le contenu du bloc au lieu d'un en-tête :

```python
import hashlib, json, time

class Bloc:
    def __init__(self, index, transactions, hash_precedent, nonce=0):
        self.index = index
        self.transactions = transactions
        self.hash_precedent = hash_precedent
        self.horodatage = time.time()
        self.nonce = nonce
        self.hash = self.calculer_hash()

    def calculer_hash(self):
        # On hache tous les champs du bloc, sauf son propre hash.
        # sort_keys=True : le même bloc donne toujours le même texte.
        contenu = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "hash_precedent": self.hash_precedent,
            "horodatage": self.horodatage,
            "nonce": self.nonce,
        }, sort_keys=True)
        return hashlib.sha256(contenu.encode()).hexdigest()
```

### L'effet domino

Supposons qu'un tricheur modifie une transaction du bloc 2. L'empreinte du bloc 2 change. Or le bloc 3 contient l'**ancienne** empreinte du bloc 2 : le lien est brisé. Pour réparer, le tricheur doit mettre à jour le bloc 3, ce qui change son empreinte, ce qui brise le lien avec le bloc 4, et ainsi de suite jusqu'au dernier bloc.

![Effet domino : modifier le bloc 2 brise le lien du bloc 3, corriger le bloc 3 brise celui du bloc 4](effet_domino.png)

*Les flèches partent du champ « hash précédent » et pointent vers le hash qu’il devrait contenir. Chaque correction change le hash du bloc corrigé et brise le lien suivant : le tricheur doit refaire tous les blocs jusqu’au dernier.*

Modifier le passé oblige donc à **recalculer toute la suite** de la chaîne. Pour l'instant, c'est rapide : un ordinateur calcule des millions d'empreintes par seconde. La section 6 explique comment on rend ce recalcul coûteux. Essayez-le dans l'onglet [Blockchain](https://blockchain.mit.edu/blockchain/) de la démo.

### L'arbre de Merkle

Un bloc peut contenir des milliers de transactions. Plutôt que de les mettre toutes dans l'en-tête, on les résume en une seule empreinte, la **racine de Merkle**.

![Arbre de Merkle : construire la racine, puis prouver qu’une transaction est dans le bloc avec seulement deux empreintes](arbre_merkle.png)

*Version simplifiée des figures des sections 7 et 8 du livre blanc.*

**Construire l'arbre** (à gauche) :

1. Chaque **Tx** est une transaction du bloc. On calcule son empreinte : H1 = H(Tx 1), H2 = H(Tx 2), etc.
2. On **concatène** les empreintes deux par deux, c'est-à-dire qu'on les colle bout à bout (c'est le « + » du schéma), puis on hache le résultat : H(H1 + H2) et H(H3 + H4).
3. On recommence avec ces nouvelles empreintes jusqu'à n'en avoir plus qu'une : la **racine de Merkle**, rangée dans l'en-tête.

Si une seule transaction change, son empreinte change, puis toutes celles au-dessus jusqu'à la racine. L'en-tête change, donc l'empreinte du bloc aussi.

**Prouver qu'une transaction est dans le bloc** (à droite) : pour vérifier Tx 3, pas besoin de télécharger tout le bloc. On descend l'arbre depuis la racine :

1. La racine est le hash de H(H1 + H2) et de H(H3 + H4). Tx 3 est du côté droit : on descend dans H(H3 + H4), et du côté gauche on garde seulement l'empreinte H(H1 + H2).
2. H(H3 + H4) est le hash de H3 et de H4. Tx 3 est sous H3 : on descend dans H3, et on garde seulement l'empreinte H4.
3. H3 est l'empreinte de Tx 3 : on a trouvé la transaction.

La preuve se résume donc à **deux empreintes** (en orange) : H(H1 + H2) et H4. Pour la vérifier, on refait le chemin bleu dans l'autre sens : on hache Tx 3 pour obtenir H3, on le combine avec H4, puis avec H(H1 + H2). Si on retombe sur la racine de l'en-tête, Tx 3 est bien dans le bloc.

> [!note] À retenir
> Chaque bloc contient l'empreinte du précédent. Modifier un bloc brise tous les liens qui suivent : la chaîne rend la falsification **détectable**.

---
## 4. Signatures numériques et adresses

Le hachage détecte les modifications, mais il ne dit pas **qui** a écrit une transaction. Pour prouver qu'Alice a bien autorisé un paiement, on utilise une **signature numérique**, basée sur une paire de clés :

- la **clé privée** est un grand nombre secret (256 bits) que seule Alice connaît ;
- la **clé publique** est calculée à partir de la clé privée. On peut la publier : il est impossible, en pratique, de faire le calcul inverse.

Deux opérations sont possibles :

- **signer** : avec sa clé privée, Alice produit une signature pour un message précis ;
- **vérifier** : avec la clé publique d'Alice, n'importe qui vérifie que la signature correspond au message **et** qu'elle a été produite avec la clé privée d'Alice.

![Signature numérique : Alice signe avec sa clé privée, le réseau vérifie avec sa clé publique](signature.png)

La signature dépend du message : si quelqu'un remplace « 5 » par « 500 », la vérification échoue. Et sans la clé privée d'Alice, personne ne peut produire une signature.

Bitcoin utilise la courbe elliptique **secp256k1** ([SEC 2](https://www.secg.org/sec2-v2.pdf)), avec l'algorithme ECDSA et, depuis 2021, les signatures Schnorr ([BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki)). En Python, la bibliothèque `ecdsa` suffit pour expérimenter :

```python
from ecdsa import SigningKey, SECP256k1, BadSignatureError

alice = SigningKey.generate(curve=SECP256k1)
mallory = SigningKey.generate(curve=SECP256k1)
cle_publique_alice = alice.get_verifying_key()

def verifier(message, signature):
    try:
        cle_publique_alice.verify(signature, message.encode())
        print("ACCEPTÉE :", message)
    except BadSignatureError:
        print("REFUSÉE  :", message)

signature = alice.sign("Alice paie 5 à Bob".encode())

verifier("Alice paie 5 à Bob", signature)          # transaction honnête
verifier("Alice paie 500 à Bob", signature)        # Mallory change le montant
verifier("Alice paie 5 à Mallory", signature)      # Mallory change le destinataire
verifier("Alice paie 500 à Mallory",               # Mallory signe avec SA clé
         mallory.sign("Alice paie 500 à Mallory".encode()))
```
```
ACCEPTÉE : Alice paie 5 à Bob
REFUSÉE  : Alice paie 500 à Bob
REFUSÉE  : Alice paie 5 à Mallory
REFUSÉE  : Alice paie 500 à Mallory
```

Une **adresse** Bitcoin est dérivée de la clé publique par hachage. C'est l'équivalent d'un numéro de compte, sauf que personne ne l'attribue : chacun génère ses propres clés, sans demander la permission.

> [!warning] Hachage ≠ signature
> Les blocs ne sont **pas** « hachés avec une clé ». Le hachage (SHA-256) n'utilise aucune clé. Les clés servent uniquement à **signer les transactions**.

---

## 5. Transactions : comptes et UTXO

Le livre blanc définit une pièce électronique comme une **chaîne de signatures** (section 2) : pour transmettre une pièce, son propriétaire signe le hash de la transaction précédente et la clé publique du nouveau propriétaire. Chacun peut ainsi remonter la chaîne et vérifier l'historique de la pièce.

Il existe deux grandes façons de représenter l'argent dans un registre :

| | Modèle de comptes | Modèle UTXO |
|---|---|---|
| Exemple | Ethereum | Bitcoin |
| Ce qu'on stocke | Un solde par adresse | Des « pièces » non dépensées (*Unspent Transaction Outputs*) |
| Une transaction | retire un montant d'un compte et l'ajoute à un autre | **consomme** des pièces entières et en **crée** de nouvelles |
| Vérifier une dépense | solde >= montant | les pièces utilisées existent, appartiennent à l'expéditeur et n'ont jamais été dépensées |

Avec les UTXO, une pièce se dépense toujours **en entier**, comme un billet. Si Alice possède des pièces de 30 et de 25 et veut payer 50 à Bob, sa transaction consomme les deux pièces et en crée deux nouvelles : 50 pour Bob, et 5 de **monnaie** qui reviennent à Alice (section 9 du livre blanc).

![Une transaction consomme deux pièces d’Alice (30 et 25) et crée une pièce de 50 pour Bob et une pièce de 5 pour Alice (la monnaie)](transaction_pieces.png)

Dans les deux modèles, un nœud refuse une transaction si la signature est invalide ou si l'argent n'est pas disponible. Mais cette vérification ne règle pas tout : si Alice envoie **en même temps** deux transactions valides qui dépensent la même pièce, à deux nœuds différents, chacun les trouvera valides. Il faut décider laquelle est arrivée « en premier ». C'est le rôle de la preuve de travail.

> [!note] À retenir
> La signature prouve qui dépense ; la vérification des soldes (ou des UTXO) empêche de dépenser ce qu'on n'a pas.

---


## 6. La preuve de travail et le nonce

### Le principe
Si un tricheur modifie un ancien bloc, qu'est-ce qui l'empêche de recalculer les empreintes de tous les blocs suivants ? Rien, pour l'instant : c'est très rapide. La **preuve de travail** (*proof of work*) rend ce recalcul coûteux : un bloc n'est accepté que si son empreinte est **inférieure à une cible**. En pratique, cela revient à exiger que l'empreinte **commence par un certain nombre de zéros**.

Comme l'empreinte est imprévisible, la seule méthode est d'essayer. Le **nonce** est un compteur placé dans le bloc : on le change, on recalcule l'empreinte, et on recommence jusqu'à tomber sur une empreinte valide. Trouver ce nonce, c'est **miner** le bloc (section 4 du livre blanc).

```python
import hashlib, time

def miner(donnees, difficulte):
    cible = "0" * difficulte
    nonce = 0
    while True:
        empreinte = hashlib.sha256(f"{donnees}{nonce}".encode()).hexdigest()
        if empreinte.startswith(cible):
            return {"nonce": nonce, "empreinte": empreinte}
        nonce += 1

for difficulte in range(1, 6):
    debut = time.time()
    resultat = miner("Alice paie 5 à Bob", difficulte)
    duree = time.time() - debut
    print(f"difficulté {difficulte} : nonce = {resultat['nonce']:>9}  "
          f"temps = {duree:.4f} s  {resultat['empreinte'][:16]}…")
```

### Le coût de la difficulté

Chaque caractère hexadécimal peut prendre 16 valeurs. La probabilité qu'un hash commence par un `0` est donc de 1/16, par `00` de 1/256, et ainsi de suite : il faut en moyenne **16^d essais** pour *d* zéros. Le tableau suivant, tiré de la [démo d'Anders Brownworth](https://github.com/anders94/blockchain-demo) (licence MIT), montre combien de temps le logiciel de la démo mettrait à miner un bloc selon le nombre de zéros exigés.

| Zéros | Début du hash | Nonce maximal à prévoir | Temps estimé |
|---:|---|---:|---|
| 4 | `0000…` | 500 000 | 15 minutes |
| 5 | `00000…` | 8 000 000 | 4 heures |
| 6 | `000000…` | 128 000 000 | 3 jours |
| 7 | `0000000…` | 2 048 000 000 | 1 mois |
| 8 | `00000000…` | 32 768 000 000 | 2 ans |
| 9 | `000000000…` | 524 288 000 000 | 30 ans |
| 10 | `0000000000…` | 8 388 608 000 000 | 481 ans |
| 11 | `00000000000…` | 134 217 728 000 000 | 7 690 ans |
| 12 | `000000000000…` | 2 147 483 648 000 000 | 123 036 ans |
| 13 | `0000000000000…` | 34 359 738 368 000 000 | 1 968 581 ans |
| 14 | `00000000000000…` | 549 755 813 888 000 000 | 31 497 291 ans |
| 15 | `000000000000000…` | 8 796 093 022 208 000 000 | 503 956 662 ans |

Dans Bitcoin, le bloc 458 091 a un hash qui commence par **21 zéros** : le miner avec ce logiciel prendrait environ 8 454 989 768 407 765 ans.

La preuve de travail est **asymétrique** : trouver le nonce demande des millions d'essais, mais **vérifier** qu'il est bon ne demande qu'un seul calcul d'empreinte. Cette idée vient de Hashcash, un système anti-pourriel proposé par Adam Back en 1997.

### Pourquoi c'est efficace contre les tricheurs

Reprenons l'effet domino : pour modifier le bloc 2, le tricheur doit maintenant **re-miner** le bloc 2 et tous les blocs suivants. Pendant ce temps, le reste du réseau continue d'ajouter de nouveaux blocs. Plus le bloc modifié est ancien, plus la facture est élevée.

Essayez le bouton **Mine** dans l'onglet [Block](https://blockchain.mit.edu/block/) de la démo.

> [!note] À retenir
> Miner, c'est chercher un nonce par essais et erreurs. C'est coûteux à produire, mais instantané à vérifier. Réécrire le passé oblige à refaire tout ce travail.

---

## 7. Le réseau, les forks et le consensus

### Les étapes du réseau

Il n'y a pas de serveur central : chaque **nœud** garde une copie complète de la chaîne et vérifie tout lui-même. La section 5 du livre blanc décrit le fonctionnement en six étapes :

1. les nouvelles transactions sont diffusées à tous les nœuds ;
2. chaque nœud mineur rassemble les transactions dans un bloc ;
3. il cherche la preuve de travail de ce bloc ;
4. dès qu'il la trouve, il diffuse le bloc à tous les nœuds ;
5. les nœuds acceptent le bloc seulement si toutes ses transactions sont valides et non déjà dépensées ;
6. ils montrent leur accord en minant le bloc suivant **par-dessus** celui-ci.

![Le nœud 1 trouve le nonce du bloc 101 et le diffuse ; les nœuds 2 et 3 le vérifient, puis tous minent le bloc 102 par-dessus](etapes_reseau.png)

*Les numéros renvoient aux étapes 3 à 6 de la liste ci-dessus.*

Essayez l'onglet [Distributed](https://blockchain.mit.edu/distributed/) de la démo : modifiez un bloc chez un seul pair et comparez avec les autres.

### La récompense

Pourquoi dépenser de l'électricité à miner ? Le mineur qui trouve un bloc y ajoute une transaction spéciale, la **coinbase**, qui crée de nouveaux bitcoins pour lui : c'est la seule façon d'en créer. Il touche aussi les frais des transactions du bloc.

Cette récompense est divisée par deux tous les 210 000 blocs (environ quatre ans) : c'est le **halving**. Elle est de 3,125 bitcoins depuis avril 2024, et le total ne dépassera jamais 21 millions. Voir l'onglet [Coinbase](https://blockchain.mit.edu/coinbase/) de la démo.

### Fork et chaîne la plus lourde

Parfois, deux mineurs trouvent un bloc presque en même temps. Chaque moitié du réseau reçoit un bloc différent, et la chaîne se sépare en deux branches : c'est un **fork**.

Pour trancher, chaque nœud garde la chaîne valide qui a demandé **le plus de travail**. Le livre blanc parle de la « chaîne la plus longue », car les blocs ont presque toujours la même difficulté.

Dès qu'un nouveau bloc s'ajoute à une branche, tout le réseau la suit. Le bloc de l'autre branche devient **orphelin** : son mineur perd sa récompense. Ses transactions ne sont pas perdues pour autant : celles qui ne sont pas déjà dans un bloc de la branche gagnante retournent dans la file d'attente, et un prochain bloc les inclura.

![Fork : deux blocs 101 pointent vers le bloc 100 ; la branche A, prolongée par les blocs 102 et 103, l’emporte et le bloc 101 (B) devient orphelin](fork.png)

C'est aussi ce qui résout la double dépense : si Alice diffuse deux transactions qui dépensent la même pièce, au plus une des deux se retrouve dans la chaîne retenue. L'autre devient invalide, puisque la pièce est déjà dépensée.

### Les confirmations

Un bloc récent peut donc encore être remplacé. Chaque bloc ajouté par-dessus une transaction est une **confirmation**. Pour annuler une transaction confirmée $z$ fois, un attaquant doit re-miner $z$ blocs **et** rattraper le réseau honnête, qui continue d'avancer. La section 11 du livre blanc calcule la probabilité qu'il y arrive, avec :

- $p$ : la probabilité que les nœuds honnêtes trouvent le prochain bloc ;
- $q$ : la probabilité que l'attaquant le trouve, avec $p + q = 1$ ;
- $z$ : le nombre de confirmations.

Pendant que les honnêtes minent les $z$ blocs, l'attaquant avance en secret. Le nombre de blocs qu'il trouve pendant ce temps suit une loi de Poisson de moyenne :

$$
\lambda = z \, \frac{q}{p}
$$

S'il a déjà miné $k$ blocs, il lui reste $z - k$ blocs de retard, et sa probabilité de les rattraper est $(q/p)^{z-k}$. En combinant tous les cas possibles, la probabilité de réussite de l'attaquant est :

$$
P = 1 - \sum_{k=0}^{z} \frac{\lambda^{k} e^{-\lambda}}{k!} \left( 1 - \left(\frac{q}{p}\right)^{z-k} \right)
$$

**Exemple :** un attaquant qui a 10 % de la puissance de calcul, face à une transaction confirmée 6 fois.

$$
q = 0{,}1 \qquad p = 0{,}9 \qquad z = 6 \qquad \lambda = 6 \times \frac{0{,}1}{0{,}9} \approx 0{,}667
$$

$$
P \approx 0{,}000\,243 \approx 0{,}024\ \%
$$

En appliquant la même formule à plusieurs tailles d'attaquant, on obtient le graphique suivant :

![Probabilité de rattrapage selon le nombre de confirmations](rattrapage.png "Calculé avec la formule de la section 11 du livre blanc (échelle logarithmique)")

Cette probabilité diminue de façon exponentielle avec le nombre de confirmations, tant que l'attaquant a moins de la moitié de la puissance de calcul. C'est pourquoi on attend en général **6 confirmations**, environ une heure, avant de considérer un paiement important comme définitif.

> [!info] Source et rédaction des formules
> Les formules viennent de la section 11 (*Calculations*) du livre blanc de Satoshi Nakamoto : [*Bitcoin : un système de paiement électronique pair-à-pair*](https://bitcoin.org/files/bitcoin-paper/bitcoin_fr.pdf) (2008), [version originale](https://bitcoin.org/bitcoin.pdf). Leur mise en forme en LaTeX, les explications qui les accompagnent et le calcul de l'exemple ont été rédigés par IA (Claude Opus 5.5). Le résultat de l'exemple a été vérifié avec une traduction en Python du code C donné dans le livre blanc.

---

## 8. Sécurité : on vole les clés, pas la chaîne

Bitcoin reste sûr tant que les mineurs **honnêtes** ont la majorité de la puissance de calcul (conclusion du livre blanc). Un groupe qui aurait plus de 50 % pourrait miner plus vite que tout le monde : c'est l'**attaque des 51 %**. Il pourrait annuler ses propres paiements récents ou bloquer certaines transactions, mais il ne pourrait **pas** voler l'argent des autres, parce que chaque transaction doit être signée par son propriétaire.

En pratique, les vols ne passent donc presque jamais par la blockchain elle-même, mais par les **clés privées** : hameçonnage, logiciel malveillant, plateforme d'échange piratée ou accès interne. Le site [Web3 is Going Great](https://www.web3isgoinggreat.com/) en tient un catalogue.

>Exemples réels : on vole les clés, pas la chaîne
> - **Malone Lam** : en se faisant passer pour le support de Google et de Gemini, lui et ses complices obtiennent les codes d'accès d'une victime et volent plus de 4 100 bitcoins (230 millions de dollars). Il est arrêté le **18 septembre 2024** à Miami.
> - **John Daghita (« Lick »)** : il est accusé d'avoir volé plus de 46 millions de dollars en cryptos saisies par le gouvernement américain, grâce à l'accès de l'entreprise de son père. Il est arrêté le **4 mars 2026** à Saint-Martin.
>
> Dans les deux cas, la blockchain n'a pas été piratée : les voleurs ont obtenu **l'accès aux clés**.
>
> Sources : [Département de la Justice](https://www.justice.gov/usao-dc/pr/singaporean-ringleader-245-million-cryptocurrency-racketeering-enterprise-pleads-guilty), [The Block](https://www.theblock.co/news/regulation/2026-03-05-suspect-alleged-46-million-us-marshals-crypto-theft-arrested-saint-martin-fbi-392431)
>
> Pour en savoir plus (vidéos) :
> <!--- [The Kid Who Stole $230,000,000](https://youtu.be/dXx1RnZ2Nlo?si=NoGGIMF_d7EIHXav) -->
> [The Kid Who Stole $230,000,000](https://youtu.be/dXx1RnZ2Nlo?si=NoGGIMF_d7EIHXav)
>
> [He Stole $40,000,000 From His Dads Job](https://youtu.be/GHGPemWq6sA?si=XuhA8yl6Bmq5N9qR)

Ce modèle a aussi des limites :

- **Énergie** : la preuve de travail consomme beaucoup d'électricité. Ethereum est passé en 2022 à la **preuve d'enjeu**.
- **Vie privée** : toutes les transactions sont publiques, seules les adresses sont pseudonymes.
- **Débit** : un bloc toutes les 10 minutes limite le nombre de transactions par seconde.

> [!note] À retenir
> La cryptographie protège les transactions, le consensus protège l'ordre. Le point faible est presque toujours la protection des clés privées.

---

## Sources

- Nakamoto, S. (2008). [*Bitcoin : un système de paiement électronique pair-à-pair*](https://bitcoin.org/files/bitcoin-paper/bitcoin_fr.pdf) (traduction française). [Version originale](https://bitcoin.org/bitcoin.pdf).
- Brownworth, A. [*Blockchain Demo*](https://blockchain.mit.edu/how-blockchain-works/), MIT ([code source](https://github.com/anders94/blockchain-demo)).
- 3Blue1Brown (2017). [*But how does bitcoin actually work?*](https://www.youtube.com/watch?v=bBC-nXj3Ng4) (vidéo).
- Yaga, D., Mell, P., Roby, N. et Scarfone, K. (2018). [*Blockchain Technology Overview*, NIST IR 8202](https://doi.org/10.6028/NIST.IR.8202).
- NIST (2015). [*FIPS 180-4 : Secure Hash Standard*](https://doi.org/10.6028/NIST.FIPS.180-4).
- Certicom Research (2010). [*SEC 2 : Recommended Elliptic Curve Domain Parameters*](https://www.secg.org/sec2-v2.pdf).
- Wuille, P., Nick, J. et Ruffing, T. [*BIP 340 : Schnorr Signatures for secp256k1*](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki).
- Haber, S. et Stornetta, W. S. (1991). [*How to Time-Stamp a Digital Document*](https://doi.org/10.1007/BF00196791). Journal of Cryptology.
- Back, A. (2002). [*Hashcash : A Denial of Service Counter-Measure*](https://nakamotoinstitute.org/library/hashcash).
- Antonopoulos, A. et Harding, D. (2023). [*Mastering Bitcoin*, 3e édition](https://github.com/bitcoinbook/bitcoinbook).
- [Bitcoin Developer Guide](https://developer.bitcoin.org/devguide/).