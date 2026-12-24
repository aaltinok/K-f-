# -*- coding: utf-8 -*-
"""Anadolu Bitkisel Mürekkep Laboratuvarı — Streamlit
Çalıştırma:  streamlit run murekkep_lab.py
Gereken:     pip install streamlit plotly pandas numpy scipy
Not: Varsayılan veriler SİMÜLASYONDUR. Gerçek deney verinizi kenar çubuğundan CSV olarak yükleyin.
"""
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

try:
    from scipy import stats
except ImportError:
    stats = None

st.set_page_config(page_title="Bitkisel Mürekkep Laboratuvarı", page_icon="🖋️", layout="wide")

INK, INK2, PAPER, MUTED = "#0F1B26", "#16283A", "#E9E4D4", "#9FB0BF"
GOLD, POM, WAL, MOLD = "#C9A24B", "#C2455E", "#A98458", "#7FB069"

GROUPS = {
    "K1": dict(ad="Negatif kontrol", alt="Saf su + Arap zamkı", renk="#A9B4BF", tint="#CFC7AE", spor="#6F9A3D", lag=1.2, v=5.6, pf=0.0),
    "K2": dict(ad="Sentetik mürekkep", alt="Ticari dolma kalem", renk="#6C8EBF", tint="#2A3140", spor="#7FA85A", lag=1.3, v=5.2, pf=0.0),
    "D1": dict(ad="Meşe mazısı", alt="Quercus infectoria", renk=GOLD, tint="#3E352E", spor="#7FA85A", lag=2.0, v=3.6, pf=0.20),
    "D2": dict(ad="Nar kabuğu", alt="Punica granatum", renk=POM, tint="#7A3B3F", spor="#8DB35E", lag=1.7, v=4.2, pf=0.10),
    "D3": dict(ad="Ceviz kabuğu", alt="Juglans regia", renk=WAL, tint="#5A4430", spor="#8DB35E", lag=1.6, v=4.6, pf=0.05),
}
DAYS = [3.0, 4.0, 5.0, 6.0, 7.0]
PAPER_MM2 = 2500  # 5 x 5 cm

# ------------------------------------------------------------------ stil
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,300;0,500;0,700;1,400&family=Figtree:wght@400;500;600&display=swap');
html, body, [class*="css"], .stApp {{ font-family:'Figtree',sans-serif; }}
.stApp {{ background: radial-gradient(1200px 600px at 10% -10%, #1B3047 0%, {INK} 55%); color:{PAPER}; }}
h1,h2,h3 {{ font-family:'Spectral',serif !important; font-weight:500 !important; letter-spacing:-.01em; }}
.hero h1 {{ font-size:3.1rem; line-height:1.08; margin:.2rem 0 .6rem; font-weight:300 !important; }}
.hero p {{ font-size:1.1rem; color:{MUTED}; max-width:62ch; line-height:1.6; }}
.drops span {{ display:inline-block; width:14px; height:14px; border-radius:50%; margin-right:8px; }}
.stApp {{ background: radial-gradient(1100px 650px at 10% -10%, #1B3047 0%, transparent 60%), radial-gradient(900px 600px at 95% 105%, rgba(194,69,94,.10) 0%, transparent 60%),
  radial-gradient(700px 500px at 60% 40%, rgba(201,162,75,.05) 0%, transparent 60%), {INK}; background-size:130% 130%,130% 130%,130% 130%,auto; animation:bgmove 40s ease-in-out infinite alternate; }}
@keyframes bgmove {{ from {{ background-position:0% 0%,100% 100%,40% 40%,0 0; }} to {{ background-position:100% 100%,0% 0%,60% 60%,0 0; }} }}
[data-baseweb="tab-panel"] {{ animation:fadeup .4s ease both; }}
@keyframes fadeup {{ from {{ opacity:0; transform:translateY(8px); }} to {{ opacity:1; transform:none; }} }}
h3 {{ border-left:3px solid {GOLD}; padding-left:.6rem; }}
.inkdrops {{ position:relative; height:64px; width:150px; margin-bottom:.3rem; }}
.inkdrops i {{ position:absolute; top:0; width:56px; height:56px; border-radius:50%; background:radial-gradient(circle, var(--c) 0%, transparent 68%); opacity:0; animation:drop 4.8s ease-out infinite; animation-delay:var(--d); }}
.inkdrops i:nth-child(1) {{ left:0; }} .inkdrops i:nth-child(2) {{ left:42px; }} .inkdrops i:nth-child(3) {{ left:84px; }}
@keyframes drop {{ 0% {{ transform:scale(.15); opacity:.95; }} 60% {{ opacity:.5; }} 100% {{ transform:scale(1.5); opacity:0; }} }}
[data-testid="stMetric"] {{ background:linear-gradient(135deg,rgba(201,162,75,.10),rgba(233,228,212,.02)); border-color:rgba(201,162,75,.25); transition:transform .2s; }}
[data-testid="stMetric"]:hover {{ transform:translateY(-2px); }}
button[data-baseweb="tab"][aria-selected="true"] {{ color:{GOLD}; }}
[data-testid="stDataFrame"] {{ border-radius:12px; overflow:hidden; }}
.day {{ display:flex; gap:14px; padding:.7rem 0; border-bottom:1px solid rgba(233,228,212,.1); }}
.day b {{ min-width:74px; font-family:'Spectral',serif; color:{GOLD}; font-weight:500; }}
.day div {{ color:{PAPER}; }} .day small {{ color:{MUTED}; display:block; }}
.note {{ border-left:3px solid {GOLD}; padding:.6rem 1rem; background:rgba(201,162,75,.08); border-radius:0 8px 8px 0; margin:.8rem 0; }}
.sim {{ border-left:3px solid {POM}; padding:.5rem 1rem; background:rgba(194,69,94,.09); border-radius:0 8px 8px 0; font-size:.92rem; }}
[data-testid="stMetric"] {{ background:rgba(233,228,212,.04); border:1px solid rgba(233,228,212,.1); padding:.8rem 1rem; border-radius:12px; }}
[data-testid="stMetricValue"] {{ font-family:'Spectral',serif; }}
button[data-baseweb="tab"] {{ font-family:'Spectral',serif; font-size:1.05rem; }}
[data-testid="stPopover"] button {{ border:1px solid rgba(201,162,75,.45); color:{GOLD}; background:transparent; border-radius:20px; font-size:.88rem; }}
[data-testid="stPopover"] button:hover {{ background:rgba(201,162,75,.12); }}
section[data-testid="stSidebar"] {{ background:{INK2}; }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation:none !important; transition:none !important; }} }}
</style>
""", unsafe_allow_html=True)


def chart(fig):
    try:
        st.plotly_chart(fig, width="stretch", config=dict(displaylogo=False, toImageButtonOptions=dict(format="png", scale=3, filename="murekkep_grafik")))
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, config=dict(displaylogo=False, toImageButtonOptions=dict(format="png", scale=3, filename="murekkep_grafik")))


def table(data, **kw):
    try:
        st.dataframe(data, width="stretch", **kw)
    except TypeError:
        st.dataframe(data, use_container_width=True, **kw)


def show_html(html, height):
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        components.html(html, height=height)


def rings_html():
    its = [dict(n=GROUPS[g]["ad"], v=round(max(0.0, inhib(g, 7.0)), 1), c=GROUPS[g]["renk"], u="7. gün inhibisyon") for g in ("D1", "D2", "D3")]
    its.append(dict(n="Negatif kontrol", v=round(float(P.loc["K1", 7.0]) / PAPER_MM2 * 100, 1), c=GROUPS["K1"]["renk"], u="7. gün kâğıt kaplaması"))
    h = """<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Spectral:wght@500&display=swap" rel="stylesheet">
<style>body{margin:0;color:#E9E4D4;font-family:Figtree,sans-serif}.w{display:flex;justify-content:space-around;flex-wrap:wrap;gap:16px}.r{text-align:center;width:160px}
.c{position:relative;width:130px;height:130px;margin:0 auto}svg{width:130px;height:130px;transform:rotate(-90deg);overflow:visible}
.t{fill:none;stroke:rgba(233,228,212,.1);stroke-width:9}.p{fill:none;stroke-width:9;stroke-linecap:round;stroke-dasharray:314;stroke-dashoffset:314;transition:stroke-dashoffset 1.6s cubic-bezier(.2,.8,.2,1)}
.n{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:500 28px Spectral,serif}.n small{font-size:15px;margin-left:2px}
.s{font-weight:600;margin-top:8px}.l{font-size:12px;color:#9FB0BF}@media (prefers-reduced-motion:reduce){.p{transition:none}}</style>
<div class="w" id="w"></div>
<script>
const I=__I__,w=document.getElementById('w');
I.forEach((q,k)=>{const d=document.createElement('div');d.className='r';
d.innerHTML='<div class="c"><svg viewBox="0 0 120 120"><circle class="t" cx="60" cy="60" r="50"/><circle class="p" cx="60" cy="60" r="50" stroke="'+q.c+'" style="filter:drop-shadow(0 0 6px '+q.c+'99)"/></svg><div class="n"><span>0</span><small>%</small></div></div><div class="s">'+q.n+'</div><div class="l">'+q.u+'</div>';
w.appendChild(d);const p=d.querySelector('.p'),sp=d.querySelector('.n span'),dl=150+k*180;
setTimeout(()=>{p.style.strokeDashoffset=314*(1-Math.min(q.v,100)/100);},dl);
const t0=performance.now()+dl;(function f(t){const x=Math.min(1,Math.max(0,(t-t0)/1600)),e=1-Math.pow(1-x,3);sp.textContent=(q.v*e).toLocaleString('tr-TR',{maximumFractionDigits:1});if(x<1)requestAnimationFrame(f);})(performance.now());});
</script>""".replace("__I__", json.dumps(its))
    if has_syn:
        h += '<div style="text-align:center;color:#C2455E;font:600 12px Figtree,sans-serif;margin-top:6px">SUNİ VERİ</div>'
    return h


def tr(x, nd=0):
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def explain(baslik, metin):
    with st.popover("Bu bölüm ne anlatıyor?"):
        st.markdown(f"**{baslik}**\n\n{metin}")


def style(fig, h=440):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
        font=dict(family="Figtree, sans-serif", color=PAPER, size=13), colorway=[GOLD, POM, WAL, MOLD, "#6C8EBF"],
        margin=dict(l=10, r=10, t=30, b=90), legend=dict(orientation="h", y=1.1, x=0),
        hoverlabel=dict(bgcolor=INK2, font_size=13))
    fig.update_xaxes(gridcolor="rgba(233,228,212,.08)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(233,228,212,.08)", zeroline=False)
    if st.session_state.get("_pub"):
        fig.update_layout(paper_bgcolor="white", plot_bgcolor="white", font=dict(family="Georgia, 'Times New Roman', serif", color="#111", size=14),
                          hoverlabel=dict(bgcolor="white", font=dict(color="#111")))
        for fn in (fig.update_xaxes, fig.update_yaxes):
            fn(gridcolor="#E6E6E6", linecolor="#111", showline=True, mirror=True, ticks="outside", tickcolor="#111", zerolinecolor="#BBB")
    try:
        fig.update_traces(marker_cornerradius=6, selector=dict(type="bar"))
    except Exception:
        pass
    if st.session_state.get("_syn"):
        fig.add_annotation(text="SUNİ VERİ", xref="paper", yref="paper", x=.5, y=.5, showarrow=False, textangle=-12,
                           font=dict(size=56, color="rgba(0,0,0,.08)" if st.session_state.get("_pub") else "rgba(233,228,212,.07)"))
    return fig


def _lab(n):
    try:
        x = float(n)
        return n if abs(x - round(x)) < 1e-9 else ""
    except ValueError:
        return n


def play_controls(frames, ms=70, tr_ms=0, prefix="Gün "):
    steps = [dict(method="animate", label=_lab(f.name), args=[[f.name], dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))]) for f in frames]

    def play(lbl, k):
        return dict(label=lbl, method="animate", args=[None, dict(frame=dict(duration=max(10, ms / k), redraw=True), fromcurrent=False, transition=dict(duration=tr_ms / k, easing="cubic-in-out"))])
    menu = [dict(type="buttons", direction="left", x=0.0, y=-0.12, showactive=False, bgcolor=INK2, bordercolor=GOLD, font=dict(color=GOLD, size=12), pad=dict(r=4),
                 buttons=[play("▶ 0,5×", .5), play("▶ 1×", 1), play("▶ 2×", 2),
                          dict(label="⏸", method="animate", args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])]
    sl = [dict(active=len(frames) - 1, x=0.34, len=0.66, y=-0.1, pad=dict(t=0, b=0), currentvalue=dict(prefix=prefix, font=dict(color=PAPER)),
               bgcolor="rgba(233,228,212,.2)", font=dict(color=MUTED, size=10), tickcolor=MUTED, steps=steps)]
    return menu, sl


# ------------------------------------------------------------------ veri
@st.cache_resource
def _lookup():
    g = (np.arange(100) + .5) * .5
    X, Y = np.meshgrid(g, g)
    cs = [(21.5, 23), (28.5, 23), (25, 29)]  # üç spor damlası (mm)
    Rr = np.arange(0, 45.01, .25)
    Aa = np.array([np.any([(X - cx) ** 2 + (Y - cy) ** 2 <= r * r for cx, cy in cs], axis=0).sum() * .25 for r in Rr])
    return Rr, Aa


LK_R, LK_A = _lookup()
OFF = [(-3.5, -2), (3.5, -2), (0, 4)]


def r2a(r):
    return np.interp(r, LK_R, LK_A)


def a2r(a):
    return np.interp(a, LK_A, LK_R)


@st.cache_data
def simulate(seed, cv, sicaklik, kal=""):
    """Üç damlanın radyal büyümesi: r = v (t - 2 - gecikme). Koloniler birleşir, kâğıt kenarında kesilir."""
    rng = np.random.default_rng(seed)
    T = np.arange(2, 7.01, 0.25)
    hz = 1 + 0.12 * (sicaklik - 23.5)
    rows = []
    for gid, g in GROUPS.items():
        for rep in range(1, 6):
            lag = g["lag"] * rng.lognormal(0, cv / 2) / hz ** .5
            v = g["v"] * hz * rng.lognormal(0, cv) * (0.0 if rng.random() < g["pf"] else 1.0)
            A = r2a(v * np.clip(T - 2 - lag, 0, None)) * rng.lognormal(0, .04, len(T))
            A = np.minimum(A, PAPER_MM2)
            A[0] = 0.0
            rows += [(gid, rep, round(float(t), 2), float(a)) for t, a in zip(T, A)]
    return pd.DataFrame(rows, columns=["grup", "tekrar", "gun", "alan"])


from pathlib import Path
import os
KALICI = os.environ.get("MUREKKEP_KALICI", "0") == "1"  # yerelde 1 yap; bulutta kapalı kalmalı (dosyalar geçicidir ve oturumlar arasında paylaşılır)
LOG_PATH = Path(__file__).with_name("deney_kayitlari.csv")
REF_PATH = Path(__file__).with_name("kaynakca.csv")
LOG_COLS = ["grup", "tekrar", "gun", "cap_en", "cap_dar", "alan", "sporlanma", "veri_turu"]


def _read(p, cols):
    if not KALICI:
        return pd.DataFrame(columns=cols)
    try:
        d = pd.read_csv(p)
        if "veri_turu" in cols and "veri_turu" not in d:
            d["veri_turu"] = "GERÇEK"
        return d[cols]
    except Exception:
        return pd.DataFrame(columns=cols)


def _save(d, p):
    if not KALICI:
        return
    try:
        d.to_csv(p, index=False)
    except Exception:
        pass


if "log" not in st.session_state:
    st.session_state.log = _read(LOG_PATH, LOG_COLS)
if "refs" not in st.session_state:
    st.session_state.refs = _read(REF_PATH, ["Yazar", "Yıl", "Başlık", "Kaynak", "Bağlantı"])


def add_log(**r):
    r.setdefault("veri_turu", "GERÇEK")
    l = pd.concat([st.session_state.log, pd.DataFrame([r])], ignore_index=True)
    l = l.drop_duplicates(["grup", "tekrar", "gun"], keep="last")
    st.session_state.log = l
    _save(l, LOG_PATH)


with st.sidebar:
    st.markdown("### Veri kaynağı")
    kaynak = st.radio("Kaynak", ["Simülasyon", "Kendi CSV verim", "Günlük kayıtlarım"], label_visibility="collapsed")
    k3_on = st.toggle("K3: pH kontrol grubunu ekle", False)
    if k3_on:
        GROUPS["K3"] = dict(ad="pH kontrolü (K3)", alt="Asitli su + Arap zamkı", renk="#9B8AC4", tint="#B8AD92", spor="#7FA85A", lag=1.5, v=5.0, pf=0.0)
    pal_on = st.toggle("Renk körü dostu palet", False)
    pub_on = st.toggle("Yayın modu (beyaz zeminli grafikler)", False)
    st.session_state["_pub"] = pub_on
    if pal_on:
        for g_, c_ in {"K1": "#6E6E6E", "K2": "#0072B2", "D1": "#D55E00", "D2": "#CC79A7", "D3": "#009E73", "K3": "#E69F00"}.items():
            if g_ in GROUPS:
                GROUPS[g_]["renk"] = c_
    seed = st.number_input("Rastgelelik tohumu", 1, 9999, 42)
    noise = st.slider("Tekrarlar arası değişkenlik (CV)", 0.05, 0.50, 0.25, 0.01)
    sicak = st.slider("İnkübasyon sıcaklığı (°C)", 22.0, 25.0, 23.5, 0.5)
    BASE = {g_: (v_["lag"], v_["v"]) for g_, v_ in GROUPS.items()}
    cal = st.session_state.get("calib")
    if cal:
        for g_ in GROUPS:
            GROUPS[g_]["v"] = round(GROUPS[g_]["v"] * cal["v_scale"], 3)
            GROUPS[g_]["lag"] = round(max(0.0, GROUPS[g_]["lag"] + cal["lag_shift"]), 3)
        st.success("Pilot kalibrasyonu aktif")
    sim = simulate(seed, noise, sicak, json.dumps({g_: (v_["lag"], v_["v"], v_["pf"]) for g_, v_ in GROUPS.items()}))
    tmpl = sim[np.isclose(sim.gun % 1, 0) & (sim.gun >= 3)].rename(columns={"alan": "alan_mm2"}).assign(veri_turu="SUNİ")
    st.download_button("CSV şablonunu indir", tmpl.to_csv(index=False).encode("utf-8"), "veri_sablonu.csv", "text/csv")
    up = st.file_uploader("CSV: grup, tekrar, gun, alan_mm2", type="csv") if kaynak == "Kendi CSV verim" else None

df, is_sim = sim, True
if up is not None:
    try:
        d = pd.read_csv(up)
        d = d.rename(columns={"alan_mm2": "alan"})[["grup", "tekrar", "gun", "alan"]]
        d["gun"] = d["gun"].astype(float)
        df, is_sim = d, False
    except Exception:
        st.sidebar.error("Sütunlar grup, tekrar, gun, alan_mm2 olmalı. Şablonu indirip doldurun.")

if kaynak == "Günlük kayıtlarım":
    lg_ = st.session_state.log
    if len(lg_):
        df, is_sim = lg_[["grup", "tekrar", "gun", "alan"]].astype({"gun": float, "alan": float}), False
    else:
        st.sidebar.info("Günlük boş. Günlük kayıt sekmesinden ölçüm gir.")
if not is_sim and not {(g, d) for g in GROUPS for d in DAYS} <= set(zip(df.grup, df.gun.round(2))):
    st.sidebar.warning("Veride her grup için 3–7. günler yok. Tamamlanana kadar simülasyon gösteriliyor.")
    df, is_sim = sim, True

df = df.assign(gun=df.gun.round(2))
has_syn = bool(is_sim or (kaynak == "Günlük kayıtlarım" and (st.session_state.log.veri_turu == "SUNİ").any()))
st.session_state["_syn"] = has_syn
M = df.groupby(["grup", "gun"]).alan.agg(["mean", "std"]).reset_index()
if M.gun.min() > 2:  # inokülasyon günü: alan 0
    M = pd.concat([M, pd.DataFrame([dict(grup=g, gun=2.0, mean=0.0, std=0.0) for g in GROUPS])])
M = M.sort_values(["grup", "gun"])
P = M[M.gun.isin(DAYS)].pivot(index="grup", columns="gun", values="mean")
S = M[M.gun.isin(DAYS)].pivot(index="grup", columns="gun", values="std").fillna(0)


def inhib(gid, d):
    k = P.loc["K1", d]
    return (k - P.loc[gid, d]) / k * 100 if k > 0 else 0.0


def first_day(gid, esik):
    for d in DAYS:
        if P.loc[gid, d] >= esik:
            return int(d)
    return None


# ------------------------------------------------------------------ sekmeler
t0, tH, tBR, tPN, t1, tPL, t2, tK, tF, tG, t3, tKM, tS, tP, tB, t4, t5, tJ = st.tabs(["Giriş", "Hikâye", "Biyoloji rehberi", "Deney planı", "Reçete", "Pilot ve güç", "Küf simülasyonu", "Yarış ve yakınlaştırma", "Fotoğraf analizi", "Günlük kayıt", "Veri ve grafikler", "Küfsüz kalma", "İstatistik", "pH ve doz-yanıt", "Biyokaplama", "Hesaplayıcı", "Rapor ve kaynakça", "Jüri hazırlığı"])

if has_syn:
    st.markdown(f'<div class="sim"><b>SUNİ VERİ:</b> Gösterilen büyüme verileri gerçek deneyden değil, radyal büyüme modelinden üretilmiştir '
                f'(tohum {seed}, değişkenlik {noise}, {sicak} °C). Deney bulgusu olarak sunulamaz. Ayrıntı: Giriş sekmesinde "Veri beyanı".</div>',
                unsafe_allow_html=True)

# ---------- GİRİŞ
with t0:
    st.markdown(f"""<div class="hero"><div class="inkdrops"><i style="--c:{GOLD};--d:0s"></i><i style="--c:{POM};--d:1.5s"></i><i style="--c:{WAL};--d:3s"></i></div>
    <h1>Yüzyıllık mürekkepler, küfe karşı<br>bir koruma kalkanı olabilir mi?</h1>
    <p>Meşe mazısı, nar kabuğu ve ceviz kabuğu mürekkeplerinin selülozik kâğıtta küf gelişimini ne kadar yavaşlattığını
    5 grup ve 5 tekrarla ölçüyor, canlı simülasyonla izliyorsun.</p></div>""", unsafe_allow_html=True)
    show_html(rings_html(), 270)
    explain("Halka panosu", "Her halka bir grubun 7. gündeki sonucunu gösterir: bitkisel mürekkeplerde negatif kontrole göre küf inhibisyonu, sonuncuda kontrol kâğıdının küfle kaplanma oranı. "
            "Halka ne kadar doluysa koruma o kadar güçlüdür. Sayılar seçili veriye göre canlı hesaplanır.")
    c = st.columns(4)
    c[0].metric("Grup", str(len(GROUPS)), "kontrol + 3 bitki")
    c[1].metric("Örnek", str(5 * len(GROUPS)), "5 tekrar / grup")
    c[2].metric("Ölçüm günleri", "3 – 7", "çap, alan, sporlanma")
    best = max(["D1", "D2", "D3"], key=lambda g: inhib(g, 7.0))
    c[3].metric("En yüksek inhibisyon (7. gün)", f"%{tr(inhib(best, 7.0), 1)}", GROUPS[best]["ad"])
    explain("Özet kartlar", "Kartlar deneyin iskeletini ve şu an seçili verideki en güçlü bitkiyi gösterir. "
            "İnhibisyon, negatif kontrole (saf su + Arap zamkı) göre hesaplanır.")
    st.markdown("### 10 günlük takvim")
    plan = [("1. gün", "Literatür ve reçete hazırlığı", "20 g bitki, 100 ml su, 30 dk kaynatma, 5 g Arap zamkı"),
            ("2. gün", "Spor ekimi ve nem odası", "3 damla (~0,15 ml) süspansiyon, 22–25 °C, karanlık"),
            ("3 – 7. gün", "Günlük ölçüm", "Çap, ImageJ alan analizi, miselyum ve sporlanma günü"),
            ("8. gün", "İstatistik ve grafik", "Ortalama, standart sapma, inhibisyon yüzdesi"),
            ("9. gün", "Rapor yazımı", "TÜBİTAK 2204 başlıkları"),
            ("10. gün", "Son kontrol ve başvuru", "Danışman incelemesi, APA kaynakça, yükleme")]
    st.markdown("".join(f'<div class="day"><b>{a}</b><div>{b}<small>{c_}</small></div></div>' for a, b, c_ in plan), unsafe_allow_html=True)
    explain("Takvim", "Deney 10 günde biter. Veri toplama 3. günde başlar çünkü sporlar 2. günde ekilir ve görünür koloni oluşması bir gün sürer.")

# ---------- REÇETE
with t1:
    st.markdown("### Reçete laboratuvarı")
    st.markdown('<div class="note">Didaktik model: ekstraksiyon hızları varsayımdır. Ölçülmüş değer değildir, '
                'bitki karşılaştırması için fikir verir.</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    gr = a.slider("Bitki miktarı (g)", 5, 40, 20)
    su = b.slider("Su (ml)", 50, 200, 100, 10)
    dk = c.slider("Kaynatma süresi (dk)", 5, 90, 30, 5)
    kk = {"D1": 0.07, "D2": 0.05, "D3": 0.04}
    cols = st.columns(3)
    for col, gid in zip(cols, kk):
        e = 1 - np.exp(-kk[gid] * dk)
        col.metric(GROUPS[gid]["ad"], f"%{tr(e * 100)} çıkarım", f"{tr(gr / su * 100 * e, 1)} g çözünen / 100 ml (model)")
    tt = np.arange(0, 91, 1)
    fr = []
    for k in range(5, 91, 3):
        fr.append(go.Frame(name=str(k), data=[go.Scatter(x=tt[:k + 1], y=(1 - np.exp(-kk[g] * tt[:k + 1])) * 100) for g in kk]))
    fig = go.Figure(data=[go.Scatter(x=tt, y=(1 - np.exp(-kk[g] * tt)) * 100, name=GROUPS[g]["ad"],
                                     line=dict(color=GROUPS[g]["renk"], width=3)) for g in kk], frames=fr)
    fig.add_vline(x=dk, line=dict(color=PAPER, dash="dot"), annotation_text=f"{dk} dk")
    menu, sl = play_controls(fr, 60, prefix="Süre (dk) ")
    fig.update_layout(updatemenus=menu, sliders=sl, xaxis_title="Kaynatma süresi (dk)", yaxis_title="Çıkarılan madde (%)")
    chart(style(fig))
    explain("Ekstraksiyon eğrisi", "Kaynatma uzadıkça sudaki tanen ve fenolik madde miktarı artar, sonra doyuma ulaşır. "
            "Planın 30 dakikası, eğrinin hâlâ yükseldiği ama büyük kısmın çıkarıldığı bir noktadır.")
    rec = pd.DataFrame([
        dict(Bitki="Meşe mazısı", Bilimsel="Quercus infectoria", Baskın_bileşik="Gallotanen, gallik asit", Rol="Koyu renk, güçlü tanen"),
        dict(Bitki="Nar kabuğu", Bilimsel="Punica granatum", Baskın_bileşik="Punikalajin, ellajik asit", Rol="Sarı-kahve ton, antimikrobiyal"),
        dict(Bitki="Ceviz kabuğu", Bilimsel="Juglans regia", Baskın_bileşik="Juglon, tanenler", Rol="Kahverengi boya, antifungal")])
    table(rec, hide_index=True)
    explain("Bileşik tablosu", "Hipotezin dayanağı bu bileşiklerdir. Tanenler mantar enzimlerini ve hücre duvarını etkiler, juglon güçlü bir antifungal olarak bilinir.")

# ---------- KÜF SİMÜLASYONU
with t2:
    st.markdown("### Nem odasında küf gelişimi")
    Mf = M.pivot(index="gun", columns="grup", values="mean").sort_index()
    data = dict(syn=bool(has_syn), T=[float(x) for x in Mf.index],
                groups=[dict(id=g, ad=v["ad"], alt=v["alt"], tint=v["tint"], spor=v["spor"], col=v["renk"], A=[float(x) for x in Mf[g]], R=[float(x) for x in a2r(Mf[g].values)]) for g, v in GROUPS.items()])
    html = """
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Spectral:wght@500&display=swap" rel="stylesheet">
<style>
body{margin:0;font-family:Figtree,sans-serif;color:#E9E4D4}
.bar{display:flex;gap:12px;align-items:center;padding:4px 2px 12px;flex-wrap:wrap}
select{background:#16283A;color:#E9E4D4;border:1px solid rgba(201,162,75,.5);border-radius:14px;padding:6px 8px;font:14px Figtree}
label{font-size:13px;color:#9FB0BF;display:flex;align-items:center;gap:4px}
#tip{position:fixed;pointer-events:none;background:#16283A;border:1px solid rgba(201,162,75,.5);border-radius:10px;padding:8px 10px;font:13px/1.5 Figtree;display:none;z-index:9;box-shadow:0 6px 18px rgba(0,0,0,.4)}
button{background:transparent;color:#C9A24B;border:1px solid #C9A24B;border-radius:20px;padding:7px 18px;font:600 14px Figtree;cursor:pointer}
button:hover{background:rgba(201,162,75,.14)} button:focus-visible{outline:2px solid #E9E4D4}
input[type=range]{flex:1;accent-color:#C9A24B}
#lab{min-width:190px;font:500 18px Spectral,serif;text-align:right}
canvas{width:100%;display:block}
</style>
<div class="bar"><button id="b">▶ Oynat</button><input id="s" type="range" min="2" max="7" step="0.01" value="2" aria-label="Gün"><select id="sp" aria-label="Hız"><option value=".5">0,5×</option><option value="1" selected>1×</option><option value="2">2×</option></select><label><input type="checkbox" id="lp">Döngü</label><div id="lab"></div></div><div id="tip"></div>
<canvas id="c"></canvas>
<script>
const D=__DATA__, SPOR=300, H=410, PAPER=2500, MX=Math.max(...D.groups.map(q=>Math.max(...q.A))), cards=[];
const cv=document.getElementById('c'),ctx=cv.getContext('2d'),sl=document.getElementById('s'),btn=document.getElementById('b'),lab=document.getElementById('lab');
let W,day=2,playing=false,last=0;
function size(){const d=window.devicePixelRatio||1;W=cv.clientWidth;cv.width=W*d;cv.height=H*d;cv.style.height=H+'px';ctx.setTransform(d,0,0,d,0,0);draw();}
function rng(s){return()=>(s=(s*16807)%2147483647)/2147483647;}
function at(a,d){const T=D.T;if(d<=T[0])return a[0];if(d>=T[T.length-1])return a[a.length-1];const st=T[1]-T[0],i=Math.floor((d-T[0])/st),f=(d-T[i])/st;return a[i]*(1-f)+a[i+1]*f;}
function blob(cx,cy,r,seed,amp){const R=rng(seed),p=[R()*6.28,R()*6.28,R()*6.28];ctx.beginPath();for(let i=0;i<=72;i++){const a=i/72*6.2832,k=1+amp*(.5*Math.sin(3*a+p[0])+.3*Math.sin(5*a+p[1])+.2*Math.sin(9*a+p[2]));const x=cx+Math.cos(a)*r*k,y=cy+Math.sin(a)*r*k;i?ctx.lineTo(x,y):ctx.moveTo(x,y);}ctx.closePath();}
const fmt=(x,n)=>x.toLocaleString('tr-TR',{minimumFractionDigits:n,maximumFractionDigits:n});
function draw(){
 ctx.clearRect(0,0,W,H);cards.length=0;const n=D.groups.length,gap=14,cw=(W-gap*(n-1))/n,side=Math.min(cw,200);
 D.groups.forEach((g,i)=>{
  const x0=i*(cw+gap)+(cw-side)/2,y0=10,cx=x0+side/2,cy=y0+side/2,R=rng(7+i*13);
  ctx.save();ctx.fillStyle=g.tint;ctx.shadowColor='rgba(0,0,0,.5)';ctx.shadowBlur=16;ctx.shadowOffsetY=7;ctx.fillRect(x0,y0,side,side);ctx.restore();
  ctx.save();ctx.beginPath();ctx.rect(x0,y0,side,side);ctx.clip();
  {const vg=ctx.createRadialGradient(cx,cy,side*.2,cx,cy,side*.75);vg.addColorStop(0,'rgba(255,255,255,.07)');vg.addColorStop(1,'rgba(0,0,0,.3)');ctx.fillStyle=vg;ctx.fillRect(x0,y0,side,side);}
  ctx.strokeStyle='rgba(255,255,255,.05)';for(let k=0;k<60;k++){ctx.beginPath();const x=x0+R()*side,y=y0+R()*side;ctx.moveTo(x,y);ctx.lineTo(x+(R()-.5)*30,y+(R()-.5)*30);ctx.stroke();}
  const A=at(g.A,day),rr=at(g.R,day)/50*side,off=[[-3.5,-2],[3.5,-2],[0,4]].map(o=>[cx+o[0]/50*side,cy+o[1]/50*side]);
  if(A>0.5){
   off.forEach((c,j)=>{const gr=ctx.createRadialGradient(c[0],c[1],rr*.15,c[0],c[1],rr*1.12);gr.addColorStop(0,'rgba(245,245,238,.15)');gr.addColorStop(.6,'rgba(245,245,238,.55)');gr.addColorStop(.92,'rgba(250,250,245,.85)');gr.addColorStop(1,'rgba(255,255,255,0)');blob(c[0],c[1],rr*1.05,i*5+j+3,.1);ctx.fillStyle=gr;ctx.fill();
    const Q=rng(500+i*7+j);ctx.strokeStyle='rgba(250,250,245,.35)';ctx.lineWidth=.8;for(let k=0;k<46;k++){const a=Q()*6.283,l=rr*(1+Q()*.1),m=l+2+Q()*5;ctx.beginPath();ctx.moveTo(c[0]+Math.cos(a)*l,c[1]+Math.sin(a)*l);ctx.lineTo(c[0]+Math.cos(a)*m,c[1]+Math.sin(a)*m);ctx.stroke();}});
   if(A>=SPOR){const al=Math.min(1,(A-SPOR)/600);off.forEach((c,j)=>{blob(c[0],c[1],rr*.72,i*5+j+9,.16);ctx.fillStyle=g.spor;ctx.globalAlpha=al*.85;ctx.fill();ctx.globalAlpha=al*.5;ctx.strokeStyle='rgba(20,34,24,.6)';ctx.lineWidth=.7;[.3,.5,.7].forEach(f=>{ctx.beginPath();ctx.arc(c[0],c[1],rr*.72*f,0,6.283);ctx.stroke();});ctx.globalAlpha=al;ctx.fillStyle='rgba(20,34,24,.8)';const S=rng(99+i*3+j);for(let k=0;k<60;k++){const a=S()*6.28,d=Math.sqrt(S())*rr*.68;ctx.beginPath();ctx.arc(c[0]+Math.cos(a)*d,c[1]+Math.sin(a)*d,1+S()*1.1,0,6.28);ctx.fill();}});ctx.globalAlpha=1;}
  }
  ctx.fillStyle='rgba(233,228,212,.55)';off.forEach(c=>{ctx.beginPath();ctx.arc(c[0],c[1],1.8,0,6.28);ctx.fill();});
  if(A>20){const lx=Math.max(x0+2,cx-3.5/50*side-rr),rx=Math.min(x0+side-2,cx+3.5/50*side+rr),yy=y0+side-24;ctx.setLineDash([3,3]);ctx.strokeStyle='rgba(255,255,255,.8)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(lx,yy);ctx.lineTo(rx,yy);ctx.stroke();ctx.setLineDash([]);ctx.fillStyle='rgba(255,255,255,.95)';ctx.font='10px Figtree';ctx.textAlign='center';ctx.fillText('Ø '+fmt((rx-lx)/side*50,0)+' mm',(lx+rx)/2,yy-4);}
  ctx.restore();
  ctx.strokeStyle='rgba(233,228,212,.6)';ctx.lineWidth=1;for(let m=0;m<=50;m+=5){const l=(m%10==0)?7:4,xx=x0+m/50*side,yy2=y0+m/50*side;ctx.beginPath();ctx.moveTo(xx,y0);ctx.lineTo(xx,y0+l);ctx.stroke();ctx.beginPath();ctx.moveTo(x0,yy2);ctx.lineTo(x0+l,yy2);ctx.stroke();}
  ctx.fillStyle='rgba(233,228,212,.85)';ctx.fillRect(x0+6,y0+side-9,10/50*side,2.5);ctx.font='9px Figtree';ctx.textAlign='left';ctx.fillText('10 mm',x0+6,y0+side-12);
  ctx.textAlign='center';ctx.fillStyle='#E9E4D4';ctx.font='600 14px Figtree';ctx.fillText(g.ad,cx,y0+side+28);
  ctx.fillStyle='#9FB0BF';ctx.font='12px Figtree';ctx.fillText(g.alt,cx,y0+side+46);
  ctx.fillStyle='#C9A24B';ctx.font='500 16px Spectral';ctx.fillText(fmt(A,0)+' mm²  ·  %'+fmt(A/PAPER*100,1),cx,y0+side+70);
  const sy0=y0+side+84,sh=36,px=t=>x0+(t-2)/5*side,py=a=>sy0+sh-a/MX*sh;
  ctx.strokeStyle='rgba(233,228,212,.18)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x0,sy0+sh);ctx.lineTo(x0+side,sy0+sh);ctx.stroke();
  ctx.beginPath();D.T.forEach((t,k)=>{k?ctx.lineTo(px(t),py(g.A[k])):ctx.moveTo(px(t),py(g.A[k]));});ctx.strokeStyle='rgba(233,228,212,.25)';ctx.lineWidth=1.2;ctx.stroke();
  ctx.beginPath();ctx.moveTo(px(2),sy0+sh);D.T.forEach((t,k)=>{if(t<=day)ctx.lineTo(px(t),py(g.A[k]));});ctx.lineTo(px(day),py(A));ctx.lineTo(px(day),sy0+sh);ctx.closePath();ctx.fillStyle=g.col+'33';ctx.fill();
  ctx.beginPath();D.T.forEach((t,k)=>{if(t<=day){k?ctx.lineTo(px(t),py(g.A[k])):ctx.moveTo(px(t),py(g.A[k]));}});ctx.lineTo(px(day),py(A));ctx.strokeStyle=g.col;ctx.lineWidth=2;ctx.stroke();
  ctx.beginPath();ctx.arc(px(day),py(A),3.5,0,6.283);ctx.fillStyle=g.col;ctx.fill();
  cards.push({x0,y0,side,g,A});
 });
 if(D.syn){ctx.textAlign='right';ctx.fillStyle='rgba(194,69,94,.95)';ctx.font='600 12px Figtree';ctx.fillText('SUNİ VERİ',W-4,H-4);}
 lab.textContent=day<2.05?'Gün 2 · spor ekimi':'Gün '+fmt(day,1);
}
sl.oninput=()=>{day=+sl.value;playing=false;btn.textContent='▶ Oynat';draw();};
btn.onclick=()=>{if(playing){playing=false;btn.textContent='▶ Oynat';return;}if(day>=7)day=2;playing=true;last=performance.now();btn.textContent='⏸ Duraklat';};
function tick(ts){if(playing){day+=(ts-last)/1000*.5*(+document.getElementById('sp').value);last=ts;if(day>=7){if(document.getElementById('lp').checked){day=2;}else{day=7;playing=false;btn.textContent='↻ Yeniden oynat';}}sl.value=day;draw();}requestAnimationFrame(tick);}
addEventListener('resize',size);size();requestAnimationFrame(tick);
const tip=document.getElementById('tip');
cv.onmousemove=e=>{const r=cv.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top,c=cards.find(c=>mx>=c.x0&&mx<=c.x0+c.side&&my>=c.y0&&my<=c.y0+c.side+125);
 if(!c){tip.style.display='none';return;}const k1=cards[0].A,inh=k1>0?(k1-c.A)/k1*100:0;
 tip.innerHTML='<b>'+c.g.ad+'</b><br>'+c.g.alt+'<br>Alan: '+fmt(c.A,0)+' mm²<br>Kaplama: %'+fmt(c.A/PAPER*100,1)+'<br>İnhibisyon: %'+fmt(inh,1);
 tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-170)+'px';tip.style.top=(e.clientY+14)+'px';};
cv.onmouseleave=()=>{tip.style.display='none';};
</script>""".replace("__DATA__", json.dumps(data))
    show_html(html, 560)
    explain("Kâğıt örnekleri",
            "Her kare, bir grubun ortalama kâğıdını (5×5 cm) gösterir. Beyaz kenar <b>miselyumdur</b>, yeşil gövde ve koyu noktalar "
            "<b>sporlanmadır</b> (koloni 300 mm² üzerine çıkınca başlar). Kâğıt rengi sürülen mürekkebi temsil eder. "
            "Kaydırıcıyla günü seçebilir, hızı değiştirebilir, döngüyü açabilirsin. Kâğıdın altındaki mini eğri o grubun büyümesidir, nokta şu anki günü gösterir. Fareyle kâğıdın üstüne gelince ayrıntı kutusu açılır. Kenardaki cetvel milimetredir, kesikli çizgi koloninin en geniş çapını (Ø) gösterir.".replace("<b>", "**").replace("</b>", "**"))

# ---------- VERİ VE GRAFİKLER
with t3:
    st.markdown("### Büyüme eğrileri")
    Tg = sorted(M.gun.unique())
    Y = {g: M[M.grup == g].set_index("gun").loc[Tg, "mean"].values for g in GROUPS}
    EE = {g: np.where(np.isclose(np.array(Tg) % 1, 0) & (np.array(Tg) >= 3), M[M.grup == g].set_index("gun").loc[Tg, "std"].fillna(0).values, 0) for g in GROUPS}

    def lines(k):
        return [go.Scatter(x=Tg[:k], y=Y[g][:k], mode="lines+markers", name=GROUPS[g]["ad"],
                           line=dict(color=GROUPS[g]["renk"], width=3, shape="spline"),
                           marker=dict(size=[0] * (k - 1) + [10], color=GROUPS[g]["renk"]),
                           error_y=dict(type="data", array=EE[g][:k], visible=True, thickness=1.3, width=4, color=GROUPS[g]["renk"]),
                           hovertemplate="Gün %{x:.2f}<br>%{y:.0f} mm²<extra>" + GROUPS[g]["ad"] + "</extra>") for g in GROUPS] + [go.Scatter(
            x=[Tg[k - 1]] * len(GROUPS), y=[Y[g][k - 1] for g in GROUPS], mode="text", text=[GROUPS[g]["ad"] for g in GROUPS], textposition="middle right",
            textfont=dict(color=[GROUPS[g]["renk"] for g in GROUPS], size=12), showlegend=False, hoverinfo="skip")]
    fr = [go.Frame(name=f"{Tg[k - 1]:g}", data=lines(k)) for k in range(1, len(Tg) + 1)]
    fig = go.Figure(data=lines(len(Tg)), frames=fr)
    menu, sl = play_controls(fr, 70)
    fig.update_layout(updatemenus=menu, sliders=sl, hovermode="x unified", showlegend=False, xaxis=dict(title="Gün", range=[1.9, 8.6]),
                      yaxis=dict(title="Koloni alanı (mm²)", range=[0, max(max(v) for v in Y.values()) * 1.1]))
    chart(style(fig, 470))
    explain("Büyüme eğrisi", "Her çizgi bir grubun 5 tekrarının ortalama koloni alanıdır. Negatif kontrol ve sentetik mürekkepte eğri dik yükselir. "
            "Bitkisel mürekkeplerde eğri geç başlar ve düşük kalırsa hipotez desteklenir. Gün 3–7 arası gerçek ölçüm noktalarıdır. Dikey çubuklar ±1 standart sapmadır, uzun çubuk tekrarların birbirinden farklı olduğunu gösterir.")

    st.markdown("### İnhibisyon yüzdesi")
    names = [GROUPS[g]["ad"] for g in GROUPS if g != "K1"]
    cl = [GROUPS[g]["renk"] for g in GROUPS if g != "K1"]

    def bars(d):
        v = [inhib(g, d) for g in GROUPS if g != "K1"]
        return [go.Bar(x=names, y=v, marker_color=cl, text=[f"%{tr(x, 1)}" for x in v], textposition="outside", cliponaxis=False)]
    fb = [go.Frame(name=f"{d:g}", data=bars(d)) for d in DAYS]
    figb = go.Figure(data=bars(7.0), frames=fb)
    mb, sb = play_controls(fb, 900, 600)
    figb.update_layout(updatemenus=mb, sliders=sb, yaxis=dict(title="İnhibisyon (%)", range=[-15, 115]), showlegend=False)
    chart(style(figb))
    explain("İnhibisyon sütunları", "Negatif kontrole göre koloninin ne kadar küçük kaldığını gösterir. %0 kontrolle aynı büyüme, %100 hiç büyüme yok demektir. "
            "Kaydırıcı günü değiştirir. Eksi değer, grubun kontrolden bile fazla küflendiği anlamına gelir.")

    st.markdown("### Tablolar")
    t_rows = []
    for g, v in GROUPS.items():
        row = {"Grup": v["ad"]}
        for d in DAYS:
            row[f"Gün {int(d)}"] = f"{tr(P.loc[g, d])} ± {tr(S.loc[g, d])}"
        t_rows.append(row)
    table(pd.DataFrame(t_rows), hide_index=True)
    explain("Ortalama ± standart sapma", "Değerler mm² cinsinden koloni alanıdır. Standart sapma küçükse 5 tekrar birbirine yakındır ve sonuca daha çok güvenilir.")

    sm = []
    for g, v in GROUPS.items():
        m_, s_ = first_day(g, 20), first_day(g, 300)
        sm.append({"Grup": v["ad"], "7. gün alan (mm²)": round(P.loc[g, 7.0]),
                   "Kâğıt kaplama (%)": round(P.loc[g, 7.0] / PAPER_MM2 * 100, 1),
                   "İnhibisyon (%)": round(inhib(g, 7.0), 1),
                   "Miselyum günü": f"{m_}. gün" if m_ else "Gözlenmedi",
                   "Sporlanma günü": f"{s_}. gün" if s_ else "Gözlenmedi"})
    table(pd.DataFrame(sm), hide_index=True, column_config={
        "İnhibisyon (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
        "Kâğıt kaplama (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f")})
    explain("Özet tablo", "Ölçüm 3'ün sonucu burada: miselyum günü koloninin ≥20 mm², sporlanma günü ≥300 mm² olduğu ilk gündür. "
            "Sporlanmanın geç başlaması veya hiç görülmemesi koruyuculuğun güçlü bir işaretidir.")

    st.markdown("### Tekrarlar ve istatistik")
    fbx = go.Figure()
    d7 = df[np.isclose(df.gun, 7)]
    for g, v in GROUPS.items():
        fbx.add_trace(go.Box(y=d7[d7.grup == g].alan, name=v["ad"], marker_color=v["renk"], boxpoints="all", jitter=.5, pointpos=0))
    fbx.update_layout(yaxis_title="7. gün koloni alanı (mm²)", showlegend=False)
    chart(style(fbx, 400))
    explain("Kutu grafiği", "Her nokta bir kâğıt örneğidir (5 tekrar). Kutular birbirinden ayrışıyorsa gruplar arasında gerçek bir fark olma ihtimali yüksektir.")
    groups7 = [d7[d7.grup == g].alan.values for g in GROUPS]
    if stats and all(len(x) > 1 for x in groups7):
        F, p = stats.f_oneway(*groups7)
        c1, c2 = st.columns(2)
        c1.metric("Tek yönlü ANOVA (F)", tr(F, 1))
        c2.metric("p değeri", "< 0,001" if p < 0.001 else tr(p, 3), "anlamlı fark" if p < 0.05 else "anlamlı fark yok")
        explain("ANOVA", "Beş grubun ortalamaları arasında tesadüfle açıklanamayacak fark olup olmadığını sınar. p < 0,05 ise fark anlamlıdır. "
                "Hangi gruplar arasında olduğunu bulmak için raporda Tukey testi eklenebilir.")
    st.download_button("Tüm verileri CSV indir", df.assign(veri_turu="SUNİ" if is_sim else ("KARMA (suni satır içerir)" if has_syn else "GERÇEK")).to_csv(index=False).encode("utf-8"), "murekkep_verisi.csv", "text/csv")

# ---------- HESAPLAYICI
with t4:
    st.markdown("### İnhibisyon hesaplayıcı")
    st.latex(r"\text{İnhibisyon (\%)}=\frac{\text{Kontrol koloni alanı}-\text{Deney grubu koloni alanı}}{\text{Kontrol koloni alanı}}\times100")
    a, b = st.columns(2)
    kon = a.number_input("Kontrol koloni alanı (mm²)", 1.0, 2500.0, float(round(P.loc["K1", 7.0])), 10.0)
    dey = b.number_input("Deney grubu koloni alanı (mm²)", 0.0, 2500.0, float(round(P.loc["D1", 7.0])), 10.0)
    val = (kon - dey) / kon * 100
    fg = go.Figure(go.Indicator(mode="gauge+number", value=val, number=dict(suffix=" %", font=dict(family="Spectral", color=GOLD)),
                                gauge=dict(axis=dict(range=[-20, 100], tickcolor=MUTED), bar=dict(color=GOLD), bgcolor=INK2,
                                           steps=[dict(range=[-20, 30], color="rgba(194,69,94,.25)"), dict(range=[30, 70], color="rgba(201,162,75,.2)"),
                                                  dict(range=[70, 100], color="rgba(127,176,105,.25)")])))
    chart(style(fg, 320))
    explain("Gösterge", "İbre inhibisyon yüzdesini gösterir. Kırmızı bölge zayıf, sarı orta, yeşil güçlü engellemedir. "
            "Eşikler yorum kolaylığı içindir, bilimsel sınır değildir.")

# ---------- RAPOR
with t5:
    st.markdown("### TÜBİTAK 2204 rapor ilerlemesi")
    items = ["Amaç: kültürel miras reçetelerinin koruma mekanizması", "Yöntem: reçete standardı, nem odası, ImageJ analizi",
             "Bulgular: tablolar, günlük fotoğraflar, inhibisyon yüzdeleri", "Sonuç ve tartışma: tanen etkisinin biyokimyasal açıklaması",
             "Öneriler: biyokaplama cümlesi eklendi", "Kaynakça APA formatında", "Veri kaynağı beyanı: suni veri kullanıldıysa raporda açıkça yazıldı", "Danışman öğretmen incelemesi"]
    done = sum(st.checkbox(x, key=f"r{i}") for i, x in enumerate(items))
    st.progress(done / len(items), text=f"{done} / {len(items)} tamamlandı")
    st.markdown('<div class="note">Öneriler bölümüne ekle: elde edilen ekstraktlar yalnızca el yazması restorasyonunda değil, '
                'gıda ambalajı olarak kullanılan selülozik kartonların küflenmesini önlemek için kimyasal koruyuculara alternatif biyokaplama '
                'olarak da kullanılabilir.</div>', unsafe_allow_html=True)
    explain("Rapor listesi", "Başlıklar planın 9. gün adımlarından alındı. İşaretlediklerin bu oturumda saklanır, sayfayı yenilersen sıfırlanır.")


# =====================================================================
#  EK MODÜLLER
# =====================================================================
def _overlay(a, mask, kenar):
    from PIL import Image, ImageDraw
    out = a.copy()
    try:
        from scipy import ndimage as ndi
        edge = mask & ~ndi.binary_erosion(mask, iterations=2)
    except Exception:
        edge = mask
    out[mask] = out[mask] * .8 + np.array([255, 60, 90]) * .2
    out[edge] = [255, 220, 60]
    im = Image.fromarray(out.astype(np.uint8))
    d = ImageDraw.Draw(im)
    W, H = im.size
    L = 10 / kenar * W
    x0, y0 = int(W * .04), int(H * .95)
    d.rectangle([x0, y0 - 5, x0 + L, y0], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((x0, y0 - 20), "10 mm", fill=(255, 255, 255))
    return np.asarray(im)


def _norm(a):
    try:
        from scipy import ndimage as ndi
        lum = a.mean(2)
        bg = ndi.gaussian_filter(lum, sigma=max(a.shape[:2]) / 6)
        return np.clip(a * (np.median(lum) / np.maximum(bg, 1))[..., None], 0, 255)
    except Exception:
        return a


def analiz(a_):
    mrg = int(min(a_.shape[:2]) * .03)
    ref = np.median(a_[mrg:-mrg, mrg:-mrg].reshape(-1, 3), axis=0)
    if modu.startswith("Renk"):
        mask = np.sqrt(((a_ - ref) ** 2).sum(2)) > sens * 3
    elif modu.startswith("Açık"):
        mask = a_.mean(2) > ref.mean() + sens * 2
    else:
        mask = (a_[..., 1] > a_[..., 0] + sens / 2) & (a_[..., 1] > a_[..., 2] + sens / 2)
    mask[:mrg] = mask[-mrg:] = False
    mask[:, :mrg] = mask[:, -mrg:] = False
    try:
        from scipy import ndimage as ndi
        mask = ndi.binary_opening(mask, iterations=2)
    except Exception:
        pass
    return mask, float(mask.sum() / ((a_.shape[1] / kenar) * (a_.shape[0] / kenar)))


def img(x, **kw):
    try:
        st.image(x, width="stretch", **kw)
    except TypeError:
        st.image(x, use_container_width=True, **kw)


def blob(cx, cy, r, seed, amp, n=72):
    R = np.random.default_rng(seed)
    p = R.uniform(0, 6.28, 3)
    a = np.linspace(0, 2 * np.pi, n)
    k = 1 + amp * (.5 * np.sin(3 * a + p[0]) + .3 * np.sin(5 * a + p[1]) + .2 * np.sin(9 * a + p[2]))
    return cx + np.cos(a) * r * k, cy + np.sin(a) * r * k


def papers_fig(items, T):
    n = len(items)

    def frame_data(k):
        out = []
        for i, it in enumerate(items):
            x0, A = i * 60 + 25, float(it["A"][k])
            r = float(a2r(A))
            xs, ys, xs2, ys2 = [], [], [], []
            if r > .05:
                for j, (ox, oy) in enumerate(OFF):
                    x, y = blob(x0 + ox, 25 + oy, r * 1.05, it["seed"] + j, .1)
                    xs += list(np.clip(x, i * 60, i * 60 + 50)) + [np.nan]
                    ys += list(np.clip(y, 0, 50)) + [np.nan]
                    if A >= 300:
                        x, y = blob(x0 + ox, 25 + oy, r * .72, it["seed"] + 5 + j, .16)
                        xs2 += list(x) + [np.nan]
                        ys2 += list(y) + [np.nan]
            out.append(go.Scatter(x=xs, y=ys, fill="toself", mode="lines", line=dict(width=0), fillcolor="rgba(245,245,238,.8)", hoverinfo="skip"))
            out.append(go.Scatter(x=xs2, y=ys2, fill="toself", mode="lines", line=dict(width=0), fillcolor=it["spor"],
                                  opacity=min(1, (A - 300) / 600) if A >= 300 else 0, hoverinfo="skip"))
            out.append(go.Scatter(x=[x0], y=[-8], mode="text", text=[f"<b>{it['label']}</b><br>{tr(A)} mm²"], textfont=dict(color=PAPER, size=12), hoverinfo="skip"))
        return out
    fr = [go.Frame(name=f"{T[k]:g}", data=frame_data(k)) for k in range(len(T))]
    fig = go.Figure(data=frame_data(len(T) - 1), frames=fr)
    menu, sl = play_controls(fr, 80)
    fig.update_layout(updatemenus=menu, sliders=sl, showlegend=False,
                      shapes=[dict(type="rect", x0=i * 60, x1=i * 60 + 50, y0=0, y1=50, fillcolor=it["tint"], line=dict(color="rgba(0,0,0,.5)"), layer="below")
                              for i, it in enumerate(items)],
                      xaxis=dict(visible=False, range=[-4, n * 60 - 6]), yaxis=dict(visible=False, range=[-16, 54], scaleanchor="x"))
    return style(fig, 430)


def gstat(d):
    v = {g: df[(df.grup == g) & np.isclose(df.gun, d)].alan.values for g in GROUPS}
    return v


# ---------- HİKÂYE
STORY = {
    "D1": "Palamut meşesi üzerinde gal arısının oluşturduğu şişkinliktir. Tanen bakımından çok zengindir. Demir tuzlarıyla birleşince koyu "
          "bir mürekkep verir ve el yazması geleneğinde yüzyıllarca kullanılmıştır.",
    "D2": "Meyvenin kabuğu tanen ve ellajik asit kaynağıdır. Geleneksel boya ve mürekkep işlerinde, ayrıca halk hekimliğinde yer alan "
          "yaygın bir yan üründür.",
    "D3": "Yeşil kabuk, juglon adlı kahverengi pigmenti içerir. Kumaş, ahşap ve mürekkep boyamasında kullanılan, kolay bulunan bir doğal boyadır.",
}
with tH:
    st.markdown("### Reçetelerin hikâyesi")
    cs = st.columns(3)
    for col, gid in zip(cs, STORY):
        col.markdown(f'<div class="drops"><span style="background:{GROUPS[gid]["renk"]}"></span></div>', unsafe_allow_html=True)
        col.markdown(f"#### {GROUPS[gid]['ad']}\n*{GROUPS[gid]['alt']}*\n\n{STORY[gid]}")
    st.markdown('<div class="note"><b>Zaç notu:</b> Geleneksel mazı mürekkebi demir sülfat (zaç) ile yapılır ve zamanla kâğıdı yiyebilir. '
                'Bu projede yalnızca bitki ekstraktı test edilir. Osmanlı hat sanatında is (kurum) mürekkebi de çok yaygındı. '
                'Hangi reçetenin hangi dönemde kullanıldığını raporda kaynakla doğrula.</div>', unsafe_allow_html=True)
    explain("Kültürel miras bağlantısı", "Proje yalnızca bir küf deneyi değildir. Ustadan çırağa aktarılan reçetelerin bilimsel dayanağını sınar. "
            "Bu, jüri için projenin somut olmayan kültürel miras boyutudur.")

# ---------- YAKINLAŞTIRMA VE YARIŞ
with tK:
    st.markdown("### Yan yana karşılaştırma ve yakınlaştırma")
    mod = st.radio("Mod", ["İki grubu yarıştır", "Bir grubun 5 tekrarı"], horizontal=True)
    Tl = list(Mf.index)
    ad = {g: v["ad"] for g, v in GROUPS.items()}
    if mod.startswith("İki"):
        a, b = st.columns(2)
        g1 = a.selectbox("Birinci grup", list(GROUPS), 0, format_func=ad.get)
        g2 = b.selectbox("İkinci grup", list(GROUPS), 2, format_func=ad.get)
        items = [dict(label=ad[g], tint=GROUPS[g]["tint"], spor=GROUPS[g]["spor"], A=Mf[g].values, seed=3 + i) for i, g in enumerate([g1, g2])]
        k1_, k2_ = Mf[g1].iloc[-1], Mf[g2].iloc[-1]
        st.metric(f"{ad[g2]}, {ad[g1]} grubuna göre", f"%{tr((k1_ - k2_) / k1_ * 100 if k1_ else 0, 1)} daha az alan", "7. gün ortalaması")
    else:
        g1 = st.selectbox("Grup", list(GROUPS), 2, format_func=ad.get)
        R = df[df.grup == g1].pivot(index="gun", columns="tekrar", values="alan").reindex(Tl).fillna(0)
        items = [dict(label=f"Tekrar {c}", tint=GROUPS[g1]["tint"], spor=GROUPS[g1]["spor"], A=R[c].values, seed=int(c) * 7) for c in R.columns]
    chart(papers_fig(items, Tl))
    explain("Kâğıt animasyonu", "Her kare 5×5 cm'lik bir kâğıttır. Oynat'a basınca günler ilerler. "
            "Tekrar modunda aynı reçetenin 5 kâğıdı arasındaki doğal değişkenlik görünür. Tekrarlar birbirine ne kadar benziyorsa deney o kadar güvenilirdir.")

# ---------- FOTOĞRAF ANALİZİ
with tF:
    st.markdown("### Fotoğraftan otomatik alan analizi")
    up_i = st.file_uploader("Kâğıt fotoğrafı (5×5 cm'e kırpılmış, üstten, sabit ışık)", type=["jpg", "jpeg", "png"])
    if up_i is None:
        with st.expander("Telefon kamerasıyla çek"):
            up_i = st.camera_input("Fotoğraf çek")
    c1, c2 = st.columns(2)
    modu = c1.radio("Algılama", ["Renk sapması (önerilen)", "Açık renkli miselyum", "Yeşil sporlar"], horizontal=True)
    sens = c2.slider("Duyarlılık (düşük = daha çok alan)", 5, 60, 25)
    c3 = st.columns(2)
    norm = c3[0].checkbox("Işık gradyanını düzelt", True)
    kenar = c3[1].number_input("Kırpılmış kâğıt kenarı (mm)", 10.0, 200.0, 50.0, 1.0)
    if up_i:
        from PIL import Image
        im = Image.open(up_i).convert("RGB")
        im.thumbnail((900, 900))
        a_ = np.asarray(im).astype(float)
        if norm:
            a_ = _norm(a_)
        mrg = int(min(a_.shape[:2]) * .03)
        ref = np.median(a_[mrg:-mrg, mrg:-mrg].reshape(-1, 3), axis=0)
        if modu.startswith("Renk"):
            mask = np.sqrt(((a_ - ref) ** 2).sum(2)) > sens * 3
        elif modu.startswith("Açık"):
            mask = a_.mean(2) > ref.mean() + sens * 2
        else:
            mask = (a_[..., 1] > a_[..., 0] + sens / 2) & (a_[..., 1] > a_[..., 2] + sens / 2)
        mask[:mrg], mask[-mrg:], mask[:, :mrg], mask[:, -mrg:] = False, False, False, False
        try:
            from scipy import ndimage as ndi
            mask = ndi.binary_opening(mask, iterations=2)
        except Exception:
            pass
        cov = mask.mean()
        alan_foto = mask.sum() / ((a_.shape[1] / kenar) * (a_.shape[0] / kenar))
        ov = _overlay(a_, mask, kenar)
        x1, x2 = st.columns(2)
        with x1:
            img(im, caption="Orijinal")
        with x2:
            img(ov.astype(np.uint8), caption="Algılanan küf: sarı kontur, 10 mm ölçek çubuğu")
        m1, m2 = st.columns(2)
        m1.metric("Kâğıdı kaplama", f"%{tr(cov * 100, 1)}")
        m2.metric("Tahmini alan", f"{tr(alan_foto)} mm²")
        if modu.startswith("Renk"):
            dist = np.sqrt(((a_ - ref) ** 2).sum(2))[mrg:-mrg, mrg:-mrg].ravel()
            fh_ = go.Figure(go.Histogram(x=dist, nbinsx=60, marker_color=MUTED))
            fh_.add_vline(x=sens * 3, line=dict(color=POM, width=2), annotation_text="Eşik")
            fh_.update_layout(xaxis_title="Kâğıt rengine uzaklık", yaxis_title="Piksel sayısı (log)", yaxis_type="log", showlegend=False)
            chart(style(fh_, 300))
            explain("Eşik histogramı", "Pikseller kâğıt rengine uzaklıklarına göre sayılır. Büyük tepe temiz kâğıttır, sağdaki kuyruk küftür. Eşik çizgisi kuyruğun başladığı yere denk gelmeli. "
                    "Çizgiyi bu ayrımın en net olduğu yere sürgüyle çek, ayarı raporda belirt.")
        st.markdown("**Günlüğe ekle**")
        q = st.columns(4)
        fg_, fr_, fd_ = q[0].selectbox("Grup", list(GROUPS), format_func=ad.get, key="fg"), q[1].number_input("Tekrar", 1, 5, 1, key="fr"), q[2].number_input("Gün", 3, 7, 3, key="fd")
        if q[3].button("Günlüğe kaydet"):
            add_log(grup=fg_, tekrar=int(fr_), gun=float(fd_), cap_en=np.nan, cap_dar=np.nan, alan=round(alan_foto, 1), sporlanma=False)
            st.success("Kayıt eklendi.")
    else:
        st.info("Bir fotoğraf yükle. Kâğıdı 5×5 cm'ye kırp, ışığı ve mesafeyi her gün aynı tut.")
    explain("Nasıl çalışır?", "Kâğıdın medyan rengi referans alınır. Bu renkten belirgin sapan pikseller küf sayılır, kırmızıyla boyanır. "
            "Küf piksel oranı 2500 mm² ile çarpılıp alan bulunur. Duyarlılık sürgüsünü, kırmızı bölge gözle gördüğün küfle örtüşene kadar ayarla. "
            "Bu ImageJ eşiklemesinin basit bir karşılığıdır, raporda yöntemi bu şekilde belirt.")

# ---------- İSTATİSTİK
with tS:
    st.markdown("### Gelişmiş istatistik")
    if stats is None:
        st.warning("Bu sekme için scipy gerekir: pip install scipy")
    else:
        dgun = st.select_slider("Analiz günü", DAYS[1:], 7.0, format_func=lambda x: f"{int(x)}. gün")
        V = gstat(dgun)
        vals = [V[g] for g in GROUPS]
        names_ = [ad[g] for g in GROUPS]
        sh = [stats.shapiro(v).pvalue if len(v) >= 3 and np.ptp(v) > 0 else np.nan for v in vals]
        lev = stats.levene(*vals).pvalue
        normal = bool(np.nanmin(sh) > .05) and lev > .05
        c1, c2, c3 = st.columns(3)
        c1.metric("Normallik (en düşük p)", tr(np.nanmin(sh), 3))
        c2.metric("Varyans eşitliği (Levene p)", tr(lev, 3))
        c3.metric("Seçilen test", "ANOVA + Tukey" if normal else "Kruskal-Wallis + Mann-Whitney")
        explain("Test seçimi", "ANOVA normal dağılım ve eşit varyans ister. 5 tekrarla bu varsayımlar bozulabilir. Bozulursa uygulama sıralamaya dayanan "
                "Kruskal-Wallis testine geçer ve ikili karşılaştırmalarda Bonferroni düzeltmesi uygular.")
        k = len(vals)
        pm = np.ones((k, k))
        if normal:
            gl = stats.f_oneway(*vals).pvalue
            pm = np.array(stats.tukey_hsd(*vals).pvalue)
        else:
            gl = stats.kruskal(*vals).pvalue
            for i in range(k):
                for j in range(i + 1, k):
                    pm[i, j] = pm[j, i] = min(1, stats.mannwhitneyu(vals[i], vals[j]).pvalue * k * (k - 1) / 2)
        st.metric("Genel test p değeri", "< 0,001" if gl < .001 else tr(gl, 3), "gruplar arasında anlamlı fark var" if gl < .05 else "anlamlı fark yok")
        z = -np.log10(np.clip(pm, 1e-6, 1))
        fh = go.Figure(go.Heatmap(z=z, x=names_, y=names_, colorscale=[[0, INK2], [.5, "#5A4A2A"], [1, GOLD]], zmin=0, zmax=4,
                                  text=[[("—" if i == j else ("<0,001" if pm[i, j] < .001 else tr(pm[i, j], 3))) for j in range(k)] for i in range(k)],
                                  texttemplate="%{text}", showscale=False, hovertemplate="%{y} / %{x}<br>p = %{text}<extra></extra>"))
        fh.update_yaxes(autorange="reversed")
        chart(style(fh, 420))
        explain("İkili karşılaştırma ısı haritası", "Her hücre iki grup arasındaki düzeltilmiş p değeridir. Parlak altın hücreler anlamlı farkı (p < 0,05) gösterir. "
                "Örneğin meşe mazısı ile negatif kontrol arasındaki hücre parlaksa fark tesadüf değildir.")
        rows = []
        for g in GROUPS:
            if g == "K1":
                continue
            x, y = V[g], V["K1"]
            sp = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
            hg = (x.mean() - y.mean()) / sp * (1 - 3 / (4 * (len(x) + len(y)) - 9)) if sp > 0 else np.nan
            yor = "çok büyük" if abs(hg) >= 1.2 else "büyük" if abs(hg) >= .8 else "orta" if abs(hg) >= .5 else "küçük"
            rows.append({"Grup": ad[g], "Ortalama fark (mm²)": round(x.mean() - y.mean()), "Hedges g": round(hg, 2), "Etki": yor})
        table(pd.DataFrame(rows), hide_index=True)
        explain("Etki büyüklüğü", "p değeri farkın var olup olmadığını, Hedges g farkın ne kadar büyük olduğunu söyler. "
                "|g| 0,8'in üstü büyük etkidir. Jüri, 'anlamlı' demenin yanında 'ne kadar büyük' sorusunun cevabını da görmek ister.")

# ---------- pH VE DOZ-YANIT
with tP:
    st.markdown("### pH, renk ve doz-yanıt")
    if "ph" not in st.session_state:
        rg = np.random.default_rng(5)
        base = {"K1": (6.6, 82), "K2": (7.4, 24), "D1": (3.3, 30), "D2": (3.7, 42), "D3": (4.5, 36), "K3": (3.5, 84)}
        st.session_state.ph = pd.DataFrame([dict(grup=g, tekrar=r, pH=round(base[g][0] + rg.normal(0, .08), 2), L=round(base[g][1] + rg.normal(0, 2), 1))
                                            for g in GROUPS for r in range(1, 6)])
    st.markdown('<div class="sim">Tablodaki başlangıç pH ve renk (L*) değerleri SUNİDİR (örnek veri). Pusula veya pH kâğıdıyla ölçtüğün değerleri tabloya yaz.</div>', unsafe_allow_html=True)
    st.session_state.ph = st.data_editor(st.session_state.ph, hide_index=True, key="phed", column_config={"grup": st.column_config.SelectboxColumn(options=list(GROUPS))})
    explain("pH ve renk tablosu", "pH, her mürekkebin asitliğidir. L* ise kâğıdın açıklığıdır (0 siyah, 100 beyaz). "
            "Koyu kâğıtta küf alanını ayırmak zorlaşır, bu yüzden L* değeri fotoğraf analizinin güvenilirliğini yorumlamanı sağlar.")
    ph = st.session_state.ph.groupby("grup").pH.mean()
    inh = {g: inhib(g, 7.0) for g in GROUPS}
    xs = [ph[g] for g in GROUPS if g in ph.index]
    ys = [inh[g] for g in GROUPS if g in ph.index]
    fs = go.Figure(go.Scatter(x=xs, y=ys, mode="markers+text", text=[ad[g] for g in GROUPS if g in ph.index], textposition="top center",
                              marker=dict(size=18, color=[GROUPS[g]["renk"] for g in GROUPS if g in ph.index])))
    if len(xs) > 2:
        cf = np.polyfit(xs, ys, 1)
        fs.add_trace(go.Scatter(x=[min(xs), max(xs)], y=np.polyval(cf, [min(xs), max(xs)]), mode="lines", line=dict(color=MUTED, dash="dot")))
        rr = np.corrcoef(xs, ys)[0, 1]
        st.metric("pH ile inhibisyon korelasyonu (r)", tr(rr, 2), "asit arttıkça inhibisyon artıyor" if rr < -.5 else "belirgin ilişki yok")
    fs.update_layout(xaxis_title="Ortalama pH", yaxis_title="7. gün inhibisyon (%)", showlegend=False, yaxis_range=[-15, 115])
    chart(style(fs, 400))
    explain("pH ve inhibisyon", "Bitkisel mürekkepler asidiktir. Küf azalıyorsa bunun nedeni tanen mi, yoksa yalnızca asitlik mi? Korelasyon bunu ayıramaz. "
            "Ayırmak için ek bir kontrol (K3) önerilir: pH'ı mazı mürekkebine ayarlanmış, bitki içermeyen asitli su + Arap zamkı.")
    st.markdown("#### Doz-yanıt modeli")
    st.caption("Model: Hill denklemi, eğim n = 1,5. Her bitkinin EC50 değeri, 20 g'daki gözlenen 7. gün inhibisyonuna uydurulur. Ek deney yapılana kadar tahmindir.")
    nh = 1.5
    dz = np.linspace(0, 40, 81)
    ec = {g: 20 * (100 / min(max(inh[g], 1), 99) - 1) ** (1 / nh) for g in ["D1", "D2", "D3"]}
    hill = lambda g, d: 100 * d ** nh / (ec[g] ** nh + d ** nh)
    fr = [go.Frame(name=str(int(dz[k])), data=[go.Scatter(x=dz[:k + 1], y=hill(g, dz[:k + 1])) for g in ec]) for k in range(2, 81, 4)]
    fd = go.Figure(data=[go.Scatter(x=dz, y=hill(g, dz), name=ad[g], line=dict(color=GROUPS[g]["renk"], width=3)) for g in ec], frames=fr)
    for dd in (10, 20, 30):
        fd.add_vline(x=dd, line=dict(color="rgba(233,228,212,.25)", dash="dot"))
    mn, sl2 = play_controls(fr, 70, prefix="Doz (g) ")
    fd.update_layout(updatemenus=mn, sliders=sl2, xaxis_title="Bitki miktarı (g / 100 ml)", yaxis=dict(title="Tahmini inhibisyon (%)", range=[0, 105]))
    chart(style(fd, 440))
    explain("Doz-yanıt eğrisi", "Daha çok bitki daha çok inhibisyon verir ama bir noktadan sonra kazanç azalır. "
            "10, 20 ve 30 g ile gerçek deney yaparsan bu eğriyi ölçümle doğrularsın. Bu, projeyi gözlemden mekanizma anlayışına taşır.")
    table(pd.DataFrame([{"Bitki": ad[g], "EC50 (g/100 ml)": round(ec[g], 1), "10 g (%)": round(hill(g, 10)), "20 g (%)": round(hill(g, 20)), "30 g (%)": round(hill(g, 30))} for g in ec]), hide_index=True)
    explain("EC50", "EC50, inhibisyonu %50'ye çıkaran bitki miktarıdır. Küçük EC50, bitkinin daha güçlü olduğu anlamına gelir.")

# ---------- BİYOKAPLAMA
with tB:
    st.markdown("### Biyokaplama senaryosu: selülozik karton")
    st.markdown('<div class="sim">Senaryo modelidir. Deney verisiyle doğrulanmamıştır ve gıda güvenliği testi yerine geçmez.</div>', unsafe_allow_html=True)
    hz = st.slider("Ortam nemi ve sıcaklığı (küf hız çarpanı)", .6, 1.6, 1.0, .1)
    Tt = np.arange(2, 20.01, .5)

    def crv(g):
        p = GROUPS[g]
        return r2a(p["v"] * hz * np.clip(Tt - 2 - p["lag"], 0, None))
    CR = {g: crv(g) for g in GROUPS}
    thr = PAPER_MM2 * .10

    def tt(g):
        w = np.where(CR[g] >= thr)[0]
        return float(Tt[w[0]]) if len(w) else None
    cc = st.columns(4)
    t_ref = tt("K1")
    for col, g in zip(cc, ["K2", "D1", "D2", "D3"]):
        v = tt(g)
        col.metric(ad[g], f"{tr(v, 1)}. gün" if v else "> 20 gün", f"+{tr(v - t_ref, 1)} gün" if v and t_ref else "uzun koruma")
    fr = [go.Frame(name=f"{Tt[k]:g}", data=[go.Scatter(x=Tt[:k + 1], y=CR[g][:k + 1] / PAPER_MM2 * 100) for g in GROUPS]) for k in range(1, len(Tt), 2)]
    fk = go.Figure(data=[go.Scatter(x=Tt, y=CR[g] / PAPER_MM2 * 100, name=ad[g], line=dict(color=GROUPS[g]["renk"], width=3)) for g in GROUPS], frames=fr)
    fk.add_hline(y=10, line=dict(color=POM, dash="dot"), annotation_text="Kabul edilemez küf: %10")
    mk, sk = play_controls(fr, 80)
    fk.update_layout(updatemenus=mk, sliders=sk, xaxis_title="Gün", yaxis=dict(title="Karton yüzeyi küf kaplaması (%)", range=[0, 100]))
    chart(style(fk, 450))
    explain("Raf ömrü senaryosu", "Karton yüzeyinin %10'unu küf kapladığında ürün bozulmuş sayılır. Bu eşiğe ulaşma günü 'raf ömrü' kabul edilir. "
            "Rakamlar grup parametrelerinden türetilen bir tahmindir. Raporda, bu bölümü gelecek çalışma olarak sun.")

# ---------- GÜNLÜK KAYIT
with tG:
    st.markdown("### Günlük veri girişi")
    n_ = len(st.session_state.log)
    NT = 25 * len(GROUPS)
    st.progress(min(n_ / NT, 1.0), text=f"{n_} / {NT} ölçüm girildi ({len(GROUPS)} grup × 5 tekrar × 5 gün)")
    with st.form("kayit", clear_on_submit=False):
        q = st.columns(4)
        lg = q[0].selectbox("Grup", list(GROUPS), format_func=ad.get)
        lt = q[1].number_input("Tekrar", 1, 5, 1)
        ld = q[2].number_input("Gün", 3, 7, 3)
        lsp = q[3].checkbox("Sporlanma var")
        q = st.columns(3)
        ce, cd = q[0].number_input("En geniş çap (mm)", 0.0, 60.0, 0.0, .5), q[1].number_input("En dar çap (mm)", 0.0, 60.0, 0.0, .5)
        al = q[2].number_input("Alan (mm²), 0 ise çaplardan hesaplanır", 0.0, 2500.0, 0.0, 5.0)
        if st.form_submit_button("Kaydet"):
            add_log(grup=lg, tekrar=int(lt), gun=float(ld), cap_en=ce, cap_dar=cd, alan=al if al > 0 else round(np.pi / 4 * ce * cd, 1), sporlanma=lsp)
            st.success("Kaydedildi.")
    L_ = st.session_state.log
    if len(L_):
        cnt = L_.assign(gun=L_.gun.astype(int)).pivot_table(index="grup", columns="gun", values="alan", aggfunc="count").reindex(index=list(GROUPS)).fillna(0)
        fcnt = go.Figure(go.Heatmap(z=cnt.values, x=[f"Gün {c}" for c in cnt.columns], y=[ad[g] for g in cnt.index], zmin=0, zmax=5, colorscale=[[0, INK2], [1, MOLD]],
                                    text=cnt.values.astype(int), texttemplate="%{text}/5", showscale=False))
        fcnt.update_yaxes(autorange="reversed")
        chart(style(fcnt, 330))
        explain("Tamamlanma haritası", "Her hücre o grup ve günde kaç tekrarın girildiğini gösterir. Hepsi yeşil ve 5/5 olunca analiz tamamdır. "
                "Veri kaynağını kenar çubuğundan 'Günlük kayıtlarım' yaparsan tüm grafikler bu veriyle çizilir.")
        ed = st.data_editor(L_, num_rows="dynamic", hide_index=True, key="loged")
        if st.button("Düzenlemeleri kaydet"):
            st.session_state.log = ed
            _save(ed, LOG_PATH)
            st.success("Güncellendi.")
        st.download_button("Kayıtları CSV indir", L_.to_csv(index=False).encode("utf-8"), "deney_kayitlari.csv", "text/csv")
    explain("Günlük kayıt", "Ölçümleri her gün aynı saatte gir. Bulutta kayıtlar yalnızca oturum boyunca tutulur. Sekmeyi kapatmadan önce kenar çubuğundan yedeği indir.")


# ---------- RAPOR ÇIKTISI VE KAYNAKÇA
def beyan_metni():
    if not has_syn:
        return ""
    if is_sim:
        p = "; ".join(f"{v['ad']}: gecikme={v['lag']} gün, hız={v['v']} mm/gün, çimlenmeme olasılığı={v['pf']}" for v in GROUPS.values())
        cal_ = st.session_state.get("calib")
        par = (f"Parametreler negatif kontrol pilot ölçümüyle kalibre edilmiştir (hız çarpanı {cal_['v_scale']:.2f}, gecikme kayması {cal_['lag_shift']:+.2f} gün); gruplar arası göreli etkiler varsayımdır. "
               if cal_ else "Parametreler varsayımdır, literatürden ya da ölçümden türetilmemiştir. ")
        return ("Bu çalışmadaki koloni alanı verileri gerçek deneyden elde edilmemiş, suni (sentetik) veridir. Her kâğıtta üç spor damlası olduğu varsayılmış, "
                "her damlanın kolonisi gecikme süresinden sonra sabit radyal hızla (r = v × (t − 2 − gecikme)) büyütülmüş, koloniler birleştirilmiş ve 5×5 cm "
                f"kâğıt kenarında kesilmiştir. Grup parametreleri: {p}. Tekrarlar arası değişkenlik log-normal gürültü (CV = {noise}), ölçüm hatası %4, "
                f"sıcaklık etkisi hız çarpanıyla (1 + 0,12 × (T − 23,5); T = {sicak} °C) eklenmiştir. Rastgelelik tohumu: {seed}. "
                + par + "pH ve renk tablosundaki başlangıç değerleri de örnektir. "
                "Veriler yazılımı ve analiz akışını göstermek için kullanılmıştır ve bilimsel bulgu olarak yorumlanamaz.")
    return ("Günlük kayıtlardaki 'veri_turu' sütunu SUNİ olan satırlar modelden üretilmiş sentetik veridir, GERÇEK olanlar ölçümdür. "
            "Suni satırlar bilimsel bulgu olarak yorumlanamaz. Raporu sunmadan önce suni satırları gerçek ölçümlerle değiştirin.")


def build_report():
    import io
    try:
        from docx import Document
        from docx.shared import Inches
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    best = max(["D1", "D2", "D3"], key=lambda g: inhib(g, 7.0))
    doc = Document()
    doc.add_heading("Geleneksel Anadolu Bitkisel Mürekkep Reçetelerinin Selülozik Yüzeylerde Fungal Kolonizasyon Üzerindeki İnhibisyon Etkisi", 0)
    if has_syn:
        doc.add_paragraph("UYARI: Bu taslak SUNİ (sentetik) verilerle üretilmiştir. Sunmadan önce gerçek ölçümlerinle yeniden oluştur.")
    doc.add_heading("Amaç", 1)
    doc.add_paragraph("Meşe mazısı, nar kabuğu ve ceviz kabuğu mürekkeplerinin selülozik kâğıtta küf gelişimini engelleme etkisini ölçmek ve "
                      "geleneksel reçetelerin biyolojik koruma potansiyelini göstermek.")
    doc.add_heading("Yöntem", 1)
    doc.add_paragraph("5 grup ve grup başına 5 tekrar (25 örnek) kullanıldı. Kâğıtlar mürekkeple kaplanıp 3 damla spor süspansiyonuyla aşılandı, "
                      "nemli kapalı kapta 22–25 °C'de karanlıkta 7 gün izlendi. Koloni alanı 3–7. günlerde fotoğraf ve piksel analiziyle ölçüldü. "
                      "İnhibisyon (%) = (Kontrol alanı − Deney alanı) / Kontrol alanı × 100. Test organizması ekmek veya limondan alınan karışık küf popülasyonudur, tür tayini yapılmamıştır.")
    if has_syn:
        doc.add_heading("Veri kaynağı beyanı (suni veri)", 1)
        doc.add_paragraph(beyan_metni())
    doc.add_heading("Bulgular", 1)
    t = doc.add_table(rows=1, cols=6)
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(["Grup"] + [f"Gün {int(d)}" for d in DAYS]):
        t.rows[0].cells[i].text = h
    for g in GROUPS:
        c_ = t.add_row().cells
        c_[0].text = ad[g]
        for i, d in enumerate(DAYS):
            c_[i + 1].text = f"{tr(P.loc[g, d])} ± {tr(S.loc[g, d])}"
    fig_, ax = plt.subplots(figsize=(7, 3.6))
    for g in GROUPS:
        sub = M[(M.grup == g) & (M.gun >= 3)]
        ax.plot(sub.gun, sub["mean"], label=ad[g], color=GROUPS[g]["renk"], lw=2)
    ax.set_xlabel("Gün")
    if has_syn:
        ax.text(.5, .5, "SUNİ VERİ", transform=ax.transAxes, alpha=.15, fontsize=34, ha="center", va="center", rotation=12)
    ax.set_ylabel("Koloni alanı (mm²)")
    ax.legend(fontsize=8)
    b1 = io.BytesIO()
    fig_.savefig(b1, format="png", dpi=160, bbox_inches="tight")
    plt.close(fig_)
    doc.add_picture(b1, width=Inches(6))
    fig_, ax = plt.subplots(figsize=(7, 3.2))
    ks = [g for g in GROUPS if g != "K1"]
    ax.bar([ad[g] for g in ks], [inhib(g, 7.0) for g in ks], color=[GROUPS[g]["renk"] for g in ks])
    ax.set_ylabel("7. gün inhibisyon (%)")
    if has_syn:
        ax.text(.5, .5, "SUNİ VERİ", transform=ax.transAxes, alpha=.15, fontsize=34, ha="center", va="center", rotation=12)
    b2 = io.BytesIO()
    fig_.savefig(b2, format="png", dpi=160, bbox_inches="tight")
    plt.close(fig_)
    doc.add_picture(b2, width=Inches(6))
    doc.add_heading("Sonuç ve tartışma", 1)
    doc.add_paragraph(("[SUNİ VERİ] " if has_syn else "") + f"7. günde en yüksek inhibisyon {ad[best]} grubunda (%{tr(inhib(best, 7.0), 1)}) görüldü. "
                      "Bu etkinin tanen ve fenolik bileşiklerle ilişkisi tartışılmalı; pH etkisi ayrı bir kontrolle ayrıştırılmalıdır.")
    doc.add_heading("Sınırlılıklar", 1)
    for t_ in ["Koloni alanı yüzey kolonizasyonunu ölçer. Selüloz bozunması (kütle kaybı, çekme dayanımı) bu çalışmada ölçülmemiştir veya yalnızca isteğe bağlı kütle kaybıyla desteklenmiştir.",
               "Tür tayini yapılmamıştır. Selülozu parçalayan türler (örneğin Chaetomium, Trichoderma) bulunmamış olabilir.",
               "Tek koşulda (22–25 °C, nem odası, 7 gün) çalışılmıştır. Spor yoğunluğu ve nem değiştirilmemiştir.",
               "Mürekkep asitliğinin etkisi, pH kontrol grubu (K3) olmadan tanen etkisinden ayrılamaz.",
               "Bulgular laboratuvar modelidir, tarihi eser konservasyonuna doğrudan genellenemez."]:
        doc.add_paragraph(t_, style="List Bullet")
    doc.add_heading("Öneriler", 1)
    doc.add_paragraph("Elde edilen bu doğal ekstraktlar, sadece el yazması restorasyonunda değil, günümüzde gıda ambalajı olarak kullanılan "
                      "selülozik kartonların küflenmesini önlemek için kimyasal koruyuculara alternatif biyokaplama olarak kullanılabilir.")
    doc.add_heading("Kaynakça", 1)
    for s_ in apa_list():
        doc.add_paragraph(s_)
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def apa_list():
    r = st.session_state.refs.dropna(subset=["Yazar"]).sort_values("Yazar")
    return [f"{x.Yazar} ({x['Yıl']}). {x['Başlık']}. {x['Kaynak']}." + (f" {x['Bağlantı']}" if pd.notna(x["Bağlantı"]) else "") for _, x in r.iterrows()]


with t5:
    st.markdown("### Otomatik rapor taslağı")
    if st.button("Word taslağını oluştur"):
        st.session_state.rep = build_report()
        if st.session_state.rep is None:
            st.error("pip install python-docx matplotlib komutunu çalıştır.")
    if st.session_state.get("rep"):
        st.download_button("Taslağı indir (.docx)", st.session_state.rep, "TUBITAK_2204_taslak.docx",
                           "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    explain("Rapor taslağı", "Seçili verilerle amaç, yöntem, bulgu tabloları, iki grafik, sonuç, öneriler ve kaynakça bölümlerini doldurur. "
            "Taslak iskelettir. Sonuç ve tartışma kısmını kendi yorumunla zenginleştir. Simülasyon verisiyle üretilirse belgenin başına uyarı eklenir.")
    st.markdown("### Kaynakça yöneticisi")
    st.session_state.refs = st.data_editor(st.session_state.refs, num_rows="dynamic", hide_index=True, key="refed")
    _save(st.session_state.refs, REF_PATH)
    lst = apa_list()
    if lst:
        st.markdown("\n\n".join(lst))
        st.download_button("Kaynakçayı indir (.txt)", "\n\n".join(lst).encode("utf-8"), "kaynakca.txt")
    explain("Kaynakça", "Yazar, yıl, başlık ve kaynağı gir. Liste APA düzeninde ve alfabetik sıralanır. Tabloya yazdığın her kaynağı kendin doğrula, uygulama kaynak uydurmaz. "
            "Başlangıç için Quercus infectoria, juglon ve punikalajinin antifungal etkisine dair makaleleri ara.")


# ---------- SUNİ VERİ: BEYAN VE ÜRETİM
with t0:
    with st.expander("Veri beyanı: suni veri nasıl üretildi?", expanded=has_syn):
        st.markdown("Bu projede gerçek deney sonuçları gelene kadar **suni (sentetik) veri** kullanılır. Veri, her grubun koloni alanını "
                    "üç spor damlasının radyal büyümesini ve birleşmesini taklit eden bir modelle üretir. Parametreler varsayımdır ve literatürden alınmamıştır.")
        table(pd.DataFrame([{"Grup": v["ad"], "Gecikme (gün)": v["lag"], "Radyal hız (mm/gün)": v["v"], "Çimlenmeme olasılığı": v["pf"]} for v in GROUPS.values()]), hide_index=True)
        st.text_area("Rapora yapıştırılacak veri beyanı", beyan_metni() or "Şu an yalnızca gerçek veri kullanılıyor, beyan gerekmiyor.", height=230)
        explain("Neden beyan ediyoruz?", "Suni veri yazılımı denemek ve analiz akışını göstermek için değerlidir. Ama deney sonucu gibi sunulursa bilimsel sahtecilik olur. "
                "Bu yüzden her grafikte filigran, her dışa aktarmada veri_turu sütunu ve raporda ayrı bir beyan bölümü bulunur.")

with tG:
    st.markdown("#### Suni veri")
    st.caption("Uygulamayı denemek için 125 ölçümü model verisiyle doldurur. Satırlar veri_turu = SUNİ olarak işaretlenir, gerçek satırların üzerine yazılmaz.")
    sc = st.columns(2)
    if sc[0].button("Suni veriyle doldur"):
        Lg = st.session_state.log
        have = set(zip(Lg.grup, Lg.tekrar.astype(int), Lg.gun.astype(float)))
        new = []
        for _, r_ in sim[np.isclose(sim.gun % 1, 0) & (sim.gun >= 3)].iterrows():
            if (r_.grup, int(r_.tekrar), float(r_.gun)) in have:
                continue
            A_ = float(r_.alan)
            en = 2 * np.sqrt(A_ / np.pi) * 1.1
            new.append(dict(grup=r_.grup, tekrar=int(r_.tekrar), gun=float(r_.gun), cap_en=round(en, 1), cap_dar=round(A_ / (np.pi / 4 * en), 1) if en > 0 else 0.0,
                            alan=round(A_, 1), sporlanma=bool(A_ >= 300), veri_turu="SUNİ"))
        st.session_state.log = pd.concat([Lg, pd.DataFrame(new)], ignore_index=True)
        _save(st.session_state.log, LOG_PATH)
        st.rerun()
    if sc[1].button("Suni satırları sil"):
        st.session_state.log = st.session_state.log[st.session_state.log.veri_turu != "SUNİ"]
        _save(st.session_state.log, LOG_PATH)
        st.rerun()
    explain("Suni veri düğmeleri", "Doldurunca kenar çubuğundan 'Günlük kayıtlarım'ı seçip tüm sekmeleri bu veriyle görebilirsin. Gerçek ölçümlerini girdikçe aynı grup, tekrar ve günün suni satırının "
            "yerini alması için önce suni satırları sil, sonra gerçek değeri gir.")


# ---------- KAPLAMA ISI HARİTASI
with t3:
    st.markdown("### Kaplama ısı haritası")
    Z = (P[DAYS].reindex(list(GROUPS)) / PAPER_MM2 * 100).values
    labs = [f"{int(d)}. gün" for d in DAYS]

    def hm(k):
        z = np.where(np.arange(len(DAYS))[None, :] < k, Z, np.nan)
        return [go.Heatmap(z=z, x=labs, y=[GROUPS[g]["ad"] for g in GROUPS], zmin=0, zmax=100, xgap=3, ygap=3,
                           colorscale=[[0, INK2], [.35, "#3E6B4B"], [.7, GOLD], [1, POM]],
                           text=[[("" if np.isnan(v) else f"%{v:.0f}") for v in row] for row in z], texttemplate="%{text}",
                           colorbar=dict(title="Kaplama %", thickness=10), hovertemplate="%{y}, %{x}<br>%{z:.1f}%<extra></extra>")]
    fh2 = [go.Frame(name=f"{DAYS[k - 1]:g}", data=hm(k)) for k in range(1, len(DAYS) + 1)]
    fz = go.Figure(data=hm(len(DAYS)), frames=fh2)
    mz, sz = play_controls(fh2, 900, 400)
    fz.update_layout(updatemenus=mz, sliders=sz)
    fz.update_yaxes(autorange="reversed")
    chart(style(fz, 380))
    explain("Kaplama ısı haritası", "Her hücre, grubun kâğıdının yüzde kaçının küfle kaplandığını gösterir. Koyu mavi temiz, yeşil az, sarı orta, kırmızı yoğun küf demektir. "
            "Oynat'a basınca günler soldan sağa dolar. Bitkisel mürekkeplerin satırlarında rengin gecikmesi koruyuculuğun görsel kanıtıdır.")


# =====================================================================
#  v3: PİLOT, GÜÇ, KÜFSÜZ KALMA, DENEY PLANI, JÜRİ HAZIRLIĞI
# =====================================================================
from plotly.subplots import make_subplots
import re


def kalici(key, path, cols, default=None):
    if key not in st.session_state:
        d0 = _read(path, cols)
        st.session_state[key] = default if (default is not None and d0.empty) else d0
    ed = st.data_editor(st.session_state[key], num_rows="dynamic", hide_index=True, key=key + "_ed")
    st.session_state[key] = ed
    _save(ed, path)
    return ed


# ---------- PİLOT VE GÜÇ
with tPL:
    st.markdown("### Pilot kalibrasyon sihirbazı")
    st.markdown('<div class="note">Gerçek deneyden önce 2–3 günlük küçük bir pilot yap: yalnızca negatif kontrol kâğıdını (K1) aşıla ve her gün koloni alanını ölç. '
                'Sihirbaz modelin hız ve gecikme değerlerini senin malzemene göre ayarlar.</div>', unsafe_allow_html=True)
    if "pilot" not in st.session_state:
        st.session_state.pilot = pd.DataFrame({"gun": [3.0, 4.0, 5.0], "alan_mm2": [np.nan] * 3})
    pe = st.data_editor(st.session_state.pilot, num_rows="dynamic", hide_index=True, key="piloted")
    st.session_state.pilot = pe
    pdz = pe.dropna()
    pdz = pdz[(pdz.alan_mm2 > 0) & (pdz.alan_mm2 < 2400)]
    if len(pdz) >= 2 and pdz.gun.nunique() >= 2:
        tt_, rr_ = pdz.gun.values - 2, a2r(pdz.alan_mm2.values)
        sl_, ic_ = np.polyfit(tt_, rr_, 1)
        if sl_ > 0:
            lag_f = -ic_ / sl_
            r2 = 1 - ((rr_ - (sl_ * tt_ + ic_)) ** 2).sum() / max(((rr_ - rr_.mean()) ** 2).sum(), 1e-9)
            vs, ls = sl_ / BASE["K1"][1], lag_f - BASE["K1"][0]
            c1, c2, c3 = st.columns(3)
            c1.metric("Radyal hız", f"{tr(sl_, 2)} mm/gün", f"modelde {BASE['K1'][1]}")
            c2.metric("Gecikme", f"{tr(lag_f, 2)} gün", f"modelde {BASE['K1'][0]}")
            c3.metric("Doğrusal uyum (R²)", tr(r2, 2))
            xs = np.linspace(2, 7, 60)
            fp = go.Figure()
            fp.add_trace(go.Scatter(x=xs, y=np.clip(BASE["K1"][1] * (xs - 2 - BASE["K1"][0]), 0, None), name="Model (varsayılan)", line=dict(color=MUTED, dash="dot")))
            fp.add_trace(go.Scatter(x=xs, y=np.clip(sl_ * (xs - 2) + ic_, 0, None), name="Pilot uyumu", line=dict(color=GOLD, width=3)))
            fp.add_trace(go.Scatter(x=pdz.gun, y=rr_, mode="markers", name="Pilot ölçümü", marker=dict(size=13, color=POM, line=dict(color=PAPER, width=1.5))))
            fp.update_layout(xaxis_title="Gün", yaxis_title="Koloni yarıçapı (mm)", hovermode="x unified")
            chart(style(fp, 380))
            explain("Pilot uyum grafiği", "Koloni büyüdükçe yarıçap neredeyse doğrusal artar. Noktalar senin ölçümün, altın çizgi onlara uydurulan doğrudur. "
                    "Çizginin eğimi radyal hız, günler eksenini kestiği nokta gecikme süresidir. Noktalar çizgiye yakınsa model senin malzemene iyi uyuyor demektir.")
            if st.button("Modele uygula"):
                st.session_state.calib = dict(v_scale=float(vs), lag_shift=float(ls))
                st.rerun()
        else:
            st.warning("Ölçümler zamanla artmıyor, kontrol et.")
    if st.session_state.get("calib"):
        st.success(f"Kalibrasyon aktif: hız çarpanı {st.session_state.calib['v_scale']:.2f}, gecikme kayması {st.session_state.calib['lag_shift']:+.2f} gün. Tüm gruplara orantılı uygulanır.")
        if st.button("Kalibrasyonu sıfırla"):
            st.session_state.calib = None
            st.rerun()

    st.markdown("### Güç analizi: kaç tekrar yeter?")
    if stats is None:
        st.warning("scipy gerekir: pip install scipy")
    else:
        V7 = gstat(7.0)
        sd_p = float(np.sqrt(np.mean([v.var(ddof=1) for v in V7.values()])))
        q1, q2 = st.columns(2)
        hedef = q1.select_slider("Hedef güç", [.7, .8, .9, .95], .8)
        carp = q2.slider("Gerçek etki, beklenenin kaçı olsun?", .3, 1.5, 1.0, .1)
        if sd_p <= 0:
            st.info("Gruplarda değişkenlik yok, güç hesaplanamıyor.")
        else:
            ns = np.arange(2, 31)

            def pw(n, d):
                dfree = 2 * n - 2
                tc = stats.t.ppf(.975, dfree)
                nc = d * np.sqrt(n / 2)
                return 1 - stats.nct.cdf(tc, dfree, nc) + stats.nct.cdf(-tc, dfree, nc)
            gl = [g for g in GROUPS if g != "K1"]
            cur = {g: pw(ns, abs(V7[g].mean() - V7["K1"].mean()) * carp / sd_p) for g in gl}
            need = {g: next((int(n) for n, p_ in zip(ns, cur[g]) if p_ >= hedef), None) for g in gl}
            st.session_state["gerekli_n"] = {ad[g]: need[g] for g in gl}
            mc = st.columns(len(gl))
            for col, g in zip(mc, gl):
                col.metric(ad[g], f"{need[g]} tekrar" if need[g] else "> 30 tekrar", "yeterli" if need[g] and need[g] <= 5 else "5 tekrar yetmez" if need[g] else "etki çok küçük")
            fr = [go.Frame(name=str(int(ns[k - 1])), data=[go.Scatter(x=ns[:k], y=cur[g][:k] * 100) for g in gl]) for k in range(1, len(ns) + 1)]
            fg_ = go.Figure(data=[go.Scatter(x=ns, y=cur[g] * 100, name=ad[g], line=dict(color=GROUPS[g]["renk"], width=3)) for g in gl], frames=fr)
            fg_.add_hline(y=hedef * 100, line=dict(color=POM, dash="dot"), annotation_text=f"Hedef %{int(hedef * 100)}")
            fg_.add_vline(x=5, line=dict(color=PAPER, dash="dot"), annotation_text="Planlanan: 5")
            mg, sg = play_controls(fr, 80, prefix="Tekrar sayısı ")
            fg_.update_layout(updatemenus=mg, sliders=sg, xaxis_title="Grup başına tekrar sayısı", yaxis=dict(title="İstatistiksel güç (%)", range=[0, 102]))
            chart(style(fg_, 440))
            explain("Güç eğrisi", "Güç, gerçekten var olan bir farkı yakalama olasılığıdır. Eğri hedef çizgisini kestiği yerde gereken tekrar sayısı görülür. "
                    "Etki küçüldükçe eğri yatıklaşır ve daha çok tekrar gerekir. 5 tekrar çizgisinin solunda kalan gruplar için farkı bulmak şansa bağlıdır. "
                    "Bu hesap şu anki verinin değişkenliğine dayanır, pilot yapınca gerçek değişkenlikle yenile.")

# ---------- KÜFSÜZ KALMA VE EK GÖSTERGELER
def event_table(thr):
    rows = []
    for (g, rep), d in df.groupby(["grup", "tekrar"]):
        d = d[d.gun.isin(DAYS)].sort_values("gun")
        hit = d[d.alan >= thr]
        rows.append((g, float(hit.gun.iloc[0]) if len(hit) else 7.0, int(len(hit) > 0)))
    return pd.DataFrame(rows, columns=["grup", "t", "e"])


def logrank(tab, gs):
    if stats is None or tab.e.sum() == 0:
        return np.nan
    O, E, Vv = np.zeros(len(gs)), np.zeros(len(gs)), np.zeros((len(gs), len(gs)))
    for t_ in sorted(tab[tab.e == 1].t.unique()):
        n = np.array([(tab[tab.grup == g].t >= t_).sum() for g in gs], float)
        d = np.array([((tab.grup == g) & (tab.t == t_) & (tab.e == 1)).sum() for g in gs], float)
        N, D = n.sum(), d.sum()
        if N < 2:
            continue
        O += d
        E += n * D / N
        Vv += D * (N - D) / (N - 1) * (np.diag(n) / N - np.outer(n, n) / N ** 2)
    z = (O - E)[:-1]
    chi = float(z @ np.linalg.pinv(Vv[:-1, :-1]) @ z)
    return float(1 - stats.chi2.cdf(chi, len(gs) - 1))


def per_rep():
    out = []
    for (g, rep), d in df.groupby(["grup", "tekrar"]):
        d = d[d.gun.isin(DAYS)].sort_values("gun")
        if len(d) < 2:
            continue
        t, a = d.gun.values, d.alan.values
        auc = float(((a[1:] + a[:-1]) / 2 * np.diff(t)).sum())
        rad, m = a2r(a), (a > 0) & (a < 2400)
        if m.sum() >= 2:
            hiz = float(np.polyfit(t[m], rad[m], 1)[0])
        elif m.sum() == 1:
            hiz = float(rad[m][0] / (t[m][0] - 2))
        else:
            hiz = 0.0 if a.max() == 0 else np.nan
        t10, hit = np.nan, np.where(a >= 250)[0]
        if len(hit):
            i = hit[0]
            t10 = float(t[i]) if i == 0 else float(t[i - 1] + (250 - a[i - 1]) / (a[i] - a[i - 1]) * (t[i] - t[i - 1]))
        out.append(dict(grup=g, tekrar=rep, hiz=hiz, auc=auc, t10=t10))
    return pd.DataFrame(out)


with tKM:
    st.markdown("### Küfsüz kalma eğrisi (Kaplan-Meier)")
    thr = st.slider("Küf 'görünür' sayılma eşiği (mm²)", 5, 500, 20, 5)
    tab = event_table(thr)
    grid = np.arange(2, 7.01, .1)

    def surv(g):
        d_ = tab[tab.grup == g]
        S_ = np.ones(len(grid))
        for t_ in sorted(d_[d_.e == 1].t.unique()):
            S_ = S_ * np.where(grid >= t_, 1 - ((d_.t == t_) & (d_.e == 1)).sum() / (d_.t >= t_).sum(), 1)
        return S_
    SV = {g: surv(g) for g in GROUPS}
    fr = [go.Frame(name=f"{grid[k - 1]:.1f}", data=[go.Scatter(x=grid[:k], y=SV[g][:k] * 100) for g in GROUPS]) for k in range(1, len(grid) + 1, 2)]
    fk_ = go.Figure(data=[go.Scatter(x=grid, y=SV[g] * 100, name=ad[g], line=dict(color=GROUPS[g]["renk"], width=3, shape="hv")) for g in GROUPS], frames=fr)
    mk_, sk_ = play_controls(fr, 60, prefix="Gün ")
    fk_.update_layout(updatemenus=mk_, sliders=sk_, hovermode="x unified", xaxis=dict(title="Gün", range=[2, 7.05]), yaxis=dict(title="Küfsüz kalan kâğıt (%)", range=[-3, 104]))
    chart(style(fk_, 450))
    explain("Küfsüz kalma eğrisi", "Her çizgi, kâğıtların yüzde kaçının o güne kadar küfsüz kaldığını gösterir. Eğri ne kadar yüksek ve uzun düz kalırsa koruma o kadar iyidir. "
            "Basamaklar, bir tekrarda ilk kez küf göründüğü ölçüm günüdür. Ölçümler günde bir yapıldığı için olay günü, küfün göründüğü ölçüm günü kabul edilir.")
    rows = []
    for g in GROUPS:
        t_g = tab[tab.grup == g]
        med = next((f"{x:.1f}. gün" for x, s_ in zip(grid, SV[g]) if s_ <= .5), "> 7 gün")
        p_g = np.nan if g == "K1" else logrank(tab[tab.grup.isin(["K1", g])], ["K1", g])
        rows.append({"Grup": ad[g], "Küf görünen tekrar": f"{int(t_g.e.sum())} / {len(t_g)}", "Ortanca küfsüz kalma": med,
                     "p (K1'e göre)": "—" if g == "K1" else ("< 0,001" if p_g < .001 else tr(p_g, 3)) if not np.isnan(p_g) else "hesaplanamadı"})
    table(pd.DataFrame(rows), hide_index=True)
    if stats is not None:
        pa = logrank(tab, list(GROUPS))
        st.metric("Genel log-rank testi p", "hesaplanamadı" if np.isnan(pa) else ("< 0,001" if pa < .001 else tr(pa, 3)), "gruplar farklı" if pa < .05 else "anlamlı fark yok")
    explain("Log-rank testi", "İki küfsüz kalma eğrisinin birbirinden farklı olup olmadığını sınar. p < 0,05 ise fark tesadüfle açıklanamaz. "
            "Tabloda her grup negatif kontrolle tek tek karşılaştırılmıştır, çoklu karşılaştırma düzeltmesi yapılmamıştır.")

    st.markdown("### Ek göstergeler")
    PR = per_rep()
    mt = [("hiz", "Radyal büyüme hızı (mm/gün)"), ("auc", "Eğri altı alan (mm²·gün)"), ("t10", "%10 kaplamaya ulaşma günü")]
    fb_ = make_subplots(rows=1, cols=3, subplot_titles=[m[1] for m in mt], horizontal_spacing=.08)
    for ci, (k_, _) in enumerate(mt, 1):
        for g in GROUPS:
            fb_.add_trace(go.Box(y=PR[PR.grup == g][k_], name=ad[g], marker_color=GROUPS[g]["renk"], boxpoints="all", jitter=.5, pointpos=0, showlegend=False), row=1, col=ci)
    fb_.update_annotations(font=dict(size=13, color=PAPER))
    fb_.update_xaxes(showticklabels=False)
    chart(style(fb_, 420))
    explain("Üç gösterge", "Radyal hız koloninin her gün kaç mm ilerlediğidir, bitkisel mürekkepte düşük olması beklenir. Eğri altı alan, küfün toplam yükünü tek sayıya indirir. "
            "%10 kaplama günü bir raf ömrü ölçüsüdür, o eşiğe hiç ulaşmayan kâğıtlar grafikte görünmez.")
    sm = PR.groupby("grup").agg(hiz=("hiz", "mean"), hiz_sd=("hiz", "std"), auc=("auc", "mean"), t10=("t10", "mean"), t10_n=("t10", "count")).reindex(list(GROUPS))
    table(pd.DataFrame({"Grup": [ad[g] for g in sm.index], "Hız (mm/gün)": [f"{tr(a, 1)} ± {tr(0 if np.isnan(b) else b, 1)}" for a, b in zip(sm.hiz, sm.hiz_sd)],
                        "Eğri altı alan": [tr(x) for x in sm.auc], "T10 (gün)": [tr(x, 1) if not np.isnan(x) else "—" for x in sm.t10],
                        "T10'a ulaşan": [f"{int(n)} / 5" for n in sm.t10_n]}), hide_index=True)
    explain("Gösterge tablosu", "Her satır grubun 5 tekrarının ortalamasıdır. 'T10'a ulaşan' sütunu, kaç kâğıdın %10 kaplamaya ulaştığını gösterir. Düşük sayı güçlü korumadır.")

# ---------- DENEY PLANI
with tPN:
    st.markdown("### Yerleşim ve etiket planı")
    rs = st.number_input("Karıştırma tohumu", 1, 9999, 7)
    cont = [(g, r) for g in GROUPS for r in range(1, 6)]
    nco = 5
    nro = int(np.ceil(len(cont) / nco))
    slot = np.random.default_rng(rs).permutation(len(cont))
    pos = lambda i: (i % nco, nro - 1 - i // nco)
    loc = lambda i: f"{chr(65 + i // nco)}{i % nco + 1}"

    def pts(sl_):
        xs_, ys_ = zip(*[pos(sl_[c]) for c in range(len(cont))])
        return [go.Scatter(x=xs_, y=ys_, mode="markers+text", text=[f"{g}-{r}" for g, r in cont], textfont=dict(color="#0F1B26", size=12),
                           marker=dict(symbol="square", size=54, color=[GROUPS[g]["renk"] for g, _ in cont], line=dict(color=PAPER, width=1.5)),
                           hovertext=[f"{ad[g]}, tekrar {r}, konum {loc(sl_[c])}" for c, (g, r) in enumerate(cont)], hoverinfo="text")]
    fr = [go.Frame(name="Gruplu", data=pts(np.arange(len(cont)))), go.Frame(name="Rastgele", data=pts(slot))]
    fy = go.Figure(data=pts(np.arange(len(cont))), frames=fr)
    my, sy = play_controls(fr, 1400, 900, prefix="Düzen: ")
    fy.update_layout(updatemenus=my, sliders=sy, showlegend=False, xaxis=dict(visible=False, range=[-.7, nco - .3]), yaxis=dict(visible=False, range=[-.7, nro - .3], scaleanchor="x"))
    chart(style(fy, 120 + 70 * nro))
    explain("Rastgele yerleşim", "Kaplar gruplu dizilirse ışık, ısı ve nem farkı bir grubu sistematik olarak etkiler. Oynat'a basınca kaplar rastgele dağılır, böylece yer farkı gruplara eşit paylaşılır. "
            "Aynı tohumla yerleşim her zaman aynı çıkar, tohumu not et.")
    plan = pd.DataFrame([{"Kap": f"{g}-{r}", "Grup": ad[g], "Raf konumu": loc(slot[c])} for c, (g, r) in enumerate(cont)])
    table(plan, hide_index=True)
    lab = "".join(f'<div class="e"><b>{g}-{r}</b><span>{ad[g]}</span><small>Konum {loc(slot[c])} · Aşılama: ___/___/____</small></div>' for c, (g, r) in enumerate(cont))
    html_lab = ('<!doctype html><html lang="tr"><meta charset="utf-8"><style>body{font-family:Arial,sans-serif;margin:12mm}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:6mm}'
                '.e{border:1.5px solid #222;border-radius:6px;padding:5mm;break-inside:avoid}.e b{font-size:22pt;display:block}.e span{font-size:12pt}.e small{display:block;margin-top:3mm;color:#444}'
                '</style><div class="g">' + lab + '</div></html>')
    d1, d2 = st.columns(2)
    d1.download_button("Etiketleri indir (yazdırılabilir)", html_lab.encode("utf-8"), "etiketler.html", "text/html")
    d2.download_button("Yerleşim tablosu (CSV)", plan.to_csv(index=False).encode("utf-8"), "yerlesim.csv", "text/csv")
    explain("Etiketler", "HTML dosyasını tarayıcıda açıp yazdır. Her kap için büyük etiket çıkar. Aşılama tarihini elle doldur.")

    st.markdown("### K3: pH kontrol kartı")
    st.markdown("""**Amaç:** Küfü azaltan şey tanen mi, yoksa yalnızca mürekkebin asitliği mi?

1. Meşe mazısı mürekkebinin pH değerini ölç.
2. Bitki içermeyen saf suyu, aynı pH'a gelene kadar damla damla sirke veya limon asidiyle asitleştir.
3. 100 ml'ye 5 g Arap zamkı ekle, kâğıtlara 0,5 ml sür ve diğer gruplarla aynı koşulda aşıla.
4. Kenar çubuğunda **K3: pH kontrol grubunu ekle** düğmesini aç.""")
    table(pd.DataFrame([{"Sonuç": "K3 küfü K1 kadar çok bırakır", "Yorum": "Etki asitlikten değil, bitki bileşiklerinden geliyor"},
                        {"Sonuç": "K3 küfü K1'den belirgin az bırakır", "Yorum": "Etkinin bir kısmı asitliğe bağlı"},
                        {"Sonuç": "K3 ile bitkisel mürekkep aynı", "Yorum": "Etki tamamen asitliğe bağlı, hipotez desteklenmez"}]), hide_index=True)
    explain("K3 yorumlama tablosu", "K3'ü sonuçla karşılaştırarak tanen etkisini asitlik etkisinden ayırırsın. Hangi sonuç çıkarsa çıksın değerlidir, çünkü hipotezi sağlam sınadığını gösterir.")

    st.markdown("### Reçete standardizasyon kartı")
    RDEF = pd.DataFrame([dict(parti_no=f"{g}-01", bitki=GROUPS[g]["ad"], tarih="", bitki_g=20.0, su_ml=100.0, sure_dk=30.0, zamk_g=5.0, notlar="") for g in ["D1", "D2", "D3"]])
    rc = kalici("recete", Path(__file__).with_name("recete_partileri.csv"), list(RDEF.columns), RDEF)
    sapma = [str(r.parti_no) for r in rc.itertuples() if (r.bitki_g, r.su_ml, r.sure_dk, r.zamk_g) != (20.0, 100.0, 30.0, 5.0)]
    if sapma:
        st.warning("Standart reçeteden (20 g, 100 ml, 30 dk, 5 g zamk) sapan partiler: " + ", ".join(sapma))
    explain("Reçete partileri", "Her mürekkep partisini tarih, gram, su ve süreyle kaydet. Hepsi aynı standartta ise deney tekrarlanabilir. Sapan satırlar uyarıyla işaretlenir. Bulutta kayıtlar oturum boyunca tutulur, yedeği kenar çubuğundan indir.")

# ---------- HİKÂYE: GÖRÜŞME ŞABLONU VE LİTERATÜR MATRİSİ
with tH:
    st.markdown("### Usta ve kaynak görüşme şablonu")
    GOR = ("BİLGİLENDİRİLMİŞ ONAM\nGörüşülen kişi bu görüşmenin bir okul projesi için yapıldığını, ses ve notların proje raporunda kullanılabileceğini bildiğini ve kabul ettiğini belirtir. "
           "Kişinin adı yalnızca izin verirse yazılır. Reşit olmayan görüşülen yoktur.\nİmza / tarih: ____________\n\nSORULAR\n"
           "1. Mürekkep yapımını kimden, nasıl öğrendiniz?\n2. Hangi bitkileri kullanırsınız, nereden temin edersiniz?\n3. Bitkiyi ne kadar ve nasıl kaynatırsınız, bekletir misiniz?\n"
           "4. Bağlayıcı olarak ne kullanırsınız, neden?\n5. Mürekkebin kâğıdı küften koruduğuna dair gözleminiz var mı?\n6. Mürekkebin renk ve kıvamı zamanla nasıl değişir?\n"
           "7. Zaç (demir sülfat) kullanılır mı, ne zaman?\n8. Bu bilgi bugün nasıl aktarılıyor, kaybolma riski var mı?\n9. Eski bir reçeteyi gösterebilir misiniz (fotoğraf izniyle)?\n")
    with st.expander("Şablonu göster"):
        st.text(GOR)
    st.download_button("Şablonu indir (.txt)", GOR.encode("utf-8"), "gorusme_sablonu.txt")
    explain("Görüşme şablonu", "Geleneksel bilgi çoğu zaman yazılı değildir. Bir ustayla yapılan görüşme projeni diğerlerinden ayırır. Önce mutlaka onam al ve görüşülen kişiye notlarda adının geçip geçmeyeceğini sor.")
    st.markdown("### Literatür matrisi")
    LM = ["Kaynak", "Bitki", "Bileşik", "Bulgu", "Yöntem", "Not"]
    lm = kalici("lit", Path(__file__).with_name("literatur_matrisi.csv"), LM)
    if len(lm.dropna(subset=["Bitki"])):
        cnt_ = lm.dropna(subset=["Bitki"]).Bitki.value_counts()
        fl_ = go.Figure(go.Bar(x=cnt_.values, y=cnt_.index, orientation="h", marker_color=GOLD))
        fl_.update_layout(xaxis_title="Kaynak sayısı", yaxis_autorange="reversed")
        chart(style(fl_, 90 + 50 * len(cnt_)))
    explain("Literatür matrisi", "Okuduğun her makaleyi bir satıra yaz: kim, hangi bitki, hangi bileşik, ne buldu, nasıl yaptı. Tablo, kaynaklarda boşluk olan yeri ve projenin katkısını gösterir. "
            "Satırları kaynakça yöneticisine de gir. Uygulama kaynak önermez, sen okuyup doğrularsın.")

# ---------- FOTOĞRAF: TOPLU İŞLEME VE DOĞRULAMA
with tF:
    st.markdown("#### Toplu işleme")
    files = st.file_uploader("Birden fazla fotoğraf (dosya adı: K1_3_5.jpg = grup_tekrar_gün)", type=["jpg", "jpeg", "png"], accept_multiple_files=True, key="batch")
    if files:
        from PIL import Image
        rows, ovs = [], []
        for f in files:
            im_ = Image.open(f).convert("RGB")
            im_.thumbnail((900, 900))
            a2 = np.asarray(im_).astype(float)
            if norm:
                a2 = _norm(a2)
            mk, al = analiz(a2)
            m_ = re.match(r"^([A-Za-z]\d)[_-](\d)[_-](\d)", f.name)
            rows.append(dict(foto=f.name, grup=m_.group(1).upper() if m_ else None, tekrar=int(m_.group(2)) if m_ else None, gun=float(m_.group(3)) if m_ else None, alan_mm2=round(al, 1)))
            if len(ovs) < 6:
                ovs.append((f.name, _overlay(a2, mk, kenar)))
        bres = pd.DataFrame(rows)
        table(bres, hide_index=True)
        gc_ = st.columns(3)
        for i, (nm, o_) in enumerate(ovs):
            with gc_[i % 3]:
                img(o_, caption=nm)
        b1, b2 = st.columns(2)
        if b1.button("Geçerli adlıları günlüğe yaz"):
            ok = bres.dropna(subset=["grup", "tekrar", "gun"])
            ok = ok[ok.grup.isin(list(GROUPS))]
            for r in ok.itertuples():
                add_log(grup=r.grup, tekrar=int(r.tekrar), gun=float(r.gun), cap_en=np.nan, cap_dar=np.nan, alan=float(r.alan_mm2), sporlanma=False)
            st.success(f"{len(ok)} kayıt eklendi.")
        if b2.button("Doğrulama tablosuna aktar"):
            vv = pd.DataFrame({"foto": bres.foto, "uygulama_mm2": bres.alan_mm2, "imagej_mm2": np.nan})
            st.session_state.val = pd.concat([st.session_state.get("val", pd.DataFrame()), vv], ignore_index=True)
            st.rerun()
    explain("Toplu işleme", "Günlük 25 fotoğrafı tek seferde yükle. Dosya adı grup_tekrar_gün biçiminde olursa (örn. D1_3_5.jpg) uygulama kaydı otomatik doğru satıra yazar. Kırmızıyla işaretli ilk 6 görüntüyü kontrol et.")
    st.markdown("#### ImageJ doğrulaması")
    if "val" not in st.session_state:
        st.session_state.val = pd.DataFrame({"foto": pd.Series(dtype=str), "uygulama_mm2": pd.Series(dtype=float), "imagej_mm2": pd.Series(dtype=float)})
    ve = st.data_editor(st.session_state.val, num_rows="dynamic", hide_index=True, key="valed")
    st.session_state.val = ve
    vz = ve.dropna(subset=["uygulama_mm2", "imagej_mm2"])
    if len(vz) >= 3 and vz.imagej_mm2.abs().sum() > 0:
        rv = float(np.corrcoef(vz.uygulama_mm2, vz.imagej_mm2)[0, 1])
        bias = float((vz.uygulama_mm2 - vz.imagej_mm2).mean())
        mape = float((abs(vz.uygulama_mm2 - vz.imagej_mm2) / vz.imagej_mm2.replace(0, np.nan)).mean() * 100)
        v1, v2, v3 = st.columns(3)
        v1.metric("Korelasyon (r)", tr(rv, 3))
        v2.metric("Ortalama sapma", f"{tr(bias, 1)} mm²")
        v3.metric("Ortalama mutlak hata", f"%{tr(mape, 1)}")
        mx = float(max(vz.uygulama_mm2.max(), vz.imagej_mm2.max())) * 1.05
        fv = go.Figure([go.Scatter(x=[0, mx], y=[0, mx], mode="lines", line=dict(color=MUTED, dash="dot"), name="Tam uyum"),
                        go.Scatter(x=vz.imagej_mm2, y=vz.uygulama_mm2, mode="markers", marker=dict(size=12, color=GOLD, line=dict(color=PAPER, width=1)), text=vz.foto, name="Fotoğraf")])
        fv.update_layout(xaxis_title="ImageJ alanı (mm²)", yaxis_title="Uygulama alanı (mm²)")
        chart(style(fv, 400))
        ba_m, ba_d = (vz.uygulama_mm2 + vz.imagej_mm2) / 2, vz.uygulama_mm2 - vz.imagej_mm2
        sdv = float(ba_d.std(ddof=1))
        fba = go.Figure(go.Scatter(x=ba_m, y=ba_d, mode="markers", text=vz.foto, marker=dict(size=11, color=GOLD, line=dict(color=PAPER, width=1))))
        for yv, nm, cl, dsh in [(bias, "Sapma", PAPER, "solid"), (bias + 1.96 * sdv, "+1,96 SS", POM, "dash"), (bias - 1.96 * sdv, "−1,96 SS", POM, "dash")]:
            fba.add_hline(y=yv, line=dict(color=cl, dash=dsh), annotation_text=f"{nm}: {tr(yv, 1)}")
        fba.update_layout(xaxis_title="İki yöntemin ortalaması (mm²)", yaxis_title="Fark: uygulama − ImageJ (mm²)", showlegend=False)
        chart(style(fba, 380))
        explain("Bland-Altman grafiği", "İki ölçüm yöntemini karşılaştırmanın standart bilimsel yoludur. Noktalar yatay çizgilerin içinde ve sıfıra yakınsa iki yöntem birbirinin yerine kullanılabilir. "
                "Kırmızı kesikli çizgiler uyum sınırlarıdır (ortalama sapma ± 1,96 standart sapma). Noktalar ortalamayla birlikte yukarı veya aşağı eğiliyorsa hata büyüklükle artıyor demektir.")
    explain("ImageJ doğrulaması", "Aynı fotoğrafları ImageJ ile de ölç, sonucu tabloya yaz. Noktalar noktalı çizgiye ne kadar yakınsa uygulamanın ölçümü o kadar güvenilirdir. "
            "Raporun yöntem bölümüne korelasyonu ve ortalama hatayı yaz. En az 10 fotoğraf kullan.")

# ---------- JÜRİ HAZIRLIĞI
best_ = max([g for g in GROUPS if g not in ("K1", "K2", "K3")], key=lambda g: inhib(g, 7.0))
sy_ = " (bu rakam suni veridir)" if has_syn else ""
GN = st.session_state.get("gerekli_n") or {}
QA = [("Neden bu üç bitkiyi seçtin?", "Üçü de geleneksel el yazması ve boya kültüründe geçen, tanen ve fenolik bileşikçe zengin, aktardan kolay bulunan bitkiler. Hipotezin dayanağı bu bileşiklerin antifungal etkisi."),
      ("Neden 5 tekrar?", "Güç analizini göster: " + (", ".join(f"{k}: {v if v else '>30'}" for k, v in GN.items()) or "Pilot ve güç sekmesine bak") + ". 5 tekrarın yetmediği yerde sınırlılık olarak belirt."),
      ("Kontrol grupları neden böyle?", "K1 saf su + zamk: mürekkepsiz referans. K2 sentetik mürekkep: modern alternatifle karşılaştırma. K3 isteğe bağlı: asitlik etkisini ayırmak için."),
      ("Küfü azaltan tanen mi, asit mi?", "K3 kontrolü bunun için var. K3'te küf azalmıyorsa asitlik açıklama olamaz. K3 yapmadıysan bunu bilinen bir sınırlılık olarak söyle."),
      ("Alan ölçümüne nasıl güveniyorsun?", "Fotoğraf sabit yükseklikte ve ışıkta çekildi, kâğıt 5×5 cm kalibrasyonu var, sonuçlar ImageJ ile karşılaştırıldı (doğrulama tablosundaki r ve ortalama hata)."),
      ("Neden ekmek veya limon küfü?", "Biyogüvenlik: patojen bakteri yerine ortamda doğal bulunan küf kullanıldı, kaplar açılmadı, atık kapalı poşetle atıldı. Tür tayini yapılmadığı için 'karışık küf popülasyonu' demelisin."),
      ("Sonuçlar tesadüf olabilir mi?", "ANOVA, Tukey ve log-rank p değerlerini ve etki büyüklüğünü (Hedges g) söyle. Normallik bozulduysa Kruskal-Wallis'e geçtiğini ekle."),
      (f"En iyi sonuç hangisi?", f"{ad[best_]} grubunda 7. gün inhibisyonu %{tr(inhib(best_, 7.0), 1)}{sy_}. Yarışmada yalnızca kendi ölçtüğün gerçek değeri söyle."),
      ("Mürekkep kâğıdı bozar mı?", "Zaçlı (demir sülfatlı) mazı mürekkebi kâğıdı zamanla aşındırabilir. Bu projede zaç yok, yalnızca bitki ekstraktı test edildi. Restorasyonda kullanmadan önce yaşlandırma testi gerekir."),
      ("Neden sadece 7 gün?", "Kontrol kâğıtları 5–7 günde ağır küflendi, farkı görmek için yeterli. Daha uzun süre gelecek çalışma."),
      ("Gerçek eserlerde uygulanabilir mi?", "Hayır, bu bir laboratuvar modelidir. Tarihi eser konservasyonu için müze kâğıdı, uzun süre ve etik izin gerekir. Önerin 'umut verici bir yön' olmalı."),
      ("Gıda ambalajı önerisi bilimsel mi?", "Hipotezdir. Gıda temas güvenliği ve migrasyon testi yapılmadı. Bunu açıkça 'gelecek çalışma' olarak söyle."),
      ("Hiç suni veri kullandın mı?", "Evet, yazılımı ve analiz akışını denemek için kullandım ve her yerde 'SUNİ VERİ' diye işaretledim. Rapordaki bulgular yalnızca gerçek ölçümlerimdir." if has_syn else "Raporda yalnızca kendi ölçtüğüm gerçek veriler var."),
      ("En büyük hata kaynağı?", "Spor yoğunluğunun damlalar arasında eşit olmaması, ışık farkı ve kâğıt gözenekliliği. Rastgele yerleşim ve sabit fotoğraf düzeniyle azalttım."),
      ("Sonuç hipotezi desteklemezse?", "Olumsuz sonuç da bilimseldir. 'Bu koşullarda koruyucu etki bulunamadı' diye raporlar, olası nedenleri tartışırsın."),
      ("Mantar mı küf mü ölçtün?", "Karışık küf popülasyonunun yüzey kolonizasyonunu (koloni alanı) ölçtüm. Küf, mantarlar âleminin ipliksi, mikroskobik bir grubudur. Tür tayini yapılmadı, ekmek veya limondan gelen Penicillium ve Aspergillus benzeri sporlar beklenir."),
      ("Koloni alanı biyobozunmayı ölçer mi?", "Hayır, kolonizasyonu ölçer. Bu bozunmanın ön koşuludur. Selüloz bozunması için kütle kaybı veya çekme dayanımı gerekir. Kütle kaybını isteğe bağlı olarak ölçtüm veya gelecek çalışma olarak planlıyorum. Başlıktaki 'biyolojik bozunma' ifadesini bu çerçevede açıkla."),
      ("Kültürel miras boyutu nerede?", "Reçeteler geleneksel ustalardan ve kaynaklardan alındı, görüşme ve literatür matrisi bunu belgeliyor. Proje bu bilginin bilimsel dayanağını sınıyor.")]
with tJ:
    st.markdown("### Jüri soru-cevap provası")
    if "qi" not in st.session_state:
        st.session_state.qi = 0
    nb = st.columns(3)
    if nb[0].button("◀ Önceki"):
        st.session_state.qi = (st.session_state.qi - 1) % len(QA)
    if nb[1].button("Sonraki ▶"):
        st.session_state.qi = (st.session_state.qi + 1) % len(QA)
    if nb[2].button("Rastgele soru"):
        st.session_state.qi = int(np.random.randint(len(QA)))
    qi = st.session_state.qi
    st.markdown(f'<div class="note" style="font-family:Spectral,serif;font-size:1.35rem">{qi + 1}/{len(QA)}  {QA[qi][0]}</div>', unsafe_allow_html=True)
    st.text_area("Cevabını yaz (sesli prova da yapabilirsin)", key=f"ans{qi}", height=120)
    with st.popover("Cevap iskeleti"):
        st.markdown(QA[qi][1])
    answered = sum(len(st.session_state.get(f"ans{i}", "").strip()) > 20 for i in range(len(QA)))
    st.progress(answered / len(QA), text=f"{answered} / {len(QA)} soru cevaplandı")
    explain("Soru-cevap provası", "Sorular jürinin sık sorduğu türdendir. Önce kendi cevabını yaz, sonra iskeletle karşılaştır. İskelet, şu anki verine bağlı rakamlar içerir. Cevapları ezberleme, kendi cümlenle anlat.")

    st.markdown("### 3 dakikalık sunum akışı")
    SUN = [("Açılış", 0, 20, "Bir damla mürekkep yüzyıllarca neyi korudu?"), ("Soru ve hipotez", 20, 30, "Tanen ve juglon küfü yavaşlatır mı?"),
           ("Yöntem", 50, 30, "5 grup, 5 tekrar, nem odası, fotoğraf analizi"), ("Bulgular", 80, 50, "Büyüme eğrisi, küfsüz kalma, inhibisyon"),
           ("Yorum ve sınırlılık", 130, 30, "K3, ölçüm hatası, süre"), ("Öneri ve kapanış", 160, 20, "Biyokaplama fikri, kültürel miras")]
    fr = [go.Frame(name=SUN[k][0], data=[go.Bar(y=[s[0] for s in SUN[:k + 1]], x=[s[2] for s in SUN[:k + 1]], base=[s[1] for s in SUN[:k + 1]], orientation="h",
                                              marker_color=[GOLD, POM, WAL, MOLD, "#6C8EBF", GOLD][:k + 1], text=[f"{s[2]} sn" for s in SUN[:k + 1]], textposition="inside")]) for k in range(len(SUN))]
    fs_ = go.Figure(data=fr[-1].data, frames=fr)
    ms_, ss_ = play_controls(fr, 700, 300, prefix="Bölüm: ")
    fs_.update_layout(updatemenus=ms_, sliders=ss_, showlegend=False, xaxis=dict(title="Süre (sn)", range=[0, 185]), yaxis=dict(autorange="reversed", categoryorder="array", categoryarray=[s[0] for s in SUN]))
    chart(style(fs_, 400))
    table(pd.DataFrame([{"Bölüm": s[0], "Başlangıç": f"{s[1] // 60}:{s[1] % 60:02d}", "Süre": f"{s[2]} sn", "Ana mesaj": s[3]} for s in SUN]), hide_index=True)
    explain("Sunum akışı", "3 dakikada en çok zaman bulgulara ayrılır. Her bölümün tek bir ana mesajı olsun. Oynat'a basınca akış sırayla belirir. Süreyi saatle prova et.")

    st.markdown("### Tek sayfalık poster")

    def build_poster():
        LI, TX = "#F4EFE3", "#1B2733"
        fl = go.Figure([go.Scatter(x=Mf.index, y=Mf[g], mode="lines", name=ad[g], line=dict(color=GROUPS[g]["renk"], width=3)) for g in GROUPS])
        fl.update_layout(paper_bgcolor=LI, plot_bgcolor=LI, font=dict(color=TX), height=330, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Gün", yaxis_title="Koloni alanı (mm²)", legend=dict(orientation="h", y=-.25))
        ks = [g for g in GROUPS if g != "K1"]
        fb = go.Figure(go.Bar(x=[ad[g] for g in ks], y=[inhib(g, 7.0) for g in ks], marker_color=[GROUPS[g]["renk"] for g in ks]))
        fb.update_layout(paper_bgcolor=LI, plot_bgcolor=LI, font=dict(color=TX), height=330, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="7. gün inhibisyon (%)")
        cfg = {"displayModeBar": False}
        warn = '<div class="w">SUNİ VERİ: Bu poster model verisiyle üretilmiştir, gerçek deney sonucu değildir.</div>' if has_syn else ""
        return f"""<!doctype html><html lang="tr"><meta charset="utf-8"><title>Poster</title><style>body{{font-family:Georgia,serif;background:{LI};color:{TX};margin:0;padding:22px}}
h1{{font-size:26px;margin:0 0 4px}}h2{{font-size:15px;border-bottom:2px solid #C9A24B;padding-bottom:3px;margin:12px 0 6px}}p,li{{font-size:13px;line-height:1.45}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.w{{background:#C2455E;color:#fff;padding:6px 10px;margin:8px 0;font-family:Arial;font-weight:bold}}
.k{{display:flex;gap:10px;flex-wrap:wrap}}.k div{{background:#fff;border:1px solid #d9cfb8;padding:6px 10px;border-radius:6px}}.k b{{font-size:20px;display:block}}</style>
<h1>Geleneksel Anadolu bitkisel mürekkepleri küf gelişimini engelliyor mu?</h1><small>Meşe mazısı, nar kabuğu ve ceviz kabuğu mürekkeplerinin selülozik yüzeyde fungal kolonizasyona etkisi</small>{warn}
<div class="g"><div><h2>Amaç</h2><p>Somut olmayan kültürel miras sayılan mürekkep reçetelerinin biyolojik koruma etkisini ölçmek.</p>
<h2>Yöntem</h2><p>{len(GROUPS)} grup × 5 tekrar. Kâğıtlar mürekkeple kaplandı, 3 damla spor ile aşılandı, nemli kapta 7 gün izlendi. Alan fotoğraf analiziyle ölçüldü.</p>
<h2>Temel bulgu</h2><div class="k"><div><b>%{tr(inhib(best_, 7.0), 0)}</b>{ad[best_]}, 7. gün inhibisyon</div><div><b>{tr(P.loc['K1', 7.0])} mm²</b>negatif kontrol alanı</div></div></div>
<div><h2>Büyüme eğrisi</h2>{fl.to_html(full_html=False, include_plotlyjs="cdn", config=cfg)}</div></div>
<div class="g"><div><h2>İnhibisyon</h2>{fb.to_html(full_html=False, include_plotlyjs=False, config=cfg)}</div>
<div><h2>Sonuç ve öneri</h2><p>Bitkisel mürekkepler küf gelişimini negatif kontrole göre yavaşlattı. Ekstraktlar el yazması restorasyonunda ve selülozik kartonlar için biyokaplama olarak değerlendirilebilir (gelecek çalışma).</p></div></div></html>"""
    poster_html = build_poster()
    with st.expander("Posteri önizle"):
        show_html(poster_html, 720)
    st.download_button("Posteri indir (.html, yazdırılabilir)", poster_html.encode("utf-8"), "poster.html", "text/html")
    explain("Poster", "Tek sayfada amaç, yöntem, ana bulgu ve iki grafik. İndirdiğin HTML dosyasını tarayıcıda açıp 'PDF olarak kaydet' ile A3 poster yapabilirsin. Suni veri varsa posterde kırmızı uyarı çıkar.")

    st.markdown("### Biyogüvenlik ve atık formu")
    RISK = [("Küf sporlarını solumak", "Kapları açma, fotoğrafı kapaktan çek, FFP2 maske ve eldiven kullan. Astım ve alerjisi olan kişi çalışmasın."),
            ("Sporların ortama yayılması", "Çalışma yüzeyini %70 alkol veya seyreltik çamaşır suyuyla sil, yemek alanından uzak çalış, kapları kilitli bir yerde tut."),
            ("Küflü atığın atılması", "Kapları açmadan kapalı poşete koy. Okulda otoklav varsa onunla işle, yoksa kapağı açmadan danışman öğretmenle çamaşır suyu çözeltisiyle işlem yap, sonra poşetle at."),
            ("Kaynatma ve sıcak sıvı", "Yetişkin gözetiminde çalış, kısık ateş, ısıya dayanıklı eldiven."),
            ("Bitki ekstraktı (cilt ve göz tahrişi, juglon lekesi)", "Eldiven ve gözlük kullan, lekeli bölgeyi bol suyla yıka."),
            ("Evde çocuk ve evcil hayvan erişimi", "Deney alanı kapalı tutulur, kaplar etiketlenir ve çocukların erişemeyeceği yerde bulunur.")]
    bgn = 0
    for i, (rk, on) in enumerate(RISK):
        bgn += st.checkbox(f"**{rk}**: {on}", key=f"bg{i}")
    st.progress(bgn / len(RISK), text=f"{bgn} / {len(RISK)} önlem onaylandı")

    def build_biyo():
        try:
            from docx import Document
        except ImportError:
            return None
        import io
        dc = Document()
        dc.add_heading("Biyogüvenlik ve Atık Yönetimi Formu", 0)
        dc.add_paragraph("Proje: Geleneksel Anadolu bitkisel mürekkep reçetelerinin küf gelişimine etkisi. Bu form bir şablondur, okulun laboratuvar güvenliği kuralları ve danışman öğretmenin talimatları önceliklidir.")
        t_ = dc.add_table(rows=1, cols=3)
        t_.style = "Light Grid Accent 1"
        for i, h in enumerate(["Risk", "Önlem", "Onay"]):
            t_.rows[0].cells[i].text = h
        for i, (rk, on) in enumerate(RISK):
            c_ = t_.add_row().cells
            c_[0].text, c_[1].text, c_[2].text = rk, on, "☑" if st.session_state.get(f"bg{i}") else "☐"
        dc.add_paragraph("\nÖğrenci: ____________   Danışman öğretmen: ____________   Tarih: ___/___/____")
        o = io.BytesIO()
        dc.save(o)
        return o.getvalue()
    bb = build_biyo()
    if bb:
        st.download_button("Formu indir (.docx)", bb, "biyoguvenlik_formu.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    explain("Biyogüvenlik formu", "Küf deneyinde en önemli kural kapları açmamaktır. İşaretlediğin önlemler indirdiğin forma işlenir, danışman öğretmenle imzalayıp rapora ek yapabilirsin. "
            "Bu bir şablondur, okulunun kuralları bunun üzerindedir.")

# ---------- GİRİŞ: PROJE HAZIRLIK RADARI
with t0:
    st.markdown("### Proje hazırlık radarı")
    lg_r = st.session_state.log
    gercek = int((lg_r.veri_turu == "GERÇEK").sum()) if len(lg_r) else 0
    rep_ = st.session_state.get("recete", pd.DataFrame())
    ans_ = sum(len(st.session_state.get(f"ans{i}", "").strip()) > 20 for i in range(len(QA)))
    RD = {"Gerçek veri": min(gercek / (25 * len(GROUPS)), 1), "Pilot kalibrasyon": 1.0 if st.session_state.get("calib") else 0.0,
          "Reçete kaydı": min(len(rep_.dropna(subset=["tarih"]).query("tarih != ''")) / 3, 1) if len(rep_) else 0.0,
          "Literatür": min(len(st.session_state.get("lit", pd.DataFrame()).dropna(subset=["Bitki"])) / 8, 1) if len(st.session_state.get("lit", [])) else 0.0,
          "Kaynakça": min(len(st.session_state.refs.dropna(subset=["Yazar"])) / 8, 1), "Rapor listesi": sum(bool(st.session_state.get(f"r{i}")) for i in range(8)) / 8,
          "Biyogüvenlik": sum(bool(st.session_state.get(f"bg{i}")) for i in range(len(RISK))) / len(RISK), "Jüri provası": ans_ / len(QA)}
    kk = list(RD)
    rv = [RD[k] * 100 for k in kk]
    fr = [go.Frame(name=str(int(f * 100)), data=[go.Scatterpolar(r=[v * f for v in rv] + [rv[0] * f], theta=kk + [kk[0]])]) for f in np.linspace(0, 1, 11)]
    fr_ = go.Figure(data=[go.Scatterpolar(r=rv + [rv[0]], theta=kk + [kk[0]], fill="toself", fillcolor="rgba(201,162,75,.25)", line=dict(color=GOLD, width=3), marker=dict(size=8))], frames=fr)
    mr, sr = play_controls(fr, 60, prefix="%")
    fr_.update_layout(updatemenus=mr, sliders=sr, showlegend=False, polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0, 100], gridcolor="rgba(233,228,212,.15)", tickfont=dict(size=9)), angularaxis=dict(gridcolor="rgba(233,228,212,.15)")))
    chart(style(fr_, 460))
    st.metric("Genel hazırlık", f"%{tr(np.mean(rv))}", "gerçek veri ve rapor ağırlıklı")
    explain("Hazırlık radarı", "Sekiz eksen projenin hazırlık durumunu gösterir: gerçek veri, pilot, reçete kaydı, literatür, kaynakça, rapor listesi, biyogüvenlik ve jüri provası. "
            "Suni veri 'gerçek veri' eksenine sayılmaz. Eksenler diğer sekmelerde ilerledikçe dolar, sönük kalan eksen bir sonraki işindir.")



# =====================================================================
#  v4: BİYOLOJİ REHBERİ, KALİTE KONTROL, YAYIN FİGÜRÜ
# =====================================================================
def hex_rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


# ---------- BİYOLOJİ REHBERİ
with tBR:
    st.markdown("### Mantar mı, küf mü? Terimler")
    table(pd.DataFrame([
        {"Terim": "Mantar (fungus)", "Ne demek": "Kitinli hücre duvarı olan, klorofili olmayan, besini dışarıda sindirip emen canlılar âlemi. Maya, küf ve şapkalı mantarların hepsini kapsar."},
        {"Terim": "Küf (mold)", "Ne demek": "Mantarların ipliksi (hifli), mikroskobik bir grubu. Hif ağına miselyum, üreme hücrelerine spor denir."},
        {"Terim": "Maya", "Ne demek": "Tek hücreli mantar. Ekmek mayası buna örnektir."},
        {"Terim": "Şapkalı mantar", "Ne demek": "Gözle görülen meyve gövdesi oluşturan mantarlar. Bu deneyin konusu değildir."},
        {"Terim": "Fungal kolonizasyon", "Ne demek": "Bir mantarın yüzeye yerleşip koloni kurması. Projede ölçtüğün şey budur."}]), hide_index=True)
    explain("Terimler", "Projedeki doğru ifade 'fungal kolonizasyon (küf)'tür. Küf mantarlar âleminin bir parçasıdır, ama günlük dildeki 'mantar' şapkalı mantarı çağrıştırır. Raporda ve sunumda 'küf' veya 'fungal kolonizasyon' de.")

    st.markdown("### Küf nasıl gelişir?")
    ST = [("Spor", "Hava ile kâğıda ulaşan dinlenme hâlindeki hücre. Nem ve besin bekler.", "Aşıladığın süspansiyon"),
          ("Çimlenme", "Spor su alıp şişer, çimlenme tüpü çıkarır. Genellikle ilk 12–48 saatte olur.", "Gecikme süresi (lag)"),
          ("Hif uzaması", "İplik uç büyümesiyle uzar ve dallanır.", "Radyal büyüme hızı (mm/gün)"),
          ("Miselyum", "Hif ağı yüzeyi kaplar. Beyaz, tüylü görünür.", "Koloni alanı, miselyum günü"),
          ("Sporlanma", "Hif uçlarında spor taşıyan yapılar oluşur. Yeşil, mavi veya siyah noktalar.", "Sporlanma günü")]
    ang = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, len(ST), endpoint=False)
    nx, ny = np.cos(ang), np.sin(ang)

    def fz_(k):
        return [go.Scatter(x=nx, y=ny, mode="markers+text", text=[s_[0] for s_ in ST], textposition=["top center", "middle right", "bottom right", "bottom left", "middle left"],
                           marker=dict(size=26, color="rgba(233,228,212,.18)", line=dict(color=MUTED, width=1.5)), textfont=dict(size=14), hoverinfo="skip"),
                go.Scatter(x=[nx[k]], y=[ny[k]], mode="markers", marker=dict(size=40, color=GOLD, line=dict(color=PAPER, width=2)), hoverinfo="skip"),
                go.Scatter(x=[0], y=[0], mode="text", text=[f"<b>{ST[k][0]}</b><br>{ST[k][1][:44]}<br>{ST[k][1][44:90]}<br><i>Ölçüm: {ST[k][2]}</i>"], textfont=dict(size=12, color=PAPER), hoverinfo="skip")]
    frz = [go.Frame(name=s_[0], data=fz_(k)) for k, s_ in enumerate(ST)]
    fcy = go.Figure(data=fz_(0), frames=frz)
    mcy, scy = play_controls(frz, 1700, 500, prefix="Aşama: ")
    for k in range(len(ST)):
        fcy.add_annotation(x=(nx[k] + nx[(k + 1) % len(ST)]) / 2 * 1.06, y=(ny[k] + ny[(k + 1) % len(ST)]) / 2 * 1.06, text="➜", showarrow=False, font=dict(color=MUTED, size=16))
    fcy.update_layout(updatemenus=mcy, sliders=scy, showlegend=False, xaxis=dict(visible=False, range=[-1.9, 1.9]), yaxis=dict(visible=False, range=[-1.45, 1.45], scaleanchor="x"))
    chart(style(fcy, 520))
    explain("Küf yaşam döngüsü", "Oynat'a basınca döngü aşama aşama ilerler. Her aşamanın altında senin deneyinde hangi ölçümün o aşamayı yakaladığı yazıyor. "
            "Bitkisel mürekkep, döngünün farklı noktalarında etki edebilir. Hangisinde etki ettiğini ölçümlerin gösterir.")
    table(pd.DataFrame([{"Olası etki noktası (hipotez)": "Çimlenmeyi engeller", "Veride görünüşü": "Gecikme uzar, bazı kâğıtlarda hiç küf çıkmaz"},
                        {"Olası etki noktası (hipotez)": "Hif büyümesini yavaşlatır", "Veride görünüşü": "Radyal büyüme hızı düşer"},
                        {"Olası etki noktası (hipotez)": "Sporlanmayı geciktirir", "Veride görünüşü": "Sporlanma günü ertelenir veya hiç görülmez"}]), hide_index=True)
    explain("Etki noktaları", "Bu üç satır, sonuçlarını yorumlarken kullanacağın çerçevedir. Küfsüz kalma sekmesindeki gecikme, hız ve sporlanma göstergeleri tam olarak bunları ölçer.")

    st.markdown("### Hangi küfler kâğıtta görülür?")
    table(pd.DataFrame([
        {"Cins": "Penicillium", "Özellik": "Ekmek ve narenciyede yaygın, mavi-yeşil", "Bu deneyle ilişkisi": "Beklenen ana tür"},
        {"Cins": "Aspergillus", "Özellik": "Çok yaygın, bazı türler alerjen veya toksin üretebilir", "Bu deneyle ilişkisi": "Kapları açmama nedeni"},
        {"Cins": "Rhizopus", "Özellik": "Ekmekte görülen hızlı gelişen, gri-siyah küf", "Bu deneyle ilişkisi": "Ekmek kaynaklı olabilir"},
        {"Cins": "Cladosporium", "Özellik": "Nemli yüzeylerde yaygın, koyu yeşil-siyah", "Bu deneyle ilişkisi": "Havadan bulaşabilir"},
        {"Cins": "Chaetomium", "Özellik": "Nemli kâğıtta bilinen, selülozu parçalayan tür grubu", "Bu deneyle ilişkisi": "Gerçek bozunma etmeni, bu deneyde aranmadı"},
        {"Cins": "Trichoderma", "Özellik": "Güçlü selüloz parçalayan enzimler üretir", "Bu deneyle ilişkisi": "Gerçek bozunma etmeni, bu deneyde aranmadı"},
        {"Cins": "Stachybotrys", "Özellik": "Çok ıslak kâğıt ve alçıpanda gelişir, toksin üretebilir", "Bu deneyle ilişkisi": "Yalnızca uzman laboratuvarda çalışılır, evde kültüre alma"}]), hide_index=True)
    explain("Küf cinsleri", "Ekmek veya limondan aldığın örnek karışık bir popülasyon olabilir ve tür tayini yapılmadı. Bu yüzden raporda 'karışık küf popülasyonu' de. "
            "Tabloda 'bozunma etmeni' yazan cinsler selülozu gerçekten parçalayanlardır. Koloni alanı ölçmek, bu türlerin kâğıdı bozup bozmadığını söylemez.")

    st.markdown("### Neyi ölçüyoruz, neyi ölçmüyoruz?")
    table(pd.DataFrame([
        {"Ölçülen": "Yüzey kolonizasyonu (koloni alanı, çap)", "Ölçülmeyen": "Selüloz bozunması (kütle kaybı, çekme dayanımı)"},
        {"Ölçülen": "Miselyum ve sporlanma günü", "Ölçülmeyen": "Canlı spor sayısı (CFU)"},
        {"Ölçülen": "Karışık küf popülasyonunun toplam etkisi", "Ölçülmeyen": "Tür düzeyinde duyarlılık"},
        {"Ölçülen": "7 günlük kısa süreli etki", "Ölçülmeyen": "Uzun süreli koruma ve mürekkebin yaşlanması"}]), hide_index=True)
    st.markdown('<div class="note">Başlıktaki "biyolojik bozunma" ifadesini dikkatle kullan. Koloni alanı bozunmanın <b>ön koşulu olan kolonizasyonu</b> ölçer, bozunmanın kendisini değil. '
                'Raporda bunu sınırlılık olarak yaz. Bozunmaya yaklaşmak için aşağıdaki isteğe bağlı kütle kaybı ölçümünü ekleyebilirsin.</div>', unsafe_allow_html=True)
    explain("Ölçüm kapsamı", "Jüri 'küf büyüdü diye kâğıt bozuldu mu?' diye sorabilir. Dürüst cevap: bu deney kolonizasyonu ölçer. Bozunma için kütle kaybı veya dayanım testi gerekir, bu da gelecek çalışma veya isteğe bağlı ek ölçümdür.")

    st.markdown("### İsteğe bağlı: kütle kaybı")
    st.caption("Her kâğıdı aşılamadan önce ve deney sonunda aynı kurutma koşulunda tart. 7 günde kayıp çok küçük olabilir, terazi hassasiyeti 0,1 mg'dan kötüyse sonuç gürültü olur.")
    ml = kalici("kutle", Path(__file__).with_name("kutle_kaybi.csv"), ["grup", "tekrar", "ilk_mg", "son_mg"])
    mz = ml.copy()
    for c_ in ("ilk_mg", "son_mg"):
        mz[c_] = pd.to_numeric(mz[c_], errors="coerce")
    mz = mz.dropna(subset=["grup", "ilk_mg", "son_mg"])
    mz = mz[mz.ilk_mg > 0]
    if len(mz) >= 3:
        mz["kayip"] = (mz.ilk_mg - mz.son_mg) / mz.ilk_mg * 100
        fm = go.Figure()
        for g in GROUPS:
            sub = mz[mz.grup == g]
            if len(sub):
                fm.add_trace(go.Box(y=sub.kayip, name=GROUPS[g]["ad"], marker_color=GROUPS[g]["renk"], boxpoints="all", jitter=.5, pointpos=0))
        fm.update_layout(yaxis_title="Kütle kaybı (%)", showlegend=False)
        chart(style(fm, 380))
        explain("Kütle kaybı", "Kütle kaybı, küfün kâğıttan selüloz tüketip tüketmediğinin dolaylı göstergesidir. Negatif kontrolde daha yüksek, bitkisel mürekkepte daha düşük kayıp beklenir. "
                "Fark küçük veya negatifse terazi hassasiyeti ya da nem farkı nedeniyle olabilir.")

# ---------- KALİTE KONTROL
with t3:
    st.markdown("### Kalite kontrol (QC)")
    d7q = gstat(7.0)
    k1v = d7q["K1"]
    cvk = float(k1v.std(ddof=1) / k1v.mean() * 100) if len(k1v) > 1 and k1v.mean() > 0 else float("nan")
    kov = float(P.loc["K1", 7.0]) / PAPER_MM2 * 100
    krit = [("Negatif kontrol 7. günde en az %10 kaplanmış", kov >= 10, f"%{tr(kov, 1)}"),
            ("Negatif kontrolde çimlenmeyen tekrar yok", int((k1v <= 0).sum()) == 0, f"{int((k1v <= 0).sum())} tekrar"),
            ("Negatif kontrol CV değeri %50 veya altı", (not np.isnan(cvk)) and cvk <= 50, f"%{tr(cvk)}" if not np.isnan(cvk) else "—"),
            ("Her grupta en az 5 tekrar var", all(len(v) >= 5 for v in d7q.values()), ", ".join(f"{g}:{len(v)}" for g, v in d7q.items()))]
    table(pd.DataFrame([{"Ölçüt": a, "Değer": c_, "Durum": "✓ Sağlandı" if b else "✗ Sağlanmadı"} for a, b, c_ in krit]), hide_index=True)
    if all(b for _, b, _ in krit):
        st.success("Deney geçerlilik ölçütlerinin hepsi sağlandı.")
    else:
        st.warning("Negatif kontrol yeterince küflenmediyse karşılaştırma anlamsızdır. Aşılamayı ve nem odasını gözden geçirip deneyi tekrarla.")
    explain("Geçerlilik ölçütleri", "Bir kontrol deneyi, negatif kontrolde küf çıkmazsa hiçbir şeyi kanıtlamaz. Çünkü bitkisel kâğıtta küf olmaması, mürekkepten mi yoksa sporlar çimlenmediği için mi ayırt edilemez. "
            "Bu ölçütler deneyin kendisinin sağlam olup olmadığını kontrol eder.")
    labq = [f"{int(d)}. gün" for d in DAYS]
    cvm = np.array([[(S.loc[g, d] / P.loc[g, d] * 100 if P.loc[g, d] > 0 else np.nan) for d in DAYS] for g in GROUPS])
    fcv = go.Figure(go.Heatmap(z=cvm, x=labq, y=[GROUPS[g]["ad"] for g in GROUPS], zmin=0, zmax=100, xgap=3, ygap=3, colorscale=[[0, "#3E6B4B"], [.35, GOLD], [1, POM]],
                               text=[[("—" if np.isnan(v) else f"%{v:.0f}") for v in row] for row in cvm], texttemplate="%{text}", colorbar=dict(title="CV %", thickness=10)))
    fcv.update_yaxes(autorange="reversed")
    chart(style(fcv, 340))
    explain("Değişkenlik haritası", "CV (değişim katsayısı), tekrarların birbirine ne kadar benzediğini gösterir: standart sapma bölü ortalama. Yeşil düşük (iyi), kırmızı yüksek değişkenlik demektir. "
            "Çok yüksek CV, ölçümde veya aşılamada tutarsızlık olabileceğini düşündürür.")
    out_ = []
    for g, v in d7q.items():
        md = np.median(v)
        mad = np.median(np.abs(v - md))
        if mad > 0:
            for i_, (x, z_) in enumerate(zip(v, .6745 * (v - md) / mad), 1):
                if abs(z_) > 3.5:
                    out_.append({"Grup": GROUPS[g]["ad"], "Tekrar": i_, "7. gün alan (mm²)": round(float(x)), "Değiştirilmiş z": round(float(z_), 1)})
    if out_:
        table(pd.DataFrame(out_), hide_index=True)
    else:
        st.caption("7. günde aykırı değer bulunmadı (değiştirilmiş z-skoru, eşik 3,5).")
    explain("Aykırı değer", "Bir tekrarın diğerlerinden çok uzak çıkması bir hata işareti olabilir. Aykırı değeri silme, nedenini araştır (kirlenme, damla kayması). Rapora hem aykırı değerli hem de değersiz analizi yazabilirsin.")

    st.markdown("### Yayın figürü (Şekil 1)")
    gl = list(GROUPS)
    tcr = lambda n: float(stats.t.ppf(.975, n - 1)) if (stats and n > 1) else 2.776
    f1 = make_subplots(rows=1, cols=3, column_widths=[.44, .30, .26], horizontal_spacing=.08)
    for g in gl:
        col = GROUPS[g]["renk"]
        pv = df[(df.grup == g) & df.gun.isin(DAYS)].pivot(index="gun", columns="tekrar", values="alan").reindex(DAYS)
        n_ = pv.shape[1]
        m_ = pv.mean(axis=1).values
        ci = tcr(n_) * pv.std(axis=1, ddof=1).fillna(0).values / np.sqrt(n_)
        for c_ in pv.columns:
            f1.add_trace(go.Scatter(x=DAYS, y=pv[c_], mode="lines", line=dict(width=.8, color=hex_rgba(col, .25)), showlegend=False, hoverinfo="skip"), row=1, col=1)
        f1.add_trace(go.Scatter(x=DAYS, y=m_ + ci, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"), row=1, col=1)
        f1.add_trace(go.Scatter(x=DAYS, y=np.clip(m_ - ci, 0, None), mode="lines", line=dict(width=0), fill="tonexty", fillcolor=hex_rgba(col, .2), showlegend=False, hoverinfo="skip"), row=1, col=1)
        f1.add_trace(go.Scatter(x=DAYS, y=m_, mode="lines+markers", name=GROUPS[g]["ad"], line=dict(color=col, width=2.6), marker=dict(size=7, color=col)), row=1, col=1)
    d7f = gstat(7.0)
    ps_ = {}
    if stats is not None:
        for g in gl:
            if g != "K1":
                try:
                    p_ = float(stats.ttest_ind(d7f[g], d7f["K1"], equal_var=False).pvalue)
                except Exception:
                    p_ = 1.0
                ps_[g] = 1.0 if np.isnan(p_) else p_
    adj, run_, m_n = {}, 0.0, len(ps_)
    for i_, (g, p_) in enumerate(sorted(ps_.items(), key=lambda kv: kv[1])):
        run_ = max(run_, (m_n - i_) * p_)
        adj[g] = min(1.0, run_)
    star = lambda p: "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else "ns"
    ymax = max(float(np.max(v)) for v in d7f.values())
    for g in gl:
        f1.add_trace(go.Box(y=d7f[g], x=[GROUPS[g]["ad"]] * len(d7f[g]), name=GROUPS[g]["ad"], marker_color=GROUPS[g]["renk"], boxpoints="all", jitter=.4, pointpos=0, showlegend=False, line=dict(width=1.5)), row=1, col=2)
        if g in adj:
            f1.add_annotation(x=GROUPS[g]["ad"], y=ymax * 1.08, text=star(adj[g]), showarrow=False, font=dict(size=14, color=PAPER), xref="x2", yref="y2")
    ks = [g for g in gl if g != "K1"]
    k1m = float(d7f["K1"].mean())
    inhs = [(k1m - d7f[g]) / k1m * 100 if k1m > 0 else np.zeros(len(d7f[g])) for g in ks]
    f1.add_trace(go.Bar(x=[GROUPS[g]["ad"] for g in ks], y=[float(np.mean(v)) for v in inhs], marker_color=[GROUPS[g]["renk"] for g in ks],
                        error_y=dict(type="data", array=[tcr(len(v)) * float(np.std(v, ddof=1)) / np.sqrt(len(v)) if len(v) > 1 else 0 for v in inhs], color=PAPER, thickness=1.5, width=5), showlegend=False), row=1, col=3)
    for i_, k_ in enumerate(("xaxis", "xaxis2", "xaxis3")):
        f1.add_annotation(text="<b>" + "ABC"[i_] + "</b>", xref="paper", yref="paper", x=f1.layout[k_].domain[0], y=1.1, showarrow=False, font=dict(size=18))
    f1.update_xaxes(title_text="Gün", row=1, col=1)
    f1.update_yaxes(title_text="Koloni alanı (mm²)", row=1, col=1)
    f1.update_yaxes(title_text="7. gün alan (mm²)", row=1, col=2)
    f1.update_yaxes(title_text="İnhibisyon (%)", row=1, col=3)
    f1.update_xaxes(showticklabels=False, row=1, col=2)
    f1.update_xaxes(tickangle=-35, row=1, col=3)
    f1.update_layout(legend=dict(orientation="h", y=-.28, x=0))
    chart(style(f1, 520))
    st.caption("**Şekil 1.** (A) Koloni alanının zamana göre değişimi: kalın çizgi ortalama, gölge %95 güven aralığı, ince çizgiler tek tek tekrarlar. (B) 7. gün alanı, her nokta bir kâğıt, "
               "kutu çeyrekler arası aralık. Yıldızlar negatif kontrole göre Welch t-testi (Holm düzeltmeli): * p<0,05, ** p<0,01, *** p<0,001, ns anlamsız. "
               f"(C) Negatif kontrol ortalamasına göre inhibisyon, ortalama ± %95 GA. n = {len(d7f['K1'])} / grup." + (" **SUNİ VERİ, gerçek deney sonucu değildir.**" if has_syn else ""))
    explain("Şekil 1", "Bilimsel makalelerdeki gibi üç panel: zaman serisi, 7. gün dağılımı ve etki büyüklüğü. Gölge bandı ne kadar dar ve gruplar ne kadar ayrışıksa sonuç o kadar güvenilirdir. "
            "Grafik sağ üstündeki kamera düğmesi 3 kat çözünürlükte PNG indirir. Kenar çubuğundaki 'Yayın modu' beyaz zeminli, serif yazılı sürüm verir.")

# ---------- YEDEK (bulutta oturum verisi geçicidir)
import io, zipfile
TB = {"gunluk": "log", "kaynakca": "refs", "recete": "recete", "literatur": "lit", "pilot": "pilot", "dogrulama": "val", "kutle": "kutle"}
with st.sidebar:
    st.markdown("### Yedek")
    st.caption("Bulutta veriler yalnızca bu oturumda tutulur. Çıkmadan önce yedeği indir.")
    zb = io.BytesIO()
    with zipfile.ZipFile(zb, "w") as zf:
        for n_, k_ in TB.items():
            d_ = st.session_state.get(k_)
            if d_ is not None and len(d_):
                zf.writestr(n_ + ".csv", d_.to_csv(index=False))
    st.download_button("Tüm verileri indir (.zip)", zb.getvalue(), "murekkep_yedek.zip", "application/zip")
    rz = st.file_uploader("Yedeği geri yükle", type="zip", key="restore")
    if rz is not None and st.button("Geri yükle"):
        with zipfile.ZipFile(rz) as zf:
            for n_, k_ in TB.items():
                if n_ + ".csv" in zf.namelist():
                    st.session_state[k_] = pd.read_csv(zf.open(n_ + ".csv"))
                    st.session_state.pop(k_ + "_ed", None)
        if "log" in st.session_state:
            for c_ in LOG_COLS:
                if c_ not in st.session_state.log:
                    st.session_state.log[c_] = "GERÇEK" if c_ == "veri_turu" else np.nan
        st.rerun()
