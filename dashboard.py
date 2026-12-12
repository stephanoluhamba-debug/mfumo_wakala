import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Dashibodi ya Wakala", layout="wide")

# Link za Render zako
BACKEND_URL = "https://mfumo-wakala.onrender.com"
API_KEY = "Mfumo_Wakala_Siri_2024"

if 'mtumiaji' not in st.session_state:
    st.session_state.mtumiaji = None

# ================= UKURASA WA KUINGIA =================
if st.session_state.mtumiaji is None:
    st.title("🔒 Kuingia kwenye Mfumo wa Wakala")
    with st.form("fomu_ya_kuingia"):
        jina = st.text_input("Jina la Mtumiaji")
        nywila = st.text_input("Nywila", type="password")
        kitufe = st.form_submit_button("Ingia")
        
        if kitufe:
            try:
                response = requests.post(f"{BACKEND_URL}/ingia", json={"jina": jina, "nywila": nywila, "wadhifa": ""})
                if response.status_code == 200:
                    st.session_state.mtumiaji = response.json()
                    st.rerun()
                else:
                    st.error(response.json().get("detail", "Jina au nywila si sahihi!"))
            except Exception as e:
                st.error("Mfumo unawaka, tafadhali subiri sekunde 50 kisha ujaribu tena.")

# ================= MFUMO UKIWA UMEINGIA =================
else:
    mtumiaji = st.session_state.mtumiaji
    st.sidebar.title(f"Karibu, {mtumiaji['jina'].capitalize()}")
    st.sidebar.write(f"Wadhifa: **{mtumiaji['wadhifa'].capitalize()}**")
    
    if st.sidebar.button("Toka (Logout)"):
        st.session_state.mtumiaji = None
        st.rerun()
    
    # Menu ya Admin tu
    ukurasa = "Dashibodi"
    if mtumiaji['wadhifa'] == 'admin':
        ukurasa = st.sidebar.radio("Menyu", ["Dashibodi", "Usimamizi wa Wafanyakazi"])

    # ---------- UKURASA WA DASHIBODI ----------
    if ukurasa == "Dashibodi":
        st.title("🏦 Mfumo wa Usalama wa Wakala wa Kifedha")
        
        def soma_data():
            try:
                response = requests.get(f"{BACKEND_URL}/miamala", timeout=60)
                if response.status_code == 200:
                    return pd.DataFrame(response.json())
                return pd.DataFrame()
            except:
                return pd.DataFrame()

        data = soma_data()

        if not data.empty:
            col1, col2 = st.columns(2)
            col1.metric("Jumla ya Miamala", len(data))
            col2.metric("Jumla ya Fedha (TZS)", f"{data['kiasi'].sum():,.2f}")
            
            st.divider()
            st.subheader("Mchanganuo wa Miamala kwa Mtandao")
            muhtasari = data.groupby("mtandao")["kiasi"].sum().reset_index()
            st.bar_chart(muhtasari.set_index("mtandao"))
            
            st.divider()
            st.subheader("Kumbukumbu za Miamala")
            st.dataframe(data, use_container_width=True)
        else:
            st.info("Bado hakuna miamala au mfumo unawaka (subiri sekunde 50).")

    # ---------- UKURASA WA USIMAMIZI WA WAFANYAKAZI (Admin Tu) ----------
    elif ukurasa == "Usimamizi wa Wafanyakazi":
        st.title("👥 Usimamizi wa Wafanyakazi")
        st.write("Hapa unaweza kuongeza wafanyakazi wapya watakaoweza kuingia kwenye mfumo.")
        
        with st.form("fomu_ya_mfanyakazi"):
            jina_mpya = st.text_input("Jina la Mtumiaji (Username) la Mfanyakazi")
            nywila_mpya = st.text_input("Nywila (Password)", type="password")
            wadhifa_mpya = st.selectbox("Wadhifa", ["mfanyakazi", "admin"])
            kitufe_ongeza = st.form_submit_button("Ongeza Mfanyakazi")
            
            if kitufe_ongeza:
                if jina_mpya and nywila_mpya:
                    headers = {"x-api-key": API_KEY}
                    data_mpya = {"jina": jina_mpya, "nywila": nywila_mpya, "wadhifa": wadhifa_mpya}
                    try:
                        res = requests.post(f"{BACKEND_URL}/ongeza-mtumiaji", json=data_mpya, headers=headers)
                        if res.status_code == 200:
                            st.success(f"Mfanyakazi '{jina_mpya}' ameongezwa kikamilifu!")
                        else:
                            st.error(res.json().get("detail", "Kuna kosa limetokea."))
                    except:
                        st.error("Imeshindwa kuunganisha na mfumo mtandaoni.")
                else:
                    st.warning("Tafadhali jaza jina na nywila.")