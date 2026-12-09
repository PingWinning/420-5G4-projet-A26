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