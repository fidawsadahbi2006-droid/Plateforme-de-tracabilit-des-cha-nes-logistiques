import csv, os, requests

API = "http://127.0.0.1:8000"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def get(chemin):
    r = requests.get(API + chemin, timeout=10)
    r.raise_for_status()
    return r.json()


# --- Tous les composants ---
rappels = []
for c in get("/composants"):
    d = get(f"/rappel/{c['id']}")
    rappels.append({"cible": f"{c['id']} - {c['nom']}", "composants": 1,
                    "produits": d["nb_produits"], "lots": d["nb_lots"],
                    "voitures": d["voitures_a_rappeler"]})
utiles = sorted([r for r in rappels if r["lots"] > 0], key=lambda r: r["voitures"])
print(f"{len(rappels) - len(utiles)} composant(s) sans aucun lot touché (ignorés)")

# --- Tous les fournisseurs ---
fournisseurs = []
for i in range(1, 31):
    fid = f"F{i:02d}"
    d = get(f"/fournisseur/{fid}/impact")
    fournisseurs.append({"cible": f"{fid} - {d['fournisseur']}", "composants": d["composants"],
                         "produits": d["produits"], "lots": d["lots"],
                         "voitures": d["voitures_a_rappeler"]})
fournisseurs.sort(key=lambda r: r["voitures"])

cas = [
    ("1 - Plus gros rappel (composant)", utiles[-1]),
    ("2 - Plus petit rappel (composant)", utiles[0]),
    ("3 - Rappel moyen (composant)", utiles[len(utiles) // 2]),
    ("4 - Fournisseur le plus impactant", fournisseurs[-1]),
    ("5 - Fournisseur le moins impactant", fournisseurs[0]),
]

print()
for nom, r in cas:
    print(f"Simulation {nom}")
    print(f"   Cible      : {r['cible']}")
    print(f"   Composants : {r['composants']} | Produits : {r['produits']} | "
          f"Lots : {r['lots']} | Voitures : {r['voitures']}\n")

with open(os.path.join(DATA, "simulations.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["simulation", "cible", "composants", "produits", "lots", "voitures"])
    for nom, r in cas:
        w.writerow([nom, r["cible"], r["composants"], r["produits"], r["lots"], r["voitures"]])
print("Résultats enregistrés dans data/simulations.csv")
