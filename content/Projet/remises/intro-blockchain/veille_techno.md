+++
title = "Veille technologique"
weight = 1
+++

Sujet : **introduction à la blockchain** : comment fonctionne une chaîne de blocs.

Je me limite aux fondements, avec Bitcoin comme exemple : le hachage, la structure d'un bloc, le chaînage, les signatures (clé privée / clé publique), le minage par preuve de travail et le réseau pair-à-pair qui garde une copie du registre. Je laisse de côté les contrats intelligents, la DeFi, les NFT et les détails de la preuve d'enjeu.

**Point de départ.** J'ai découvert le sujet avec la démo du MIT, [*How Blockchain Works*](https://blockchain.mit.edu/how-blockchain-works/). J'en avais retenu ceci : une blockchain est un registre public de transactions, découpé en blocs ; si on modifie un bloc, son hash change et tous les blocs suivants deviennent invalides, il faut donc les miner de nouveau.

---

## 1. Prompt et réponses des LLM

| | LLM principal | Second LLM (comparaison) |
|---|---|---|
| Outil | claude.ai | chatgpt.com |
| Modèle et version | Claude Opus 5.5 (effort moyen) | ChatGPT, compte gratuit, modèle par défaut (version non affichée) |
| Mode actif | Recherche web activée | Recherche web activée |
| Date | 1er décembre 2026 | 1er décembre 2026 |
| Lien de partage | <https://claude.ai/share/bd0ad272-a2c2-4857-b4bd-4c13e5218b2a> | <https://chatgpt.com/share/6b0f78d4-f968-83ea-9637-b4a14e278308> |

### Prompt

```text
Je prépare un cours d'introduction à la blockchain pour des étudiants de 5e session
en informatique. Ils connaissent Python, Docker, les listes chaînées et les
fonctions de hachage de base.
Cartographie le sujet : quelles notions sont essentielles pour comprendre comment
une blockchain fonctionne, dans quel ordre les enseigner, et quelles sont les
sources primaires de référence (spécifications, documentation officielle,
articles fondateurs) ?
Pour chaque affirmation importante, cite ta source avec un lien.
```

### Réponse de Claude

{{% expand title="**Réponse complète de Claude**"%}}

Je rassemble les sources primaires (articles fondateurs, spécifications, documentation officielle) pour construire la carte du sujet.

Voici une proposition de cartographie en **8 modules**. L'ordre part de ce que vos étudiants connaissent déjà (listes chaînées, hachage) pour arriver au consensus, la partie vraiment nouvelle pour eux.

#### Fil conducteur : quel problème la blockchain résout-elle ?

Partez du problème, avant toute technique. L'article de Nakamoto (2008) s'attaque à la **double dépense** sans tiers de confiance. Les signatures numériques règlent une partie de la question, mais elles perdent leur intérêt si un intermédiaire de confiance reste nécessaire pour empêcher la double dépense. Toute la suite du cours répond à cette question.

#### Ordre d'enseignement

**Module 1 : Primitives cryptographiques (révision et approfondissement)**
- *Hachage* : SHA-256 et ses propriétés (résistance aux collisions et aux préimages). La norme FIPS 180-4 du NIST définit la famille SHA, dont SHA-256, qui produit un condensé de taille fixe. À noter : le NIST a annoncé en 2023 son intention de réviser FIPS 180-4.
- *Signatures à clé publique* : c'est la nouveauté pour eux. Bitcoin utilise la courbe secp256k1, dont les paramètres sont publiés dans le document SEC 2 du SECG. Son équation est y² = x³ + 7. Bitcoin signait historiquement en ECDSA sur cette courbe. BIP 340 normalise des signatures Schnorr de 64 octets sur la même courbe.

**Module 2 : Du chaînage par hachage à l'horodatage**
C'est le pont naturel depuis les listes chaînées : on remplace le pointeur mémoire par un *pointeur de hachage*. L'idée n'a pas commencé avec Bitcoin. Haber et Stornetta ont proposé dès 1990-1991 des procédés d'horodatage numérique qui empêchent d'antidater ou de postdater un document. Nakamoto reprend explicitement cette idée : sa solution part d'un serveur d'horodatage qui hache un bloc d'éléments et en publie largement l'empreinte.

**Module 3 : Arbres de Merkle et structure d'un bloc**
- Merkle a présenté à CRYPTO '87 un schéma de signature fondé sur une fonction de chiffrement conventionnelle. Les arbres de hachage qui portent son nom en sont issus.
- Dans Bitcoin, les hachages des transactions sont appariés et rehachés jusqu'à ce qu'il n'en reste qu'un, la racine de Merkle, qui est stockée dans l'en-tête du bloc.
- Exercice clé : construire une preuve d'inclusion en O(log n).

**Module 4 : Transactions et modèle d'état**
- Le livre blanc définit une pièce électronique comme une chaîne de signatures numériques.
- Comparez ensuite les deux grands modèles : UTXO (Bitcoin) et comptes (Ethereum). Le livre blanc d'Ethereum présente le registre comme une fonction de transition d'état : une transaction fait passer le système d'un état à un autre, à la manière d'un virement entre deux comptes. Le même texte explique aussi la validation UTXO : la signature doit correspondre au propriétaire, et la somme des entrées doit couvrir celle des sorties.

**Module 5 : Preuve de travail**
- Historique : Dwork et Naor ont lancé le concept au début des années 1990 contre le spam. Ce qui le caractérise, c'est l'asymétrie : le calcul est coûteux à produire mais facile à vérifier. Adam Back a proposé Hashcash en 1997, puis a fait le bilan du mécanisme dans un article de 2002.
- Dans Bitcoin, un bloc scellé par la preuve de travail ne peut être modifié qu'en refaisant ce travail, et aussi celui de tous les blocs qui le suivent.
- Labo Python : un mineur jouet avec un ajustement de difficulté.

**Module 6 : Réseau pair-à-pair et consensus de Nakamoto**
- Le livre blanc décrit le protocole réseau en étapes : diffusion des transactions, assemblage en bloc, recherche de la preuve de travail, diffusion du bloc, validation, puis minage par-dessus le bloc accepté.
- Points à faire comprendre : bifurcations (forks), confirmations, hypothèse de majorité honnête. La sécurité suppose que les nœuds honnêtes contrôlent ensemble plus de puissance de calcul que tout groupe d'attaquants coordonnés. Précisez aussi que la « chaîne la plus longue » du livre blanc désigne en pratique la chaîne qui a le plus de travail cumulé.
- Labo Docker : un nœud `bitcoind` en mode regtest. Ce mode crée instantanément une blockchain privée qui suit les règles de base de testnet. On mine d'abord 101 blocs, parce que la récompense coinbase n'est dépensable qu'après 100 confirmations. Attention : l'ancienne commande `generate` n'existe plus depuis Bitcoin Core 18.0. Il faut utiliser `generatetoaddress`.

**Module 7 : Fondements théoriques du consensus (pour les plus forts)**
- Lamport, Shostak et Pease (1982) montrent qu'avec de simples messages oraux, un accord n'est possible que si plus des deux tiers des généraux sont loyaux. Avec des messages signés infalsifiables, il l'est quel que soit le nombre de traîtres.
- PBFT (Castro et Liskov, 1999) assure sûreté et vivacité tant qu'au plus un tiers des répliques sont défaillantes.
- Garay, Kiayias et Leonardos ont formalisé le « backbone » de Bitcoin et en ont prouvé deux propriétés, le préfixe commun et la qualité de chaîne.
- Ce que l'hypothèse de majorité ne garantit pas : Eyal et Sirer montrent qu'un groupe de mineurs qui pratique le « selfish mining » attire les mineurs rationnels, jusqu'à pouvoir devenir majoritaire.

**Module 8 : Ouverture (au-delà de Bitcoin)**
- *Contrats intelligents* : le livre blanc d'Ethereum date de 2014, avant le lancement de 2015. ethereum.org prévient qu'il ne reflète plus la plateforme actuelle, qui est passée à la preuve d'enjeu avec The Merge en 2022.
- *Preuve d'enjeu* : le consensus d'Ethereum, Gasper, combine Casper FFG (pour la finalité) et LMD-GHOST (pour le choix de branche).
- *Blockchains permissionnées* : Hyperledger Fabric permet de brancher différents protocoles de consensus et exécute du code écrit dans des langages généralistes, sans dépendre d'une cryptomonnaie.

#### Sources primaires de référence

| Notion | Source primaire | Lien |
|---|---|---|
| Problème et architecture | Nakamoto, *Bitcoin: A Peer-to-Peer Electronic Cash System* (2008) | [bitcoin.org/bitcoin.pdf](https://bitcoin.org/bitcoin.pdf) |
| Horodatage chaîné | Haber et Stornetta, *J. Cryptology* 3 (1991) | [doi:10.1007/BF00196791](https://doi.org/10.1007/BF00196791) |
| Arbres de Merkle | Merkle, CRYPTO '87 | [doi:10.1007/3-540-48184-2_32](https://doi.org/10.1007/3-540-48184-2_32) |
| SHA-256 | NIST FIPS 180-4 | [doi:10.6028/NIST.FIPS.180-4](https://doi.org/10.6028/NIST.FIPS.180-4) |
| Courbe secp256k1 | SECG, SEC 2 v2.0 | [secg.org/sec2-v2.pdf](https://www.secg.org/sec2-v2.pdf) |
| Signatures Schnorr | BIP 340 | [github.com/bitcoin/bips](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) |
| Preuve de travail | Back, *Hashcash* (2002) | [nakamotoinstitute.org/library/hashcash](https://nakamotoinstitute.org/library/hashcash) |
| Tolérance byzantine | Lamport et al. (1982) ; Castro et Liskov (1999) | [microsoft.com/research](https://www.microsoft.com/en-us/research/publication/byzantine-generals-problem/) · [pmg.csail.mit.edu](https://pmg.csail.mit.edu/papers/osdi99.pdf) |
| Analyse formelle | Garay et al., *Bitcoin Backbone* | [eprint.iacr.org/2014/765](https://eprint.iacr.org/2014/765) |
| Attaques | Eyal et Sirer, *Majority is not Enough* | [arXiv:1311.0243](https://arxiv.org/abs/1311.0243) |
| Documentation Bitcoin | Developer Guide et Reference, bitcoin.org | [developer.bitcoin.org](https://developer.bitcoin.org/devguide/block_chain.html) |
| Ethereum | Livre blanc ; Yellow Paper ; EELS (spécification en Python) | [ethereum.org/whitepaper](https://ethereum.org/en/whitepaper) · [yellowpaper](https://ethereum.github.io/yellowpaper/paper.pdf) · [execution-specs](https://github.com/ethereum/execution-specs) |
| Preuve d'enjeu | Buterin et al., *Gasper* | [arXiv:2003.03052](https://arxiv.org/pdf/2003.03052.pdf) |
| Permissionné | Androulaki et al., *Hyperledger Fabric* (EuroSys 2018) | [arXiv:1801.10228](https://arxiv.org/abs/1801.10228) |

**Deux mises en garde sur ces sources :**
- La documentation de bitcoin.org n'est pas une spécification. Elle le dit elle-même et avertit qu'elle contient probablement des erreurs. Dans Bitcoin, c'est l'implémentation de Bitcoin Core qui fait foi.
- Le Yellow Paper est périmé : il s'arrête à la mise à jour Shanghai (avril 2023). Pour vos étudiants qui connaissent Python, l'EELS est un meilleur choix : c'est une implémentation de référence exécutable, en Python, de la couche d'exécution d'Ethereum, livrée avec ses tests.

Voulez-vous que j'en fasse un document de cours (avec des objectifs d'apprentissage et des labos par module), ou que je place cette progression sur un Whiteboard ?

{{% /expand %}}

### Réponse de ChatGPT

{{% expand title="**Réponse complète de ChatGPT**"%}}

#### Cartographie pédagogique : comprendre le fonctionnement d'une blockchain

**Public cible :** étudiants de 5e session en Techniques de l'informatique.

**Prérequis :** Python, Docker, listes chaînées et fonctions de hachage.

**Objectif pédagogique :** comprendre comment plusieurs ordinateurs peuvent maintenir un registre commun, vérifier des transactions et empêcher la double dépense sans dépendre d'une autorité centrale.

Je recommande de construire le cours autour d'une question centrale :

> Comment un réseau d'ordinateurs qui ne se font pas nécessairement confiance peut-il s'entendre sur un historique commun de transactions, sans qu'un participant puisse facilement le falsifier ?

Il faut distinguer trois dimensions complémentaires :

1. **La structure des données :** comment les blocs sont construits et reliés.
2. **Le fonctionnement du réseau :** comment les transactions et les blocs sont échangés et vérifiés.
3. **Le mécanisme de consensus :** comment les participants s'accordent sur l'historique valide.

Une blockchain n'est donc pas simplement une liste chaînée sécurisée : c'est un système distribué combinant cryptographie, réseau pair-à-pair, règles de validation et mécanisme de consensus.

#### 1. Les notions essentielles, dans l'ordre d'enseignement

Je propose une progression en neuf étapes. Elle part des connaissances déjà acquises en programmation et aboutit au fonctionnement d'un réseau blockchain complet.

**1. Fonctions de hachage cryptographique**

- SHA-256, empreinte numérique et effet avalanche.
- Même entrée = même empreinte.
- Une modification des données produit une empreinte différente.
- Résistance à la préimage et aux collisions.

*Lien avec les acquis :* utiliser Python et `hashlib.sha256()` pour vérifier l'intégrité de données.

**2. Structure d'un bloc**

- En-tête : empreinte du bloc précédent, horodatage, difficulté et nonce.
- Corps : ensemble de transactions.
- Racine de Merkle : empreinte représentant les transactions du bloc.
- Lien entre l'identifiant du bloc et son contenu.

*Exercice :* créer une classe Python `Block` avec `previous_hash`, `timestamp`, `transactions` et `nonce`.

**3. Chaîne de blocs et immutabilité**

- Chaque bloc référence cryptographiquement le précédent.
- Une modification historique invalide les liens suivants.
- Recalculer les empreintes ne suffit pas à garantir la sécurité : il faut aussi considérer le coût du consensus.
- Notion de registre append-only.

*Exercice :* modifier une ancienne transaction et observer la rupture de la chaîne.

**4. Cryptographie asymétrique et transactions**

- Clé privée et clé publique.
- Signatures numériques.
- Vérification de l'autorisation d'une transaction.
- Adresses et propriété numérique.

*Exercice :* signer une transaction en Python et vérifier sa signature avec la clé publique.

**5. Réseau distribué pair-à-pair (P2P)**

- Nœuds, propagation des transactions et des blocs.
- Réception, validation et retransmission.
- Mempool : transactions en attente.
- Réplication du registre sur plusieurs machines.
- Différence entre nœud complet et mineur.

*Exercice :* faire communiquer trois nœuds Python dans des conteneurs Docker.

**6. Consensus et preuve de travail (Proof of Work)**

- Recherche d'un nonce produisant un hash inférieur à une cible.
- Difficulté et coût computationnel.
- Minage et récompense.
- Chaîne avec le plus de travail cumulé.
- Attaque des 51 % et réorganisation de la chaîne.

*Exercice :* miner un bloc avec Python en recherchant un hash commençant par plusieurs zéros.

**7. Double dépense et résolution des conflits**

- Un même actif numérique ne doit pas être dépensé deux fois.
- Deux transactions concurrentes peuvent être diffusées.
- Les nœuds vérifient les règles et l'historique des dépenses.
- Les confirmations renforcent la confiance dans le règlement.
- Fork temporaire et réorganisation.

*Question centrale :* comment les nœuds choisissent-ils un historique commun sans banque centrale ?

**8. Autres mécanismes de consensus**

- Proof of Stake (PoS).
- Validateurs et mise en jeu de jetons.
- Attestations, pénalités et finalité.
- Différences entre PoW et PoS.
- Tolérance aux pannes byzantines (BFT).

*Objectif :* comprendre que la preuve de travail n'est pas la seule façon de parvenir à un consensus distribué.

**9. Applications et limites**

- Contrats intelligents (smart contracts).
- Jetons et monnaies numériques.
- Frais de transaction.
- Scalabilité et consommation énergétique.
- Sécurité, gouvernance et limites de décentralisation.

*Objectif :* relier les mécanismes techniques à des applications concrètes.

#### 2. Comprendre les mécanismes qui empêchent la double dépense

C'est probablement le point le plus important à faire comprendre aux étudiants.

Prenons un exemple : Alice possède 10 unités numériques et souhaite envoyer ces 10 unités à Bob. Elle tente simultanément de les envoyer à Charlie.

**Exemple : deux transactions concurrentes**

- **Alice** : 10 unités disponibles
- **Transaction A** : 10 → Bob (valide si première)
- **Transaction B** : 10 → Charlie (conflit)
- **Validation distribuée** : les nœuds appliquent les mêmes règles de validation et de consensus. Une seule dépense est retenue dans l'historique accepté.

Il faut enseigner les mécanismes suivants :

| Mécanisme | Rôle |
|---|---|
| Signature numérique | Prouver l'autorisation de dépenser |
| Identifiant et référence des fonds | Identifier ce qui est dépensé |
| Validation | Refuser les dépenses invalides |
| Propagation P2P | Informer les participants |
| Consensus | Déterminer l'historique accepté |
| Confirmations | Augmenter la difficulté de réécriture de l'historique |

**Nuance essentielle :** les fonctions de hachage ne préviennent pas directement la double dépense. Elles rendent les modifications détectables. C'est la combinaison de la validation des transactions, de leur ordonnancement et du consensus qui permet de résoudre le problème.

Dans Bitcoin, le modèle UTXO est particulièrement intéressant à enseigner : chaque transaction consomme des sorties non dépensées et en crée de nouvelles. Une sortie ne peut être consommée qu'une seule fois dans un historique valide.

#### 3. Les architectures à comparer

Il est important de ne pas enseigner Bitcoin comme si toutes les blockchains fonctionnaient exactement de la même façon.

| Caractéristique | Bitcoin | Ethereum |
|---|---|---|
| Modèle de données | UTXO | Comptes et état global |
| Consensus actuel | Proof of Work | Proof of Stake |
| Autorisation | Signatures numériques | Signatures numériques |
| Fonction principale | Transfert de valeur | Exécution de transactions et contrats intelligents |
| Participants | Nœuds et mineurs | Nœuds et validateurs |

Sources : documentation technique [Bitcoin](https://developer.bitcoin.org/devguide/) et documentation officielle [Ethereum](https://ethereum.org/developers/docs/).

**Les distinctions techniques à faire retenir**

- **Hash ≠ chiffrement :** le hash produit une empreinte, il ne permet pas de retrouver le contenu original.
- **Signature ≠ chiffrement :** une signature prouve l'autorisation et permet de vérifier l'intégrité.
- **Chaîne ≠ consensus :** relier des blocs ne suffit pas à décider quelle chaîne est acceptée.
- **Décentralisation ≠ absence de règles :** les participants appliquent un protocole commun.
- **Immuabilité ≠ impossibilité absolue de modification :** il s'agit d'une résistance à la modification, avec des garanties qui dépendent du mécanisme de consensus.

Le NIST présente précisément les fonctions de hachage, les signatures, les transactions, les blocs et les mécanismes de consensus comme les composants fondamentaux de cette technologie.

#### 4. Sources primaires et références techniques

Voici les références que je privilégierais pour préparer le cours. Elles comprennent les documents fondateurs, la documentation des protocoles et les spécifications maintenues par leurs communautés techniques.

**1. Bitcoin – Whitepaper** *(fondateur)*

- **Auteur :** Satoshi Nakamoto
- **Date :** 31 octobre 2008.
- [Lire le document original (PDF)](https://bitcoin.org/bitcoin.pdf)
- **Couvre :** transactions, double dépense, horodatage, réseau P2P, Proof of Work, consensus et récompense des mineurs.
- **Pourquoi le consulter :** c'est le document fondateur qui expose le problème et la solution proposés par Bitcoin. À lire en priorité, notamment les sections 2 à 6.

**2. Bitcoin Developer Guide** *(technique)*

- **Organisme :** Bitcoin.org / communauté de documentation Bitcoin.
- **Date :** documentation évolutive.
- [Consulter le guide](https://developer.bitcoin.org/devguide/)
- **Couvre :** structure des blocs, transactions, UTXO, minage, réseau P2P et portefeuilles.
- **Pourquoi le consulter :** excellent passage entre les concepts théoriques et une implémentation informatique. Les sections *Block Chain*, *Transactions*, *Mining* et *P2P Network* sont particulièrement utiles. Attention : le site précise que ce guide n'est pas une spécification normative du consensus.

**3. NIST IR 8202 – Blockchain Technology Overview** *(référence institutionnelle)*

- **Auteurs :** Dylan Yaga, Peter Mell, Nik Roby et Karen Scarfone.
- **Date :** octobre 2018.
- [Lire le rapport officiel](https://doi.org/10.6028/NIST.IR.8202)
- **Couvre :** cryptographie, signatures numériques, transactions, registres distribués, blocs, consensus, Proof of Work et Proof of Stake.
- **Pourquoi le consulter :** synthèse technique institutionnelle, structurée et accessible. Particulièrement adaptée à la préparation de supports pédagogiques.

**4. Ethereum – Documentation officielle** *(documentation)*

- **Organisme :** Ethereum Foundation et contributeurs.
- **Date :** documentation évolutive.
- [Documentation technique](https://ethereum.org/developers/docs/)
- **Couvre :** comptes, transactions, blocs, EVM, gas, nœuds, clients et consensus Proof of Stake.
- **Pourquoi le consulter :** permet de comparer une blockchain programmable avec le modèle de transfert de valeur de Bitcoin.

**5. Ethereum Consensus Specifications** *(spécification)*

- **Organisme :** équipe de développement Ethereum.
- **Date :** dépôt évolutif, avec versions successives des spécifications.
- [Consulter les spécifications](https://github.com/ethereum/consensus-specs)
- **Couvre :** validateurs, attestations, blocs, finalité, règles de consensus et Proof of Stake.
- **Pourquoi le consulter :** véritable référence technique pour comprendre les règles du protocole Ethereum. Les étudiants peuvent notamment découvrir comment une spécification se traduit en structures de données et algorithmes.

**6. Practical Byzantine Fault Tolerance** *(article scientifique fondateur)*

- **Auteurs :** Miguel Castro et Barbara Liskov.
- **Date :** 1999, OSDI.
- [Lire l'article original (PDF)](https://pdos.csail.mit.edu/archive/6.824-2007/papers/castro-practicalbft.pdf)
- **Couvre :** consensus distribué, tolérance aux comportements malveillants et réplication d'états.
- **Pourquoi le consulter :** introduit le problème des généraux byzantins dans un contexte informatique concret. Utile pour comprendre les familles de consensus, sans confondre PBFT avec le mécanisme de consensus de Bitcoin.

#### 5. Comment exploiter ces sources en classe

Je suggère de ne pas commencer par lire les spécifications protocolaires ligne par ligne. Il vaut mieux suivre une progression où chaque document répond à une question précise.

| Étape | Lecture recommandée | Question pédagogique |
|---|---|---|
| 1 | NIST IR 8202 | De quels composants une blockchain est-elle constituée ? |
| 2 | Bitcoin Whitepaper, sections 2–3 | Comment représenter et signer une transaction ? |
| 3 | Bitcoin Developer Guide | Comment sont construits les blocs et les UTXO ? |
| 4 | Whitepaper, sections 4–6 | Comment le Proof of Work ordonne-t-il les transactions ? |
| 5 | Bitcoin Developer Guide, P2P Network | Comment les nœuds communiquent-ils ? |
| 6 | Castro et Liskov | Qu'est-ce qu'un système tolérant aux comportements malveillants ? |
| 7 | Ethereum documentation | Comment une autre architecture implémente-t-elle le consensus ? |
| 8 | Ethereum Consensus Specifications | Comment ces règles sont-elles définies formellement ? |

#### 6. Ce qui est essentiel et ce qui peut attendre

Pour un cours d'introduction, je classerais les notions ainsi :

**À maîtriser absolument** (priorité 1)

- SHA-256 et intégrité des données
- Structure des blocs et chaîne de hash
- Signatures numériques
- Transactions et UTXO
- Réseau P2P et nœuds
- Proof of Work
- Consensus et double dépense

**À comprendre conceptuellement** (priorité 2)

- Arbres de Merkle
- Forks et réorganisations
- Proof of Stake
- Tolérance aux pannes byzantines
- Finalité des transactions

**Pour approfondir** (priorité 3)

- Smart contracts et EVM
- Gas et frais
- Scalabilité et Layer 2
- Gouvernance et mises à jour de protocole
- Attaques avancées et vulnérabilités

#### 7. Recommandation pédagogique finale

Le meilleur fil conducteur est de construire progressivement une blockchain simplifiée en Python :

1. Calculer un hash.
2. Construire un bloc.
3. Relier plusieurs blocs.
4. Ajouter des transactions signées.
5. Ajouter une validation des transactions.
6. Implémenter un minage par Proof of Work.
7. Simuler plusieurs nœuds avec Docker.
8. Simuler une double dépense et observer comment le consensus résout le conflit.

**Le résultat attendu :** les étudiants doivent être capables d'expliquer pourquoi une blockchain est sécurisée, ce que chaque mécanisme apporte et quelles hypothèses sont nécessaires à sa sécurité.

La distinction fondamentale à leur faire retenir est la suivante :

> La cryptographie permet de vérifier les données. Le réseau distribué permet de les partager. Le consensus permet aux participants de s'accorder sur leur historique.

C'est cette combinaison, et non le simple chaînage de blocs, qui constitue le cœur du fonctionnement d'une blockchain.

{{% /expand %}}

### Discussion

Les deux réponses proposent presque le même ordre : hachage -> bloc et chaînage -> signatures -> transactions -> preuve de travail -> réseau et consensus. Ça correspond aussi à l'ordre de la démo du MIT.

La réponse m'a fait corriger une erreur dans ce que je croyais savoir : les blocs ne sont **pas** « hachés par des clés publiques et privées ». Le hachage (SHA-256) n'utilise aucune clé. Les clés servent à **signer les transactions**, pour prouver que c'est bien le propriétaire qui dépense.

Ce que les LLM ajoutent par rapport à la démo : le **réseau** (chaque nœud a une copie) et le **consensus** (la chaîne avec le plus de travail cumulé l'emporte). C'est pour ça que re-miner tous les blocs ne suffit pas à tricher : il faudrait aller plus vite que tout le reste du réseau.

Claude va plus loin en théorie (BFT, preuves formelles, attaques) et propose un labo Docker concret (`bitcoind` en *regtest*). ChatGPT est plus pédagogique (question centrale, exercices par étape). Les deux débordent sur Ethereum, ce qui dépasse l'étendue que j'ai choisie.

---

## 2. Audit des citations

| Source citée | Ce que le LLM affirme | Ce que dit vraiment la source | Verdict |
|---|---|---|---|
| [Livre blanc](https://bitcoin.org/bitcoin.pdf) (les deux) | Document fondateur, 2008 ; double dépense, PoW, réseau | Exact : sections 2 (Transactions) à 6 (Incentive) | fidèle |
| [NIST IR 8202](https://doi.org/10.6028/NIST.IR.8202) (ChatGPT) | Yaga, Mell, Roby, Scarfone, octobre 2018 ; hachage, signatures, PoW, PoS | Auteurs, date et contenu exacts | fidèle |
| [Bitcoin Developer Reference](https://developer.bitcoin.org/reference/intro.html) (les deux) | La documentation n'est pas une spécification | Exact : la page le dit et avertit qu'elle contient probablement des erreurs ; seul le comportement des programmes du réseau sert de référence | fidèle |
| Livre blanc via coda.io, strategy.com, sec.gov (Claude) | Plusieurs affirmations sur le livre blanc | Le contenu est juste, mais Claude cite des copies sur des sites tiers au lieu de [bitcoin.org/bitcoin.pdf](https://bitcoin.org/bitcoin.pdf) | fidèle, mauvaise source |
| Wikipédia et Scribd (Claude) | Historique de la preuve de travail (Dwork et Naor, Hashcash) | Sources secondaires ; l'original est le [papier Hashcash](https://nakamotoinstitute.org/library/hashcash), que Claude cite aussi dans son tableau | fidèle, source secondaire |

---

## 3. Comparaison méthodologique

| Critère | Claude | ChatGPT | Démo du MIT |
|---|---|---|---|
| Couverture | 8 modules, très complet, plus théorique | 9 étapes, plus pédagogique | Hachage, bloc, chaîne, minage, réseau |
| Exactitude | Pas d'erreur trouvée | Une erreur (PBFT) | Exacte mais simplifiée |
| Qualité des sources | Beaucoup d'articles originaux, mais aussi des copies tierces | 6 bonnes sources officielles | Aucune source citée |

Les LLM donnent vite une carte complète du sujet avec des liens, ce qu'une recherche manuelle ne fait pas. Mais il faut ouvrir chaque source : ChatGPT a mal résumé un article et Claude cite parfois des copies au lieu de l'original. Les deux LLM sont d'accord sur l'essentiel.

---

## 4. Source pivot

**Je retiens la [démo d'Anders Brownworth au MIT](https://blockchain.mit.edu/hash/)** ([code GitHub](https://github.com/anders94/blockchain-demo)).

C'est là que j'ai compris le sujet, et elle montre dans l'ordre presque toutes les notions des deux LLM : hachage, bloc, chaîne, minage, réseau distribué. Elle ne couvre pas les clés et les signatures dans ses premières étapes : c'est ce que mon cours devra ajouter, avec le code Python (signature d'une transaction) et plusieurs nœuds dans Docker.

---

## 5. Corpus pour les notes de cours

| Source | Type | Ce qu'elle couvre | Pourquoi je la retiens |
|---|---|---|---|
| Nakamoto, S. (2008). [*Bitcoin: A Peer-to-Peer Electronic Cash System*](https://bitcoin.org/bitcoin.pdf) - [traduction française](https://bitcoin.org/files/bitcoin-paper/bitcoin_fr.pdf) | Article fondateur | Double dépense, chaînage, preuve de travail, réseau | Source d'origine, courte (9 pages), cité par les deux LLM |
| [Démo du MIT, A. Brownworth](https://blockchain.mit.edu/how-blockchain-works/) | Démo interactive | Hachage -> bloc -> chaîne -> réseau | Visuelle, idéale pour débuter |
| NIST (2018). [*Blockchain Technology Overview*, NIST IR 8202](https://doi.org/10.6028/NIST.IR.8202) | Rapport gouvernemental | Vue d'ensemble neutre, limites | Source neutre, non promotionnelle |
| Antonopoulos, A. et Harding, D. (2023). [*Mastering Bitcoin*, 3e éd.](https://github.com/bitcoinbook/bitcoinbook) | Livre technique libre | Clés, transactions, minage | Récent et gratuit ; explique bien les clés |
| [Bitcoin Developer Guide](https://developer.bitcoin.org/devguide/) | Documentation | Blocs, transactions, P2P, minage | Proche du code, pour aller plus loin |
| Brownworth, A. (2016). [*Blockchain Demo*](https://andersbrownworth.com/blockchain/) ([code](https://github.com/anders94/blockchain-demo), [vidéo](https://andersbrownworth.com/blockchain/)) | Démonstration interactive (licence MIT) | Hash, bloc, minage, chaîne, blockchain distribuée, jetons, coinbase | Ma source pivot : elle fixe l'étendue et l'ordre du cours. |
| Gundersen, G. (2021). [*Blockchain in 19 Lines of Python*](https://www.gregorygundersen.com/blog/2021/09/19/blockchain/) | Billet de blogue technique | Pointeurs de hachage, liste chaînée de blocs, détection d'une modification | Code Python très court, idéal pour faire le lien avec les listes chaînées que mes étudiants connaissent déjà |
---

## 6. Suivre la communauté

| Source | Type | Ce qu'on y suit |
|---|---|---|
| [Bitcoin Optech](https://bitcoinops.org/) | Infolettre hebdomadaire technique | Changements techniques de Bitcoin |
| [Bitcoin Core sur GitHub](https://github.com/bitcoin/bitcoin) | Dépôt de code | Activité réelle des développeurs |
| [3Blue1Brown, *But how does bitcoin actually work?*](https://www.youtube.com/watch?v=bBC-nXj3Ng4) | Vidéo | Explication visuelle des fondements |
| [Anders Brownworth, *Blockchain 101*](https://ethereum.org/fr/videos/blockchain-101-visual-demo/) | Vidéo + démo libre | Démonstration visuelle hachage -> chaîne -> réseau |
| [ZachXBT sur X](https://x.com/zachxbt) | Enquêteur indépendant | Analyse de vols et fraudes retracés sur la blockchain |
| [Molly White, *Web3 is Going Great*](https://www.web3isgoinggreat.com/) | Site critique | Incidents, fraudes et échecs : un contrepoids aux sources promotionnelles |
| r/Bitcoin, r/ethereum | Forums Reddit | Humeur de la communauté (à lire avec esprit critique) |
| [Delving Bitcoin](https://delvingbitcoin.org/) *(proposé par les deux LLM)* | Forum des développeurs | Discussions de protocole à la source, avant qu'elles deviennent des BIP |