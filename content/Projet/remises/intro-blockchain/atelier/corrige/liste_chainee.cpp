// Étape 0 : la liste chaînée classique (CORRIGÉ)
//
// Compilation et exécution :
//   g++ -std=c++17 -o liste_chainee liste_chainee.cpp && ./liste_chainee

#include <iostream>
#include <string>

using namespace std;

struct Noeud {
    string donnee;       // une transaction, ex. "Alice paie 5 à Bob"
    Noeud* suivant;      // l'ADRESSE du nœud suivant en mémoire
};

// Ajoute un nouveau nœud à la fin de la liste.
void ajouter(Noeud*& tete, const string& donnee) {
    Noeud* nouveau = new Noeud{donnee, nullptr};
    if (tete == nullptr) {
        tete = nouveau;
    } else {
        Noeud* courant = tete;
        while (courant->suivant != nullptr) {
            courant = courant->suivant;
        }
        courant->suivant = nouveau;
    }
}

// Affiche chaque nœud : son adresse, sa donnée et l'adresse du suivant.
void afficher(const Noeud* tete) {
    int numero = 0;
    for (const Noeud* courant = tete; courant != nullptr; courant = courant->suivant) {
        cout << "  Nœud " << numero++ << " (adresse " << courant << ") : "
             << courant->donnee << "  ->  suivant : " << courant->suivant << "\n";
    }
}

// Libère la mémoire de tous les nœuds.
void liberer(Noeud* tete) {
    while (tete != nullptr) {
        Noeud* suivant = tete->suivant;
        delete tete;
        tete = suivant;
    }
}

int main() {
    Noeud* registre = nullptr;
    ajouter(registre, "Alice paie 5 à Bob");
    ajouter(registre, "Bob paie 2 à Carl");
    ajouter(registre, "Carl paie 1 à Alice");

    if (registre == nullptr) {
        cout << "La liste est vide : complétez d'abord la fonction ajouter().\n";
        return 1;
    }

    cout << "Registre initial :\n";
    afficher(registre);

    // Un tricheur modifie la première transaction.
    registre->donnee = "Alice paie 500 à Bob";

    cout << "\nAprès la modification :\n";
    afficher(registre);

    cout << "\nLes adresses n'ont pas changé : rien dans la liste ne signale la modification.\n";

    liberer(registre);
    return 0;
}
