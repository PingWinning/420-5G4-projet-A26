"""
Étape 2 : mesure le coût du minage selon la difficulté (fourni : rien à modifier).
    python mesurer_minage.py
"""

import statistics
import time

from blockchain import Bloc

ESSAIS = 5

print(f"{'difficulté':>10} {'nonce moyen':>12} {'temps moyen':>12}")
for difficulte in range(1, 6):
    nonces, temps = [], []
    for essai in range(ESSAIS):
        bloc = Bloc(1, [], "0" * 64, difficulte=difficulte, horodatage=essai)
        debut = time.perf_counter()
        bloc.miner()
        temps.append(time.perf_counter() - debut)
        nonces.append(bloc.nonce)
    print(f"{difficulte:>10} {statistics.mean(nonces):>12.0f} {statistics.mean(temps):>11.3f}s")
