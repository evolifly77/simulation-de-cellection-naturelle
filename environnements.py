# environnements.py
# Ce fichier décrit les environnements du monde et leurs effets.

# Chaque environnement modifie :
#   "nourriture"     : la quantité de nourriture qui pousse (multiplicateur)
#   "cout_nuit"      : l'énergie perdue à chaque étape de la nuit
#   "facteur_vitesse": la vitesse de déplacement des créatures (1.0 = normale)

ENVIRONNEMENTS = {
    "Plaine": {
        "emoji": "🌾",
        "description": "Équilibré : la vie est douce.",
        "nourriture": 1.0,
        "cout_nuit": 0.05,
        "facteur_vitesse": 1.0,
    },
    "Désert": {
        "emoji": "🏜️",
        "description": "Nourriture rare : seuls les plus économes survivent.",
        "nourriture": 0.5,
        "cout_nuit": 0.1,
        "facteur_vitesse": 1.0,
    },
    "Forêt": {
        "emoji": "🌳",
        "description": "Nourriture abondante : attention à la surpopulation !",
        "nourriture": 2.0,
        "cout_nuit": 0.05,
        "facteur_vitesse": 1.0,
    },
    "Zone froide": {
        "emoji": "❄️",
        "description": "Les nuits glacées coûtent cher, et tout va plus lentement.",
        "nourriture": 0.75,
        "cout_nuit": 0.2,
        "facteur_vitesse": 0.8,
    },
    "Île": {
        "emoji": "🏝️",
        "description": "Ressources limitées et déplacements ralentis.",
        "nourriture": 0.6,
        "cout_nuit": 0.05,
        "facteur_vitesse": 0.9,
    },
}
