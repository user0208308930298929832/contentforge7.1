
import streamlit as st
import pandas as pd
from datetime import datetime, date, time, timedelta
from pathlib import Path
import uuid, io, base64

st.set_page_config(page_title="ContentForge 7.2 • Apple Edition", page_icon="🍏", layout="wide")
st.markdown(Path("assets/theme.css").read_text(), unsafe_allow_html=True)

def init_state():
    if "brand" not in st.session_state:
        st.session_state.brand = {"name":"Print Nest","niche":"moda sustentável","tone":"profissional"}
    if "plan" not in st.session_state:
        st.session_state.plan = "Starter"
    if "credits" not in st.session_state:
        st.session_state.credits = {"text":100, "image":10}
    if "posts" not in st.session_state:
        st.session_state.posts = []
    if "events" not in st.session_state:
        st.session_state.events = []

init_state()

def use_credit(kind:str, n:int=1)->bool:
    left = st.session_state.credits.get(kind,0)
    if left < n: return False
    st.session_state.credits[kind] = left - n
    return True

def reset_credits():
    plan = st.session_state.plan
    if plan == "Starter": st.session_state.credits = {"text":100, "image":5}
    elif plan == "Pro":  st.session_state.credits = {"text":300, "image":20}
    else:                st.session_state.credits = {"text":1000,"image":60}

def kpi_score(copy:str, niche:str, tone:str, n_tags:int)->dict:
    base = 6.8 + min(2.0, len(copy)/240)
    virality = max(5.0, min(10.0, base + (n_tags*0.2)))
    brand_fit = 8.8 if tone in ("premium","profissional") else 8.2
    total = round(virality*0.6 + brand_fit*0.4,2)
    uplift = round(max(0.0, (virality-7.0)*3 + (brand_fit-7.0)*2),1)
    reach = int(1200 * (1+uplift/100))
    return {"virality":round(virality,2),"brand_fit":round(brand_fit,2),"score":total,"uplift_pct":uplift,"reach":reach}

def gen_hashtags(niche:str, platform:str, qty:int=10):
    base = [niche.split(" ")[0], "tendencias","dicas","howto","ootd","looks","viral","2025","loja","promo"]
    tags = [f"#{t}" for t in base][:qty]
    scored = [{"tag":t, "score": round(8.0 - (len(t)%5)/10,2)} for t in tags]
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored

def make_ics(events:list)->str:
    lines = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//ContentForge//PT-PT//"]
    for e in events:
        dtstart = datetime.strptime(e["start"], "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
        dtend   = datetime.strptime(e["end"],   "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
        lines += ["BEGIN:VEVENT", f"UID:{e['id']}@contentforge",
                  f"DTSTART:{dtstart}", f"DTEND:{dtend}",
                  f"SUMMARY:{e['title']}", f"DESCRIPTION:{e.get('notes','')}", "END:VEVENT"]
    lines += ["END:VCALENDAR"]
    return "\\r\\n".join(lines)

def download_button_bytes(name:str, data:bytes, mime:str):
    b64 = base64.b64encode(data).decode()
    st.markdown(f'<a download="{name}" href="data:{mime};base64,{b64}" target="_blank">📥 {name}</a>', unsafe_allow_html=True)

with st.sidebar:
    st.title("ContentForge 7.2 🍏")
    st.caption("Apple-clean • Sem erros • Pronto a vender")
    st.subheader("Perfil de marca")
    st.session_state.brand["name"]  = st.text_input("Nome", st.session_state.brand["name"])
    st.session_state.brand["niche"] = st.text_input("Nicho", st.session_state.brand["niche"])
    st.session_state.brand["tone"]  = st.selectbox("Tom", ["casual","profissional","premium"], index=["casual","profissional","premium"].index(st.session_state.brand["tone"]))
    st.subheader("Plano")
    st.session_state.plan = st.selectbox("Plano", ["Starter","Pro","Prime"], index=["Starter","Pro","Prime"].index(st.session_state.plan))
    colc1,colc2 = st.columns(2)
    colc1.metric("Créditos texto", st.session_state.credits["text"])
    colc2.metric("Créditos imagem", st.session_state.credits["image"])
    if st.button("Reset créditos (simulação)"): reset_credits()

st.title("Painel")
st.markdown(f"""
<div class='grid2'>
  <div class='kpi'><div class='small'>Marca</div><h2>{st.session_state.brand['name']}</h2></div>
  <div class='kpi'><div class='small'>Nicho</div><h2>{st.session_state.brand['niche']}</h2></div>
</div>
""", unsafe_allow_html=True)

tab_gen, tab_plan, tab_perf, tab_export = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "⬇️ Export"])

with tab_gen:
    st.subheader("Geração inteligente")
    col1,col2 = st.columns([3,1])
    with col1:
        platforms = st.multiselect("Plataformas", ["instagram","tiktok","linkedin"], default=["instagram","tiktok"])
        brief = st.text_input("O que queres comunicar hoje?", placeholder="ex.: Lançamento de coleção cápsula…")
    with col2:
        per_platform = st.slider("Ideias por plataforma", 1, 5, 3)
        want_image = st.checkbox("Gerar thumbnail (512px) • consome 1 crédito/ideia", value=False)

    st.markdown("<div class='small'>Hashtag Miner (top 5 com ⭐ nossa recomendação)</div>", unsafe_allow_html=True)
    tag_candidates = gen_hashtags(st.session_state.brand["niche"], "instagram", qty=8)
    top5 = tag_candidates[:5]
    st.write(" ".join([f"`{t['tag']}`" + (" ⭐" if i==0 else "") for i,t in enumerate(top5)]))

    if st.button("⚡ Gerar agora", type="primary"):
        need_text = len(platforms)*per_platform
        if st.session_state.credits["text"] < need_text:
            st.error(f"Créditos texto insuficientes ({st.session_state.credits['text']} < {need_text}).")
        else:
            st.session_state.credits["text"] -= need_text
            items=[]
            for p in platforms:
                for i in range(per_platform):
                    t = f"{p.title()} — Ideia {len(st.session_state.posts)+i+1}"
                    caption = f"{st.session_state.brand['name']} • {st.session_state.brand['niche']} • tom {st.session_state.brand['tone']}. "
                    if brief.strip(): caption += f"Objetivo: {brief.strip()}."
                    tags = [t["tag"] for t in top5[:3]]
                    metrics = kpi_score(caption, st.session_state.brand["niche"], st.session_state.brand["tone"], len(tags))
                    items.append({
                        "id": str(uuid.uuid4()),
                        "platform": p, "title": t, "copy": caption, "hashtags": tags, **metrics
                    })
            if items:
                best_id = max(items, key=lambda x: x["score"])["id"]
                for it in items: it["reco"] = (it["id"] == best_id)
            st.session_state.posts = items
            st.success("Conteúdo gerado.")

    for i, it in enumerate(st.session_state.posts):
        with st.container():
            st.markdown("<div class='card'>", unsafe_allow_html=True)
            title = f"**{it['title']}** — *{it['platform']}*"
            if it.get("reco"): title += " <span class='badge reco'>🌟 Nossa recomendação</span>"
            st.markdown(title, unsafe_allow_html=True)
            st.write(it["copy"])
            st.caption("Hashtags: " + " ".join([f"`{h}`" for h in it["hashtags"]]))
            c1,c2,c3 = st.columns(3)
            c1.metric("Virality", it["virality"]); c2.metric("Brand-fit", it["brand_fit"]); c3.metric("Score", it["score"])
            d1,d2 = st.columns(2)
            d1.write(f"📈 +Engajamento estimado: **~{it['uplift_pct']}%**"); d2.write(f"👀 Alcance potencial: **{it['reach']:,}**".replace(",", "."))
            st.markdown("</div>", unsafe_allow_html=True)

with tab_plan:
    st.subheader("Planner semanal")
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    st.caption(f"Semana a partir de {week_start.isoformat()}")

    with st.expander("Adicionar a partir das ideias geradas"):
        if not st.session_state.posts:
            st.info("Gera conteúdo primeiro na aba ✨ Gerar.")
        else:
            options = {f"{p['title']} ({p['platform']})": p for p in st.session_state.posts}
            which = st.selectbox("Escolhe uma ideia", list(options.keys()))
            colA,colB,colC = st.columns(3)
            with colA: d = st.date_input("Dia", value=week_start)
            with colB: h = st.time_input("Hora", value=time(18,0))
            with colC: dur = st.number_input("Duração (min)", 10, 180, 45, step=5)
            if st.button("➕ Adicionar ao calendário"):
                sel = options[which]
                start = datetime.combine(d, h)
                end = start + timedelta(minutes=int(dur))
                st.session_state.events.append({
                    "id": str(uuid.uuid4()), "title": sel["title"],
                    "start": start.strftime("%Y-%m-%d %H:%M"), "end": end.strftime("%Y-%m-%d %H:%M"),
                    "platform": sel["platform"], "score": sel["score"],
                    "notes": sel["copy"][:400]
                })
                st.success("Adicionado.")

    # List events
    rows=[]
    for e in st.session_state.events:
        dt_s = datetime.strptime(e["start"], "%Y-%m-%d %H:%M")
        rows.append({"Dia": dt_s.date().isoformat(), "Hora": dt_s.strftime("%H:%M"), "Título": e["title"], "Plataforma": e["platform"], "Score": e["score"], "ID": e["id"]})
    df = pd.DataFrame(rows).sort_values(["Dia","Hora"]) if rows else pd.DataFrame(columns=["Dia","Hora","Título","Plataforma","Score","ID"])
    st.dataframe(df[["Dia","Hora","Título","Plataforma","Score"]], use_container_width=True, hide_index=True)

    if not df.empty:
        st.markdown("### Editar / Remover")
        sel = st.selectbox("Escolhe pelo índice:", list(range(len(df))))
        e = [x for x in st.session_state.events if x["id"]==df.iloc[sel]["ID"]][0]
        colE1,colE2,colE3 = st.columns(3)
        with colE1: new_day = st.date_input("Dia", value=datetime.strptime(e["start"], "%Y-%m-%d %H:%M").date(), key=f"d{e['id']}")
        with colE2: new_time = st.time_input("Hora", value=datetime.strptime(e["start"], "%Y-%m-%d %H:%M").time(), key=f"t{e['id']}")
        with colE3: new_dur = st.number_input("Duração (min)", 10, 180, 45, step=5, key=f"du{e['id']}")
        note = st.text_area("Notas", value=e.get("notes",""), key=f"n{e['id']}")
        c1,c2 = st.columns(2)
        if c1.button("💾 Guardar", key=f"s{e['id']}"):
            start = datetime.combine(new_day, new_time)
            end = start + timedelta(minutes=int(new_dur))
            e["start"] = start.strftime("%Y-%m-%d %H:%M"); e["end"] = end.strftime("%Y-%m-%d %H:%M"); e["notes"] = note
            st.success("Atualizado.")
        if c2.button("🗑️ Remover", key=f"r{e['id']}"):
            st.session_state.events = [x for x in st.session_state.events if x["id"]!=e["id"]]
            st.success("Removido.")

with tab_perf:
    st.subheader("Performance (simulação realista)")
    posts = st.session_state.posts
    if not posts:
        st.info("Sem dados ainda. Gera conteúdo primeiro.")
    else:
        df = pd.DataFrame([{"Título":p["title"], "Plataforma":p["platform"], "Virality":p["virality"], "Brand-fit":p["brand_fit"], "Score":p["score"], "Alcance":p["reach"]} for p in posts])
        col1,col2,col3 = st.columns(3)
        col1.metric("Score médio", round(df["Score"].mean(),2))
        col2.metric("Virality média", round(df["Virality"].mean(),2))
        col3.metric("Alcance total", f"{int(df['Alcance'].sum()):,}".replace(",", "."))
        st.dataframe(df, use_container_width=True, hide_index=True)

with tab_export:
    st.subheader("Exportar")
    if st.button("Gerar CSV de posts"):
        if not st.session_state.posts: st.warning("Sem posts.")
        else:
            df = pd.DataFrame(st.session_state.posts)
            csv = df.to_csv(index=False).encode("utf-8")
            b64 = base64.b64encode(csv).decode()
            st.markdown(f'<a download="contentforge_posts.csv" href="data:text/csv;base64,{b64}" target="_blank">📥 contentforge_posts.csv</a>', unsafe_allow_html=True)
    if st.button("Gerar .ics (calendário)"):
        if not st.session_state.events: st.warning("Sem eventos.")
        else:
            lines = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//ContentForge//PT-PT//"]
            for e in st.session_state.events:
                dtstart = datetime.strptime(e["start"], "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
                dtend   = datetime.strptime(e["end"],   "%Y-%m-%d %H:%M").strftime("%Y%m%dT%H%M00")
                lines += ["BEGIN:VEVENT", f"UID:{e['id']}@contentforge",
                          f"DTSTART:{dtstart}", f"DTEND:{dtend}",
                          f"SUMMARY:{e['title']}", f"DESCRIPTION:{e.get('notes','')}", "END:VEVENT"]
            lines += ["END:VCALENDAR"]
            data = "\r\n".join(lines).encode("utf-8")
            b64 = base64.b64encode(data).decode()
            st.markdown(f'<a download="contentforge_calendar.ics" href="data:text/calendar;base64,{b64}" target="_blank">📥 contentforge_calendar.ics</a>', unsafe_allow_html=True)

st.markdown("<div class='small'>© 2025 ContentForge — PT-PT • v7.2</div>", unsafe_allow_html=True)
