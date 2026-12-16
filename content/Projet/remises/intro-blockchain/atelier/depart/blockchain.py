"""
Mini-blockchain pédagogique (VERSION DE DÉPART)

Cherchez les commentaires « À COMPLÉTER » : ce sont les seuls endroits à modifier..

Étape 1 : des blocs chaînés par leur empreinte (hash).
Étape 2 : la preuve de travail (minage avec un nonce).
Étape 3 : des portefeuilles, des transactions signées et des soldes.
(L'étape 0, la liste chaînée classique, est dans liste_chainee.cpp.)

Le module n'utilise que la bibliothèque standard, plus `ecdsa` pour les signatures.
"""

import hashlib
import json
import time

from ecdsa import SECP256k1, BadSignatureError, SigningKey, VerifyingKey

DIFFICULTE = 4        # nombre de zéros hexadécimaux exigés au début du hash
RECOMPENSE = 50       # unités créées pour le mineur à chaque bloc
COINBASE = "COINBASE"  # expéditeur spécial de la transaction de récompense


def sha256(texte: str) -> str:
    """Empreinte SHA-256 d'un texte, en hexadécimal (64 caractères)."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Étape 3 : portefeuilles et transactions
# (défini avant Bloc parce qu'un bloc contient des transactions)
# --------------------------------------------------------------------------

class Portefeuille:
    """Une paire de clés secp256k1. L'adresse est la clé publique compressée."""

    def __init__(self, cle_privee_hex: str | None = None):
        if cle_privee_hex:
            self._cle_privee = SigningKey.from_string(
                bytes.fromhex(cle_privee_hex), curve=SECP256k1)
        else:
            self._cle_privee = SigningKey.generate(curve=SECP256k1)
        self.cle_publique = self._cle_privee.get_verifying_key()

    @property
    def adresse(self) -> str:
        return self.cle_publique.to_string("compressed").hex()

    def signer(self, message: str) -> str:
        return self._cle_privee.sign(message.encode("utf-8")).hex()


class Transaction:
    def __init__(self, expediteur: str, destinataire: str, montant: int,
                 signature: str | None = None):
        self.expediteur = expediteur
        self.destinataire = destinataire
        self.montant = montant
        self.signature = signature

    def contenu(self) -> str:
        """Ce qui est signé : tout sauf la signature elle-même."""
        return json.dumps({
            "expediteur": self.expediteur,
            "destinataire": self.destinataire,
            "montant": self.montant,
        }, sort_keys=True)

    def signer(self, portefeuille: Portefeuille) -> None:
        if portefeuille.adresse != self.expediteur:
            raise ValueError("On ne peut signer qu'avec la clé de l'expéditeur")
        # À COMPLÉTER (étape 3) : signer le contenu de la transaction avec le
        # portefeuille et ranger le résultat dans self.signature.
        raise NotImplementedError("Transaction.signer() : étape 3")

    def signature_valide(self) -> bool:
        if self.expediteur == COINBASE:
            return True  # la récompense n'est pas signée ; Blockchain vérifie son montant
        if not self.signature:
            return False
        # À COMPLÉTER (étape 3) : vérifier la signature avec la clé publique de
        # l'expéditeur (son adresse). Renvoyer False si la vérification échoue.
        # Indices :
        #   cle = VerifyingKey.from_string(bytes.fromhex(self.expediteur), curve=SECP256k1)
        #   cle.verify(signature_en_octets, message_en_octets) lève BadSignatureError
        #   si la signature ne correspond pas.
        raise NotImplementedError("Transaction.signature_valide() : étape 3")

    def to_dict(self) -> dict:
        return {"expediteur": self.expediteur, "destinataire": self.destinataire,
                "montant": self.montant, "signature": self.signature}

# --------------------------------------------------------------------------
# Étapes 1 et 2 : le bloc et son minage
# --------------------------------------------------------------------------

class Bloc:
    def __init__(self, index: int, transactions: list, hash_precedent: str,
                 difficulte: int = DIFFICULTE, horodatage: float | None = None,
                 nonce: int = 0):
        self.index = index
        self.transactions = transactions          # liste de Transaction
        self.hash_precedent = hash_precedent
        self.difficulte = difficulte
        self.horodatage = time.time() if horodatage is None else horodatage
        self.nonce = nonce
        self.hash = self.calculer_hash()

    # Étape 1
    def contenu(self) -> str:
        """Sérialisation stable (sort_keys) : même bloc => même texte => même hash."""
        return json.dumps({
            "index": self.index,
            "transactions": [t.to_dict() for t in self.transactions],
            "hash_precedent": self.hash_precedent,
            "difficulte": self.difficulte,
            "horodatage": self.horodatage,
            "nonce": self.nonce,
        }, sort_keys=True)

    def calculer_hash(self) -> str:
        # À COMPLÉTER (étape 1) : renvoyer l'empreinte SHA-256 du contenu du bloc.
        # Indice : les fonctions sha256() et self.contenu() existent déjà.
        return "0" * 64

    # Étape 2
    def miner(self) -> str:
        """Cherche un nonce tel que le hash commence par `difficulte` zéros."""
        # À COMPLÉTER (étape 2) : partir de nonce = 0, recalculer le hash et
        # augmenter le nonce tant que le hash ne commence pas par la cible.
        # Pour l'instant, le bloc n'est pas miné : on garde son hash tel quel.
        cible = "0" * self.difficulte
        return self.hash

def creer_genese() -> Bloc:
    """Bloc 0, identique sur tous les nœuds (horodatage fixe, pas de minage)."""
    return Bloc(0, [], "0" * 64, difficulte=0, horodatage=0)


# --------------------------------------------------------------------------
# La chaîne
# --------------------------------------------------------------------------

class Blockchain:
    def __init__(self, difficulte: int = DIFFICULTE):
        self.difficulte = difficulte
        self.chaine: list[Bloc] = [creer_genese()]
        self.en_attente: list[Transaction] = []

    @property
    def dernier_bloc(self) -> Bloc:
        return self.chaine[-1]

    # --- Étape 1 : validité du chaînage -----------------------------------
    def chaine_valide(self, chaine: list[Bloc] | None = None) -> tuple[bool, str]:
        chaine = self.chaine if chaine is None else chaine
        genese = creer_genese()
        if chaine[0].hash != genese.hash or chaine[0].calculer_hash() != genese.hash:
            return False, "bloc de genèse différent"
        soldes: dict[str, int] = {}
        for i in range(1, len(chaine)):
            bloc, precedent = chaine[i], chaine[i - 1]
            # À COMPLÉTER (étape 1) : deux vérifications.
            #  a) le hash enregistré du bloc correspond-il à son contenu actuel ?
            #     sinon : return False, f"bloc {i} : contenu modifié (hash incorrect)"
            #  b) le bloc pointe-t-il vers le hash du bloc précédent ?
            #     sinon : return False, f"bloc {i} : lien brisé avec le bloc {i - 1}"

            # --- Étape 2 : preuve de travail ---
            if bloc.difficulte != self.difficulte:
                return False, f"bloc {i} : difficulté {bloc.difficulte} refusée"
            # À COMPLÉTER (étape 2) : le hash commence-t-il par assez de zéros ?
            #     sinon : return False, f"bloc {i} : preuve de travail absente"

            # --- Étape 3 : transactions ---
            ok, raison = self._transactions_valides(bloc.transactions, soldes)
            if not ok:
                return False, f"bloc {i} : {raison}"
        return True, "chaîne valide"

    def _transactions_valides(self, transactions, soldes) -> tuple[bool, str]:
        """Vérifie un bloc et met à jour `soldes` au passage."""
        if not transactions or transactions[0].expediteur != COINBASE:
            return False, "la première transaction doit être la récompense"
        if transactions[0].montant != RECOMPENSE:
            return False, "récompense incorrecte"
        for n, tx in enumerate(transactions):
            if n > 0 and tx.expediteur == COINBASE:
                return False, "une seule récompense par bloc"
            if not tx.signature_valide():
                return False, "signature invalide"
            if tx.montant <= 0:
                return False, "montant invalide"
            if tx.expediteur != COINBASE:
                if soldes.get(tx.expediteur, 0) < tx.montant:
                    return False, "solde insuffisant (double dépense ?)"
                soldes[tx.expediteur] -= tx.montant
            soldes[tx.destinataire] = soldes.get(tx.destinataire, 0) + tx.montant
        return True, ""

    # --- Étape 2 : miner un bloc -------------------------------------------
    def miner_bloc(self, adresse_mineur: str) -> Bloc:
        recompense = Transaction(COINBASE, adresse_mineur, RECOMPENSE)
        bloc = Bloc(len(self.chaine), [recompense] + self.en_attente,
                    self.dernier_bloc.hash, self.difficulte)
        bloc.miner()
        self.chaine.append(bloc)
        self.en_attente = []
        return bloc

    # --- Étape 3 : soldes et transactions en attente -------------------------
    def solde(self, adresse: str, inclure_en_attente: bool = False) -> int:
        # À COMPLÉTER (étape 3) : parcourir toutes les transactions de tous les
        # blocs (et celles en attente si demandé). Ajouter ce que l'adresse a
        # reçu, soustraire ce qu'elle a envoyé.
        raise NotImplementedError("Blockchain.solde() : étape 3")

    def ajouter_transaction(self, tx: Transaction) -> None:
        if tx.expediteur == COINBASE:
            raise ValueError("Personne ne peut créer de récompense à la main")
        if tx.montant <= 0:
            raise ValueError("Le montant doit être positif")
        # À COMPLÉTER (étape 3) : refuser (raise ValueError) une transaction
        #  a) dont la signature est invalide ;
        #  b) dont l'expéditeur n'a pas assez d'argent, en comptant ce qu'il a
        #     déjà dépensé dans les transactions en attente (double dépense !).
        self.en_attente.append(tx)
