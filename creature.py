# creature.py
# Ce fichier décrit une créature : ses caractéristiques et ses actions de base.

# "random" permet de tirer des nombres au hasard
import random


class Creature:
    """Une créature qui vit dans le monde."""

    def __init__(self, x, y):
        # Position sur la carte
        self.x = x
        self.y = y

        # Caractéristiques (avec des valeurs par défaut pour ne pas tricher)
        self.vitesse = 1.0        # distance parcourue par jour
        self.energie = 100.0      # énergie actuelle (0 = mort)
        self.energie_max = 100.0  # réserve maximum
        self.esperance_vie = 15   # nombre de jours maximum
        self.taille = 1.0
        self.age = 0              # jours vécus depuis la naissance
        self.dernier_jour_reproduction = -2  # -2 pour pouvoir se reproduire dès le jour 1
        
        # La créature est vivante à sa création
        self.vivant = True

    def vieillir(self):
        """Fait vieillir la créature d'un jour."""
        self.age = self.age + 1
        if self.age >= self.esperance_vie:
            self.vivant = False  # la créature meurt de vieillesse

    def perdre_energie(self, montant):
        """Fait perdre de l'énergie à la créature."""
        self.energie = self.energie - montant
        if self.energie <= 0:
            self.vivant = False  # la créature meurt de faim

    def manger(self, energie_nourriture):
        """La créature mange et récupère de l'énergie."""
        self.energie = min(self.energie + energie_nourriture, self.energie_max)

    def bouger(self):
        """La créature se déplace un peu au hasard et perd de l'énergie."""
        pas_x = random.uniform(-self.vitesse, self.vitesse)
        pas_y = random.uniform(-self.vitesse, self.vitesse)
        self.x = self.x + pas_x
        self.y = self.y + pas_y
        # Se déplacer coûte de l'énergie : plus vite = plus cher
        self.perdre_energie(0.5 * self.vitesse)
    def se_diriger_vers(self, cible_x, cible_y):
        """La créature avance vers un point précis (par exemple de la nourriture)."""
        # On calcule la distance jusqu'à la cible
        distance_x = cible_x - self.x
        distance_y = cible_y - self.y
        distance = (distance_x ** 2 + distance_y ** 2) ** 0.5

        if distance > 0:
            # On avance vers la cible, mais on parcourt au maximum "vitesse"
            pas_x = distance_x / distance * self.vitesse
            pas_y = distance_y / distance * self.vitesse
            self.x = self.x + pas_x
            self.y = self.y + pas_y
    def peut_se_reproduire(self, jour_actuel):
        """Renvoie True si la créature a le droit de se reproduire maintenant."""
        assez_energie = self.energie >= 50                       # il faut être en forme
        repos_ok = (jour_actuel - self.dernier_jour_reproduction) >= 2  # 2 jours de repos
        return self.vivant and assez_energie and repos_ok

        # Se déplacer coûte toujours de l'énergie
        self.perdre_energie(1.0 * self.vitesse)
