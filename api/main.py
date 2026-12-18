import os
from fastapi import FastAPI, HTTPException
from neo4j import GraphDatabase
from pydantic import BaseModel, Field

app = FastAPI(title="API de traçabilité")

driver = GraphDatabase.driver(
    "bolt://127.0.0.1:7687",
    auth=("neo4j", os.environ["NEO4J_PASSWORD"]),
)


def requete(cypher, **params):
    with driver.session(database="neo4j") as s:
        return [r.data() for r in s.run(cypher, **params)]


@app.get("/")
def accueil():
    return {"message": "API de traçabilité en ligne"}


@app.get("/composants")
def liste_composants():
    return requete(
        "MATCH (c:Composant) RETURN c.id AS id, c.nom AS nom, c.type AS type ORDER BY id"
    )


@app.get("/rappel/{composant_id}")
def rappel(composant_id: str):
    existe = requete(
        "MATCH (c:Composant {id:$id}) RETURN c.nom AS nom", id=composant_id
    )
    if not existe:
        raise HTTPException(status_code=404, detail="Composant introuvable")
    lots = requete(
        """MATCH (c:Composant {id:$id})-[:ENTRE_DANS]->(p:Produit)-[:FABRIQUE_DANS]->(l:Lot)
           RETURN p.id AS produit_id, p.nom AS produit, l.id AS lot,
                  l.date_de_fabrication AS date, l.quantite AS quantite
           ORDER BY produit, lot""",
        id=composant_id,
    )
    return {
        "composant": {"id": composant_id, "nom": existe[0]["nom"]},
        "nb_produits": len({l["produit_id"] for l in lots}),
        "nb_lots": len(lots),
        "voitures_a_rappeler": sum(l["quantite"] for l in lots),
        "lots": lots,
    }


@app.get("/fournisseur/{fournisseur_id}/impact")
def impact_fournisseur(fournisseur_id: str):
    res = requete(
        """MATCH (f:Fournisseur {id:$id})-[:FOURNIT]->(c:Composant)
                 -[:ENTRE_DANS]->(p:Produit)-[:FABRIQUE_DANS]->(l:Lot)
           RETURN f.nom AS fournisseur,
                  count(DISTINCT c) AS composants,
                  count(DISTINCT p) AS produits,
                  count(DISTINCT l) AS lots,
                  sum(l.quantite) AS voitures_a_rappeler""",
        id=fournisseur_id,
    )
    if not res or res[0]["fournisseur"] is None:
        raise HTTPException(status_code=404, detail="Fournisseur introuvable ou sans impact")
    return res[0]


# ---------- CRUD sur les composants ----------


class ComposantIn(BaseModel):
    id: str = Field(pattern=r"^C\d{3}$")
    nom: str = Field(min_length=2, max_length=100)
    type: str = Field(min_length=2, max_length=50)


class ComposantMaj(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    type: str = Field(min_length=2, max_length=50)


@app.post("/composants", status_code=201)
def creer_composant(c: ComposantIn):
    if requete("MATCH (x:Composant {id:$id}) RETURN x.id AS id", id=c.id):
        raise HTTPException(status_code=409, detail="Ce composant existe déjà")
    requete(
        "CREATE (:Composant {id:$id, nom:$nom, type:$type})",
        id=c.id, nom=c.nom, type=c.type,
    )
    return {"message": "Composant créé", "id": c.id}


@app.put("/composants/{composant_id}")
def modifier_composant(composant_id: str, c: ComposantMaj):
    if not requete("MATCH (x:Composant {id:$id}) RETURN x.id AS id", id=composant_id):
        raise HTTPException(status_code=404, detail="Composant introuvable")
    requete(
        "MATCH (x:Composant {id:$id}) SET x.nom = $nom, x.type = $type",
        id=composant_id, nom=c.nom, type=c.type,
    )
    return {"message": "Composant modifié", "id": composant_id}


@app.delete("/composants/{composant_id}")
def supprimer_composant(composant_id: str):
    if not requete("MATCH (x:Composant {id:$id}) RETURN x.id AS id", id=composant_id):
        raise HTTPException(status_code=404, detail="Composant introuvable")
    requete("MATCH (x:Composant {id:$id}) DETACH DELETE x", id=composant_id)
    return {"message": "Composant supprimé", "id": composant_id}