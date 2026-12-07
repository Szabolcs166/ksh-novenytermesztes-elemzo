
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Növénytermesztési elemző",
    page_icon="🌾",
    layout="wide"
)

@st.cache_data
def adatok_betoltese():
    return pd.read_csv("feldolgozott_adatok.csv")

df = adatok_betoltese()

st.title("🌾 Magyarország szántóföldi növénytermesztése")
st.caption("KSH-adatok elemzése | 1990–2026")

st.sidebar.header("Elemzési beállítások")

novenyek = sorted(df["Növény"].unique())

kivalasztott_novenyek = st.sidebar.multiselect(
    "Válassz növényeket:",
    novenyek,
    default=["Búza", "Kukorica", "Napraforgómag"]
)

ev_min = int(df["Év"].min())
ev_max = int(df["Év"].max())

idoszak = st.sidebar.slider(
    "Vizsgált időszak:",
    ev_min,
    ev_max,
    (ev_min, ev_max)
)

szurt = df[
    (df["Növény"].isin(kivalasztott_novenyek)) &
    (df["Év"].between(idoszak[0], idoszak[1]))
].dropna(subset=["Betakarított_terület_ezer_ha"])

st.subheader("Áttekintés")

col1, col2, col3 = st.columns(3)

col1.metric("Kiválasztott növények", len(kivalasztott_novenyek))
col2.metric("Érvényes adatrekordok", len(szurt))
col3.metric("Vizsgált időszak", f"{idoszak[0]}–{idoszak[1]}")

if len(kivalasztott_novenyek) > 0 and not szurt.empty:

    st.subheader("Betakarított terület időbeli változása")

    abra = px.line(
        szurt,
        x="Év",
        y="Betakarított_terület_ezer_ha",
        color="Növény",
        markers=True,
        labels={
            "Év": "Év",
            "Betakarított_terület_ezer_ha": "Betakarított terület (ezer ha)",
            "Növény": "Növény"
        }
    )

    st.plotly_chart(abra, use_container_width=True)

    st.subheader("Statisztikai összesítés")

    stat = szurt.groupby("Növény")[
        "Betakarított_terület_ezer_ha"
    ].agg(["count", "mean", "min", "max"]).round(1)

    stat.columns = [
        "Adatpontok száma",
        "Átlag",
        "Minimum",
        "Maximum"
    ]

    st.dataframe(stat, use_container_width=True)

    st.subheader("Részletes adatállomány")
    st.dataframe(szurt, use_container_width=True)

else:
    st.warning("Válassz legalább egy növényt a megjelenítéshez.")

st.divider()
st.caption("Adatforrás: Központi Statisztikai Hivatal (KSH).")
