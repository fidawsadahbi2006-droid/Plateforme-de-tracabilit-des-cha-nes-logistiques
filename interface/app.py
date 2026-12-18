import requests
import pandas as pd
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Traçabilité des chaînes logistiques", layout="wide")
st.title("Plateforme de traçabilité automobile")
st.caption("Choisissez un composant défectueux : la plateforme identifie les produits et lots à rappeler.")


@st.cache_data(ttl=60)
def appeler(chemin):
    r = requests.get(API + chemin, timeout=10)
    r.raise_for_status()
    return r.json()


try:
    composants = appeler("/composants")
except Exception:
    st.error("Impossible de joindre l'API. Vérifie que uvicorn tourne dans l'autre terminal.")
    st.stop()

onglet1, onglet2 = st.tabs(["Rappel par composant", "Impact d'un fournisseur"])

# ---------- Onglet 1 : rappel par composant ----------
with onglet1:
    options = {f'{c["id"]} - {c["nom"]}': c["id"] for c in composants}
    choix = st.selectbox("Composant défectueux", list(options.keys()))
    data = appeler(f"/rappel/{options[choix]}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Produits touchés", data["nb_produits"])
    c2.metric("Lots à rappeler", data["nb_lots"])
    c3.metric("Voitures à rappeler", data["voitures_a_rappeler"])

    gauche, droite = st.columns([1, 1])
    with gauche:
        st.subheader("Lots à rappeler")
        st.dataframe(pd.DataFrame(data["lots"]).drop(columns=["produit_id"]),
                     use_container_width=True, hide_index=True)

    with droite:
        st.subheader("Chemin de propagation du défaut")
        cid, cnom = data["composant"]["id"], data["composant"]["nom"]
        dot = ('digraph { rankdir=LR; node [shape=box, style=filled, fontname="Helvetica"]; '
               f'"{cid}" [label="{cnom}", fillcolor="#E24B4A", fontcolor=white]; ')
        vus = set()
        for l in data["lots"]:
            if l["produit_id"] not in vus:
                vus.add(l["produit_id"])
                dot += (f'"{l["produit_id"]}" [label="{l["produit"]}", fillcolor="#F7C1C1"]; '
                        f'"{cid}" -> "{l["produit_id"]}"; ')
            dot += (f'"{l["lot"]}" [label="{l["lot"]}\\n{l["quantite"]} voitures", fillcolor="#D3D1C7"]; '
                    f'"{l["produit_id"]}" -> "{l["lot"]}"; ')
        dot += "}"
        st.graphviz_chart(dot, use_container_width=True)

# ---------- Onglet 2 : impact d'un fournisseur ----------
with onglet2:
    fournisseur = st.selectbox("Fournisseur", [f"F{i:02d}" for i in range(1, 31)])
    res = appeler(f"/fournisseur/{fournisseur}/impact")
    st.subheader(res["fournisseur"])
    a, b, c, d = st.columns(4)
    a.metric("Composants", res["composants"])
    b.metric("Produits", res["produits"])
    c.metric("Lots", res["lots"])
    d.metric("Voitures", res["voitures_a_rappeler"])
