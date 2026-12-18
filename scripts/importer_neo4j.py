import csv, os, getpass
from neo4j import GraphDatabase

URI = "bolt://127.0.0.1:7687"
USER = "neo4j"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def lire(nom_fichier):
    with open(os.path.join(DATA, nom_fichier), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


fournisseurs = lire("fournisseurs.csv")
composants = lire("composants.csv")
produits = lire("produits.csv")
lots = lire("lots.csv")
liens = lire("produit_composant.csv")
for l in lots:
    l["quantite"] = int(l["quantite"])

mdp = getpass.getpass("Mot de passe Neo4j (rien ne s'affiche quand tu tapes) : ")
driver = GraphDatabase.driver(URI, auth=(USER, mdp))
driver.verify_connectivity()
print("Connexion à Neo4j réussie.")

with driver.session(database="neo4j") as s:
    # 1. On efface la maquette
    s.run("MATCH (n) DETACH DELETE n")

    # 2. Règles d'unicité sur les id
    for label in ["Fournisseur", "Composant", "Produit", "Lot"]:
        s.run(f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS "
              f"FOR (n:{label}) REQUIRE n.id IS UNIQUE")

    # 3. Nœuds et relations
    s.run("""UNWIND $rows AS r
             MERGE (f:Fournisseur {id: r.id})
             SET f.nom = r.nom, f.pays = r.pays""", rows=fournisseurs)

    s.run("""UNWIND $rows AS r
             MERGE (c:Composant {id: r.id})
             SET c.nom = r.nom, c.type = r.type
             WITH c, r
             MATCH (f:Fournisseur {id: r.fournisseur_id})
             MERGE (f)-[:FOURNIT]->(c)""", rows=composants)

    s.run("""UNWIND $rows AS r
             MERGE (p:Produit {id: r.id})
             SET p.nom = r.nom, p.modele = r.modele""", rows=produits)

    s.run("""UNWIND $rows AS r
             MATCH (c:Composant {id: r.composant_id})
             MATCH (p:Produit {id: r.produit_id})
             MERGE (c)-[:ENTRE_DANS]->(p)""", rows=liens)

    s.run("""UNWIND $rows AS r
             MERGE (l:Lot {id: r.id})
             SET l.date_de_fabrication = r.date_de_fabrication, l.quantite = r.quantite
             WITH l, r
             MATCH (p:Produit {id: r.produit_id})
             MERGE (p)-[:FABRIQUE_DANS]->(l)""", rows=lots)

    # 4. Vérification
    print("\nNœuds :")
    for r in s.run("MATCH (n) RETURN labels(n)[0] AS type, count(*) AS total ORDER BY type"):
        print(f"  {r['type']}: {r['total']}")
    print("Relations :")
    for r in s.run("MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS total ORDER BY relation"):
        print(f"  {r['relation']}: {r['total']}")

driver.close()
