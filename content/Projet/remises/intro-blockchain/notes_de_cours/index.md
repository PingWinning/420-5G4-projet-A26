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