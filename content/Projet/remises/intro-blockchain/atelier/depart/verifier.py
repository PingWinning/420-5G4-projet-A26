"""
Vérificateur de l'atelier. Usage :  python verifier.py 1   (ou 2, 3)

Chaque étape vérifie aussi les étapes précédentes.
Ne modifiez pas ce fichier.
"""

import sys
import time

import blockchain as bc

reussis = 0


def test(description, condition):
    global reussis
    if condition:
        reussis += 1
        print(f"  OK     {description}")
    else:
        print(f"  ÉCHEC  {description}")
        print("\nCorrigez ce point avant de continuer.")
        sys.exit(1)


def etape1():
    print("Étape 1 : chaîner les blocs par leur empreinte")
    test("sha256('abc') donne l'empreinte attendue",
         bc.sha256("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
    b = bc.Bloc(1, [], "0" * 64, difficulte=0, horodatage=1)
    test("calculer_hash() renvoie 64 caractères hexadécimaux",
         isinstance(b.hash, str) and len(b.hash) == 64)
    h = b.hash
    b.nonce = 1
    test("changer le nonce change le hash", b.calculer_hash() != h)
    b.nonce = 0
    test("le même bloc donne toujours le même hash", b.calculer_hash() == h)

    chaine = bc.Blockchain(difficulte=0)
    for _ in range(3):
        chaine.miner_bloc("mineur")
    test("le bloc 2 pointe vers le hash du bloc 1",
         chaine.chaine[2].hash_precedent == chaine.chaine[1].hash)
    test("une chaîne intacte est valide", chaine.chaine_valide()[0])
    chaine.chaine[1].horodatage = 42
    test("modifier un bloc sans recalculer son hash est détecté",
         not chaine.chaine_valide()[0])
    chaine.chaine[1].hash = chaine.chaine[1].calculer_hash()
    test("recalculer le hash du bloc modifié brise le lien suivant",
         not chaine.chaine_valide()[0])


def etape2():
    print("\nÉtape 2 : la preuve de travail")
    b = bc.Bloc(1, [], "0" * 64, difficulte=3, horodatage=1)
    debut = time.perf_counter()
    b.miner()
    duree = time.perf_counter() - debut
    test("miner() produit un hash qui commence par 000", b.hash.startswith("000"))
    test("le hash miné correspond bien au contenu", b.hash == b.calculer_hash())
    print(f"         (difficulté 3 : nonce = {b.nonce}, {duree:.3f} s)")

    chaine = bc.Blockchain(difficulte=2)
    chaine.miner_bloc("mineur")
    chaine.miner_bloc("mineur")
    test("une chaîne minée est valide", chaine.chaine_valide()[0])
    faux = bc.Bloc(3, chaine.dernier_bloc.transactions, chaine.dernier_bloc.hash, 2)
    faux.hash = faux.calculer_hash()
    if not faux.hash.startswith("00"):
        chaine.chaine.append(faux)
        test("un bloc non miné est refusé", not chaine.chaine_valide()[0])


def etape3():
    print("\nÉtape 3 : portefeuilles et signatures")
    alice, bob = bc.Portefeuille(), bc.Portefeuille()
    test("une adresse est une clé publique compressée (66 caractères hex)",
         len(alice.adresse) == 66)
    tx = bc.Transaction(alice.adresse, bob.adresse, 10)
    tx.signer(alice)
    test("une transaction signée par son expéditeur est valide", tx.signature_valide())
    tx.montant = 1000
    test("modifier le montant après signature invalide la signature",
         not tx.signature_valide())
    fausse = bc.Transaction(alice.adresse, bob.adresse, 10)
    fausse.signature = bob.signer(fausse.contenu())
    test("Bob ne peut pas signer à la place d'Alice", not fausse.signature_valide())

    chaine = bc.Blockchain(difficulte=1)
    chaine.miner_bloc(alice.adresse)
    test(f"Alice reçoit la récompense de {bc.RECOMPENSE}",
         chaine.solde(alice.adresse) == bc.RECOMPENSE)
    tx = bc.Transaction(alice.adresse, bob.adresse, 30)
    tx.signer(alice)
    chaine.ajouter_transaction(tx)
    double = bc.Transaction(alice.adresse, bob.adresse, 30)
    double.signer(alice)
    try:
        chaine.ajouter_transaction(double)
        refusee = False
    except ValueError:
        refusee = True
    test("la double dépense (30 + 30 > 50) est refusée", refusee)
    chaine.miner_bloc(bob.adresse)
    test("après minage : Alice 20, Bob 80",
         chaine.solde(alice.adresse) == 20 and chaine.solde(bob.adresse) == 80)
    test("la chaîne avec transactions est valide", chaine.chaine_valide()[0])


if __name__ == "__main__":
    etape = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    try:
        etape1()
        if etape >= 2:
            etape2()
        if etape >= 3:
            etape3()
    except NotImplementedError as manque:
        print(f"  À FAIRE  {manque}")
        print("\nCette fonction n'est pas encore complétée.")
        sys.exit(1)
    print(f"\nBravo : {reussis} tests réussis pour l'étape {etape} !")
