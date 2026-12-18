import csv, os, random

random.seed(42)  # même résultat à chaque exécution
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")

# ---------- Fournisseurs (30) ----------
noms_fournisseurs = [
    "Atlas Industries", "Casa Composants", "Nord Mécanique", "Ibérica Auto",
    "Sahara Énergie", "Lumière Tech", "Confort Auto", "Précision Maroc",
    "Tanger Plastiques", "Rhône Transmission", "Kénitra Métal", "Maghreb Pneus",
    "Fès Cuirs", "Rabat Électronique", "Agadir Polymères", "Oujda Câblage",
    "Meknès Joints", "Lyon Alternateurs", "Turin Mécanique", "Porto Suspensions",
    "Lille Échappements", "Munich Capteurs", "Séville Peintures", "Marseille Visserie",
    "Valence Optique", "Nantes Verrerie", "Madrid Climatisation", "Stuttgart Direction",
    "Milan Roulements", "Grenoble Embrayages",
]
pays_liste = ["Maroc", "France", "Espagne", "Allemagne", "Italie", "Portugal"]
fournisseurs = [
    {"id": f"F{i+1:02d}", "nom": n, "pays": random.choice(pays_liste)}
    for i, n in enumerate(noms_fournisseurs)
]

# ---------- Composants (100) ----------
types = {"Roue": "R", "Vitre": "V", "Moteur": "M", "Frein": "FR", "Batterie": "BAT",
         "Phare": "PH", "Siège": "S", "Volant": "VO", "Pare-chocs": "PC",
         "Boîte de vitesses": "BV"}
composants = []
k = 0
for t, pref in types.items():
    for j in range(1, 11):
        k += 1
        composants.append({
            "id": f"C{k:03d}",
            "nom": f"{t} {pref}-{j:02d}",
            "type": t.lower(),
            "fournisseur_id": fournisseurs[(k - 1) % 30]["id"],
        })

# ---------- Produits (50) et liens produit-composant ----------
gammes = ["Citadine", "Berline", "SUV", "Break", "Camion",
          "Utilitaire", "Coupé", "Monospace", "Pick-up", "Cabriolet"]
versions = ["Essence", "Diesel", "Hybride", "Électrique", "Sport"]
produits, liens = [], []
n = 0
for g in gammes:
    for v in versions:
        n += 1
        pid = f"P{n:02d}"
        produits.append({"id": pid, "nom": f"{g} {v}", "modele": g})
        for t in types:
            choix = random.choice([c for c in composants if c["type"] == t.lower()])
            liens.append({"produit_id": pid, "composant_id": choix["id"]})

# ---------- Lots (3 par produit = 150) ----------
lots = []
m = 0
for p in produits:
    for _ in range(3):
        m += 1
        lots.append({
            "id": f"L{m:03d}",
            "date_de_fabrication": f"2026-{random.randint(1, 11):02d}-{random.randint(1, 28):02d}",
            "quantite": random.randint(100, 1000),
            "produit_id": p["id"],
        })

# ---------- Écriture des CSV ----------
def ecrire(nom_fichier, lignes):
    chemin = os.path.join(DATA, nom_fichier)
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
        w.writeheader()
        w.writerows(lignes)
    print(f"{nom_fichier}: {len(lignes)} lignes")

ecrire("fournisseurs.csv", fournisseurs)
ecrire("composants.csv", composants)
ecrire("produits.csv", produits)
ecrire("lots.csv", lots)
ecrire("produit_composant.csv", liens)
