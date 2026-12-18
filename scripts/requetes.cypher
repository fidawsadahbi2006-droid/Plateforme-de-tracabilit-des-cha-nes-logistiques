// R1 : produits impactés par le composant défectueux C001
MATCH (c:Composant {id: 'C001'})-[:ENTRE_DANS]->(p:Produit)
RETURN p.id, p.nom, p.modele

// R2 : lots à rappeler (parcours sur 2 niveaux)
MATCH (c:Composant {id: 'C001'})-[:ENTRE_DANS]->(p:Produit)-[:FABRIQUE_DANS]->(l:Lot)
RETURN p.nom, l.id, l.date_de_fabrication, l.quantite

// R3 : le fournisseur de C001 et tous les produits touchés par ce fournisseur
MATCH (f:Fournisseur)-[:FOURNIT]->(:Composant {id: 'C001'})
MATCH (f)-[:FOURNIT]->(:Composant)-[:ENTRE_DANS]->(p:Produit)
RETURN f.nom AS fournisseur, f.pays, collect(DISTINCT p.nom) AS produits_touches

// R4 : classement des fournisseurs par quantité de produits livrés (agrégation)
MATCH (f:Fournisseur)-[:FOURNIT]->(:Composant)-[:ENTRE_DANS]->(:Produit)-[:FABRIQUE_DANS]->(l:Lot)
RETURN f.nom, f.pays, sum(l.quantite) AS unites_concernees
ORDER BY unites_concernees DESC LIMIT 10

// R5 : chemin le plus court entre le fournisseur de C001 et un lot à rappeler
MATCH (:Composant {id: 'C001'})-[:ENTRE_DANS]->(:Produit)-[:FABRIQUE_DANS]->(l:Lot)
WITH l LIMIT 1
MATCH (f:Fournisseur)-[:FOURNIT]->(:Composant {id: 'C001'})
MATCH path = shortestPath((f)-[*]-(l))
RETURN path