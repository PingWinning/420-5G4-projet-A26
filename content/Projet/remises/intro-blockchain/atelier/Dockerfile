# Environnement de l'atelier « Introduction à la blockchain »
# Python 3.12 pour les étapes 1 à 3, g++ pour l'étape 0 (C++).
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        g++ \
        git \
    && rm -rf /var/lib/apt/lists/*

# ecdsa : signatures sur la courbe secp256k1 (la même que Bitcoin)
RUN pip install --no-cache-dir "ecdsa==0.19.*"

WORKDIR /workspace
CMD ["bash"]
