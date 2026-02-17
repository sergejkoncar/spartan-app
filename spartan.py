import streamlit as st
import pandas as pd
import datetime
import os
import plotly.graph_objects as go

# --- KONFIGURACIJA ---
DATOTEKA_PODATAKA = 'spartan_napredak.csv'
POCETAK = datetime.date(2026, 2, 23)
KRAJ = datetime.date(2026, 6, 5)
CILJ_TEZINA = 85.0
POCETNA_TEZINA = 106.6

st.set_page_config(page_title="SPARTAN COMMAND", page_icon="⚔️", layout="wide")

# --- CSS STILOVI (SPARTAN LOOK) ---
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #ffffff; }
    h1, h2, h3 { color: #ff4b4b; text-transform: uppercase; letter-spacing: 2px; }
    .big-stat { font-size: 3rem; font-weight: bold; color: #00ffaa; }
    .stButton>button { background-color: #ff4b4b; color: white; border-radius: 5px; height: 50px; font-weight: bold;}
    .plate-circle {
        display: inline-block; width: 60px; height: 60px; line-height: 60px;
        border-radius: 50%; text-align: center; font-weight: bold; margin: 5px;
        color: white; border: 2px solid white; box-shadow: 0 0 10px rgba(255,255,255,0.2);
    }
</style>
""", unsafe_allow_html=True)

# --- FUNKCIJE ---
def ucitaj_podatke():
    if not os.path.exists(DATOTEKA_PODATAKA):
        df = pd.DataFrame(columns=['Datum', 'Tezina', 'Kalorije', 'Proteini', 'Biljeska'])
        df.loc[0] = [POCETAK, POCETNA_TEZINA, 0, 0, "START"]
        df.to_csv(DATOTEKA_PODATAKA, index=False)
    return pd.read_csv(DATOTEKA_PODATAKA)

def spremi_podatak(datum, tezina, kalorije, proteini, biljeska):
    df = ucitaj_podatke()
    df['Datum'] = pd.to_datetime(df['Datum']).dt.date
    if datum in df['Datum'].values:
        df.loc[df['Datum'] == datum, ['Tezina', 'Kalorije', 'Proteini', 'Biljeska']] = [tezina, kalorije, proteini, biljeska]
    else:
        novi_red = pd.DataFrame({'Datum': [datum], 'Tezina': [tezina], 'Kalorije': [kalorije], 'Proteini': [proteini], 'Biljeska': [biljeska]})
        df = pd.concat([df, novi_red], ignore_index=True)
    df.to_csv(DATOTEKA_PODATAKA, index=False)

def izracunaj_ploce(target_kg, bar_kg=20):
    if target_kg <= bar_kg:
        return {}
    needed = (target_kg - bar_kg) / 2
    plates = [25, 20, 15, 10, 5, 2.5, 1.25]
    result = {}
    for p in plates:
        count = int(needed // p)
        if count > 0:
            result[p] = count
            needed -= count * p
    return result

# --- NAVIGACIJA ---
tabs = st.tabs(["📊 DASHBOARD", "🏋️ TRENING & AI", "⚖️ PLATE CALCULATOR", "📝 DNEVNIK"])

# --- TAB 1: DASHBOARD ---
with tabs[0]:
    st.title("⚔️ SPARTAN PROTOKOL ⚔️")
    df = ucitaj_podatke()
    df['Datum'] = pd.to_datetime(df['Datum'])
    danas = datetime.date.today()
    trenutna = df.iloc[-1]['Tezina']
    
    # Metrike
    c1, c2, c3 = st.columns(3)
    c1.metric("DANA DO CILJA", f"{(KRAJ - danas).days}", delta="-1 dan")
    c2.metric("TRENUTNA TEŽINA", f"{trenutna} kg", delta=f"{trenutna - POCETNA_TEZINA:.1f} kg")
    c3.metric("CILJ", f"{CILJ_TEZINA} kg", delta=f"Još {trenutna - CILJ_TEZINA:.1f} kg")
    
    # Grafikon
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[POCETAK, KRAJ], y=[POCETNA_TEZINA, CILJ_TEZINA], mode='lines', name='Plan', line=dict(color='green', dash='dash')))
    fig.add_trace(go.Scatter(x=df['Datum'], y=df['Tezina'], mode='lines+markers', name='Ti', line=dict(color='red', width=4)))
    fig.update_layout(template="plotly_dark", height=400, margin=dict(l=0,r=0,t=30,b=0))
    st.plotly_chart(fig, use_container_width=True)

# --- TAB 2: TRENING & AI ---
with tabs[1]:
    st.header("🤖 AI TRENER")
    
    dan_idx = danas.weekday()
    program = [
        ("PONEDJELJAK", "PUSH (Prsa/Ramena)", ["Bench Press", "Military Press", "Triceps Ext"]),
        ("UTORAK", "PULL (Leđa/Biceps)", ["Deadlift", "Lat Pulldown", "Biceps Curl"]),
        ("SRIJEDA", "LEGS (Noge)", ["Squat (Čučanj)", "Leg Press", "Iskorak"]),
        ("ČETVRTAK", "CARDIO & CORE", ["Trčanje 45min", "Plank", "Trbušnjaci"]),
        ("PETAK", "UPPER HYPERTROPHY", ["Kosi Bench", "Bočno letenje", "Skullcrusher"]),
        ("SUBOTA", "HIIT SPRINT", ["10x Sprint 30sec", "Hodanje 60sec"]),
        ("NEDJELJA", "ODMOR", ["Hrana", "San", "Netflix"])
    ]
    
    dan, fokus, vjezbe = program[dan_idx]
    
    c_info, c_ai = st.columns([1, 1])
    
    with c_info:
        st.info(f"📅 DANAS JE: **{dan}**")
        st.warning(f"🎯 FOKUS: **{fokus}**")
        st.write("📋 **VJEŽBE:**")
        for v in vjezbe:
            st.write(f"- {v}")
            
    with c_ai:
        st.success("🤖 **AI SAVJET:**")
        # Jednostavna AI logika temeljena na danu
        if "Noge" in fokus:
            st.write("Danas je dan za noge. Ako si prošli tjedan radio čučanj s 80kg, AI predlaže **82.5kg** za 5 ponavljanja. Ne preskači noge!")
        elif "PUSH" in fokus:
             st.write("Za Bench Press: Fokusiraj se na negativni dio pokreta (spuštaj šipku 3 sekunde). To gradi mišiće brže.")
        elif "Cardio" in fokus:
             st.write("Cilj: Drži puls iznad 140 bpm. To je zona topljenja masti.")
        else:
             st.write("Odmori dobro. Mišići rastu dok spavaš, ne dok treniraš.")

# --- TAB 3: PLATE CALCULATOR (NOVO!) ---
with tabs[2]:
    st.header("⚖️ KALKULATOR TEGOVA")
    st.write("Ne razbijaj glavu matematikom. Unesi koliko želiš dići.")
    
    col_in, col_out = st.columns([1, 2])
    with col_in:
        target = st.number_input("CILJANA TEŽINA (kg)", min_value=20, value=60, step=5)
        bar = st.number_input("Težina šipke (kg)", value=20)
    
    with col_out:
        res = izracunaj_ploce(target, bar)
        if not res and target > bar:
             st.warning("Nemaš odgovarajuće ploče za ovu kilažu.")
        elif target <= bar:
             st.info("Samo prazna šipka!")
        else:
            st.subheader(f"NA SVAKU STRANU STAVI:")
            
            # Prikaz ploča bojama
            colors = {25: '#d60000', 20: '#0026e6', 15: '#e6bf00', 10: '#008000', 5: '#ffffff', 2.5: '#000000', 1.25: '#808080'}
            
            cols = st.columns(len(res))
            for i, (k, v) in enumerate(res.items()):
                color = colors.get(k, '#555')
                # HTML Hack za krugove
                st.markdown(f"""
                <div style="display:flex; align-items:center; margin-bottom:10px;">
                    <div style="background-color:{color}; width:50px; height:50px; border-radius:50%; 
                    display:flex; justify-content:center; align-items:center; font-weight:bold; color:{'black' if k==5 else 'white'}; border: 2px solid #ccc;">
                    {k}
                    </div>
                    <div style="margin-left:10px; font-size:20px;">x {v} kom</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"**Ukupno ploča:** {sum(res.values()) * 2} komada")

# --- TAB 4: DNEVNIK ---
with tabs[3]:
    st.header("📝 DNEVNI UNOS")
    with st.form("unos"):
        c1, c2, c3 = st.columns(3)
        t = c1.number_input("Težina (kg)", min_value=70.0, max_value=120.0, value=float(trenutna), step=0.1)
        k = c2.number_input("Kalorije", value=1900)
        p = c3.number_input("Proteini (g)", value=200)
        b = st.text_input("Bilješka")
        if st.form_submit_button("SPREMI"):
            spremi_podatak(danas, t, k, p, b)
            st.success("Spremljeno!")
            st.rerun()

    st.dataframe(df.sort_values(by='Datum', ascending=False), use_container_width=True)
