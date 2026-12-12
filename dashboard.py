import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import hashlib # Tumeongeza hii kwa ajili ya kusimba nywila

st.set_page_config(page_title="Dashibodi ya Wakala", layout="wide")

# Hii ni function ya kubadilisha nywila kuwa misimbo (Hash)
def simba_nywila(nywila):
    return hashlib.sha256(nywila.encode()).hexdigest()

# Nywila yetu ya siri iliyosimbwa. 
# Hii ni SHA-256 ya neno "1234". Hata mtu aione, hawezi kuijua ni "1234".
NYWILA_ILIYOSIMBWA = "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"

if 'ameingia' not in st.session_state:
    st.session_state.ameingia = False

if not st.session_state.ameingia:
    st.title("🔒 Kuingia kwenye Mfumo wa Wakala")
    
    with st.form("fomu_ya_kuingia"):
        jina = st.text_input("Jina la Mtumiaji (Username)")
        nywila = st.text_input("Nywila (Password)", type="password")
        kitufe = st.form_submit_button("Ingia (Login)")
        
        if kitufe:
            # Tunabadilisha nywila aliyoandika mtumiaji kuwa Hash, kisha tunailinganisha
            nywila_iliyoingizwa = simba_nywila(nywila)
            
            if jina == "admin" and nywila_iliyoingizwa == NYWILA_ILIYOSIMBWA:
                st.session_state.ameingia = True
                st.rerun()
            else:
                st.error("Jina la mtumiaji au nywila si sahihi!")

else:
    # ... (Kuanzia hapa chini ni code yako ya dashibodi ilivyokuwa, usiibadilishe) ...
    if st.sidebar.button("Toka (Logout)"):
        st.session_state.ameingia = False
        st.rerun()

    st.title("🏦 Mfumo wa Usalama wa Wakala wa Kifedha")
    st.markdown("Dashibodi hii inasoma taarifa moja kwa moja kutoka kwenye Database.")

    engine = create_engine("sqlite:///./miamala.db")

    def soma_data():
        try:
            query = "SELECT muda, mtandao, kiasi, aina FROM miamala ORDER BY id DESC"
            df = pd.read_sql_query(query, engine)
            return df
        except Exception as e:
            return pd.DataFrame()

    data = soma_data()

    if not data.empty:
        col1, col2, col3 = st.columns(3)
        jumla_ya_fedha = data["kiasi"].sum()
        idadi_ya_miamala = len(data)
        
        col1.metric("Jumla ya Miamala", idadi_ya_miamala)
        col2.metric("Jumla ya Fedha (TZS)", f"{jumla_ya_fedha:,.2f}")
        
        st.divider()
        st.subheader("Mchanganuo wa Miamala kwa Mtandao")
        muhtasari = data.groupby("mtandao")["kiasi"].sum().reset_index()
        st.bar_chart(muhtasari.set_index("mtandao"))
        
        st.divider()
        st.subheader("Kumbukumbu za Miamala ya Hivi Punde")
        st.dataframe(data, use_container_width=True)
    else:
        st.info("Bado hakuna miamala iliyopokelewa.")