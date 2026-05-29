import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Sleep Health Dashboard",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 2rem 3rem; max-width: 1300px; }

  .dash-header {
      background: linear-gradient(135deg, #0f1923 0%, #1a2a3a 100%);
      border-radius: 16px; padding: 2rem 2.5rem; margin-bottom: 2rem;
      border: 1px solid #2a3a4a;
  }
  .dash-title  { font-size: 28px; font-weight: 600; color: #e8f4fd; margin: 0; letter-spacing: -0.5px; }
  .dash-subtitle { font-size: 14px; color: #7a9bb5; margin-top: 6px; }
  .dash-badge {
      display: inline-block; background: rgba(56,138,221,0.15); color: #6ab4f5;
      border: 1px solid rgba(56,138,221,0.3); border-radius: 99px;
      padding: 3px 10px; font-size: 12px; font-family: 'DM Mono', monospace; margin-top: 10px;
  }

  .stTabs [data-baseweb="tab-list"] { gap: 4px; background: #f0f4f8; padding: 4px; border-radius: 12px; }
  .stTabs [data-baseweb="tab"]      { border-radius: 9px; font-size: 13px; font-weight: 500; padding: 8px 16px; color: #5a7a9a; }
  .stTabs [aria-selected="true"]    { background: white !important; color: #1a3a5a !important; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }

  .q-card    { background: #f8fafc; border: 1px solid #e2eaf2; border-radius: 14px; padding: 1.25rem 1.5rem; margin-bottom: 1.25rem; }
  .q-number  { font-family: 'DM Mono', monospace; font-size: 11px; font-weight: 500; color: #378ADD; text-transform: uppercase; letter-spacing: 0.08em; }
  .q-text    { font-size: 15px; font-weight: 500; color: #1a2a3a; margin-top: 4px; line-height: 1.5; }

  .insight-box {
      background: #eef6ff; border-left: 3px solid #378ADD;
      border-radius: 0 10px 10px 0; padding: 0.75rem 1rem;
      font-size: 13px; color: #1a3a5a; line-height: 1.6; margin-top: 1rem;
  }
  .click-hint {
      background: #fff8e1; border-left: 3px solid #f9a825;
      border-radius: 0 10px 10px 0; padding: 0.6rem 1rem;
      font-size: 12px; color: #6d4c0f; margin-bottom: 0.75rem;
  }
  .badge-who-ok  { display:inline-block; background:#e8f5e9; color:#2e7d32; border-radius:99px; padding:2px 10px; font-size:12px; font-weight:500; }
  .badge-who-low { display:inline-block; background:#fdecea; color:#c62828; border-radius:99px; padding:2px 10px; font-size:12px; font-weight:500; }
  hr { border: none; border-top: 1px solid #e2eaf2; margin: 1.5rem 0; }
  .stSlider > label, .stMultiSelect > label, .stSelectbox > label { font-size: 13px !important; color: #4a6a8a !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PLOTLY LAYOUT DEFAULTS  (fix warna grafik)
# ─────────────────────────────────────────────
CHART_FONT   = dict(family="DM Sans", size=12, color="#1a2a3a")
AXIS_BASE    = dict(
    gridcolor="#dde6f0",
    linecolor="#b0bec5",
    tickfont=dict(color="#334455", size=11),
    showline=True,
    zeroline=False,
)
CHART_LAYOUT = dict(
    plot_bgcolor="#ffffff",
    paper_bgcolor="#ffffff",
    font=CHART_FONT,
)

def ax(title_text=None, **kwargs):
    """Build an axis dict with consistent style + optional title."""
    d = dict(**AXIS_BASE, **kwargs)
    if title_text is not None:
        d["title"] = dict(text=title_text, font=dict(color="#1a2a3a", size=12))
    return d

def apply_base_layout(fig, **extra):
    """Apply consistent colors to any figure."""
    fig.update_layout(**CHART_LAYOUT, **extra)
    fig.update_xaxes(**AXIS_BASE)
    fig.update_yaxes(**AXIS_BASE)
    return fig

# ─────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    return pd.read_csv("sleep_health_clean.csv")

df = load_data()

RISK_COLORS = {"Low Risk": "#4caf50", "Medium Risk": "#f9a825", "High Risk": "#e53935"}
RISK_ORDER  = ["Low Risk", "Medium Risk", "High Risk"]
MEDIC_OCCS  = ["Doctor", "Nurse"]

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="dash-header">
  <div class="dash-title">🌙 Sleep Health & Lifestyle Risk Dashboard</div>
  <div class="dash-subtitle">Analisis interaktif hubungan gaya hidup, pekerjaan, dan risiko kesehatan tidur</div>
  <div class="dash-badge">n = {len(df)} responden · Sleep Health and Lifestyle Dataset</div>
</div>
""", unsafe_allow_html=True)

tab0, tab1, tab2, tab3, tab4 = st.tabs([
    "📖  Dataset",
    "🔴  Q1 · Pekerjaan & Zona Risiko",
    "🌙  Q2 · Durasi Tidur",
    "🩺  Q3 · Medis vs Non-Medis",
    "👥  Q4 · Kelompok Usia",
])

# ══════════════════════════════════════════════
# TAB 0 — DATA DICTIONARY
# ══════════════════════════════════════════════
with tab0:
    st.markdown("""
    <div class="q-card">
      <div class="q-number">Tentang Dataset</div>
      <div class="q-text">Sleep Health and Lifestyle Dataset berisi data dari 374 responden
      yang dikumpulkan untuk memahami hubungan antara kebiasaan tidur, gaya hidup, dan kondisi kesehatan.
      Berikut penjelasan setiap kolom dalam dataset ini.</div>
    </div>
    """, unsafe_allow_html=True)

    dict_data = [
        ("🪪", "Person ID",               "Nomor urut unik untuk membedakan setiap responden.",                                                                                        "Angka 1–374"),
        ("⚧",  "Gender",                  "Jenis kelamin responden.",                                                                                                                 "Male / Female"),
        ("🎂", "Age",                      "Usia responden saat data dikumpulkan.",                                                                                                    "27–59 tahun"),
        ("💼", "Occupation",               "Pekerjaan utama responden sehari-hari.",                                                                                                   "Doctor, Nurse, Teacher, Engineer, Lawyer, dll."),
        ("😴", "Sleep Duration",           "Berapa jam responden tidur setiap harinya. WHO merekomendasikan minimal 7 jam per malam.",                                                 "5,8–8,5 jam"),
        ("⭐", "Quality of Sleep",         "Seberapa puas responden dengan kualitas tidurnya, dinilai sendiri dengan skala 1–10. Nilai 10 berarti tidur sangat nyenyak.",              "Skala 4–9"),
        ("🏃", "Physical Activity Level",  "Berapa menit per hari responden berolahraga atau beraktivitas fisik.",                                                                     "30–90 menit/hari"),
        ("😰", "Stress Level",             "Seberapa stres yang dirasakan responden, dinilai sendiri dengan skala 1–10. Nilai 10 berarti sangat stres.",                               "Skala 3–8"),
        ("⚖️", "BMI Category",             "Kategori berat badan berdasarkan tinggi dan berat badan. Normal artinya berat badan ideal, Overweight artinya kelebihan berat badan.",    "Normal / Overweight / Obese"),
        ("🩸", "Blood Pressure",           "Tekanan darah ditulis dalam format Sistolik/Diastolik. Tekanan darah normal sekitar 120/80 mmHg.",                                        "Contoh: 120/80, 140/90"),
        ("💓", "Heart Rate",               "Detak jantung saat istirahat. Detak jantung normal orang dewasa adalah 60–100 bpm.",                                                      "65–86 bpm"),
        ("👟", "Daily Steps",              "Rata-rata jumlah langkah kaki per hari. Rekomendasi umum adalah 10.000 langkah/hari.",                                                     "3.000–10.000 langkah"),
        ("🛌", "Sleep Disorder",           "Gangguan tidur yang didiagnosis secara klinis. Insomnia = sulit tidur; Sleep Apnea = napas terhenti saat tidur.",                          "None / Insomnia / Sleep Apnea"),
        ("🚦", "Risk Level",               "Tingkat risiko kesehatan tidur yang diturunkan dari kombinasi BMI, gangguan tidur, dan tingkat stres. Ini adalah kolom target analisis.",  "Low Risk / Medium Risk / High Risk"),
    ]

    for icon, col_name, desc, rang in dict_data:
        st.markdown(f"""
        <div style="display:flex;align-items:flex-start;gap:14px;padding:14px 16px;
                    background:white;border:1px solid #e2eaf2;border-radius:12px;margin-bottom:8px;">
          <div style="font-size:22px;min-width:32px;text-align:center;margin-top:2px">{icon}</div>
          <div style="flex:1">
            <div style="font-size:13px;font-weight:600;color:#1a2a3a;font-family:DM Mono,monospace">{col_name}</div>
            <div style="font-size:13px;color:#334455;margin-top:3px;line-height:1.55">{desc}</div>
            <div style="font-size:11px;color:#7a9bb5;margin-top:4px">📐 {rang}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="insight-box" style="margin-top:1.25rem">
      📊 <b>Ringkasan dataset:</b> Total <b>{len(df)} responden</b> ·
      {df['Gender'].value_counts().get('Male', 0)} laki-laki &
      {df['Gender'].value_counts().get('Female', 0)} perempuan ·
      Rentang usia {int(df['Age'].min())}–{int(df['Age'].max())} tahun ·
      {df['Occupation'].nunique()} jenis pekerjaan ·
      {(df['Risk Level']=='High Risk').sum()} responden High Risk
      ({(df['Risk Level']=='High Risk').mean()*100:.1f}%)
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# Q1 — SCATTER (on_select) + BAR BAWAH
# ══════════════════════════════════════════════
with tab1:
    st.markdown("""
    <div class="q-card">
      <div class="q-number">Pertanyaan 1</div>
      <div class="q-text">Pekerjaan apa yang memiliki rata-rata Physical Activity Level ≤ 45
      <em>sekaligus</em> Stress Level ≥ 7, dan berapa persen individu pada profesi tersebut
      yang tergolong High Risk?</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="click-hint">
       <b>Klik salah satu lingkaran pekerjaan</b> pada scatter plot untuk melihat
      distribusi Risk Level-nya di bawah.
    </div>
    """, unsafe_allow_html=True)

    # ── Aggregate ──
    occ_agg = (
        df.groupby("Occupation")
        .agg(n=("Occupation","count"),
             avg_PAL=("Physical Activity Level","mean"),
             avg_Stress=("Stress Level","mean"))
        .reset_index()
    )
    risk_pct = (
        df.groupby(["Occupation","Risk Level"]).size()
        .reset_index(name="cnt")
        .pivot(index="Occupation", columns="Risk Level", values="cnt")
        .fillna(0)
    )
    for c in RISK_ORDER:
        if c not in risk_pct.columns:
            risk_pct[c] = 0
    risk_pct["total"] = risk_pct[RISK_ORDER].sum(axis=1)
    for c in RISK_ORDER:
        risk_pct[f"pct_{c}"] = (risk_pct[c] / risk_pct["total"] * 100).round(1)
    occ_agg = occ_agg.merge(
        risk_pct[["pct_Low Risk","pct_Medium Risk","pct_High Risk"]], on="Occupation"
    )
    occ_agg["target"] = (occ_agg["avg_PAL"] <= 45) & (occ_agg["avg_Stress"] >= 7)
    occ_agg["color"]  = occ_agg["target"].map({True: "#e53935", False: "#378ADD"})
    occ_agg["size"]   = (occ_agg["n"] * 1.8).clip(lower=14)

    # ── Build scatter — satu trace per pekerjaan agar on_select bisa baca curveNumber ──
    fig_sc = go.Figure()

    fig_sc.add_shape(type="rect",
        x0=occ_agg["avg_PAL"].min()-2, x1=45,
        y0=7, y1=occ_agg["avg_Stress"].max()+0.5,
        fillcolor="rgba(229,57,53,0.06)", line_width=0)
    fig_sc.add_vline(x=45, line_dash="dash", line_color="#e53935", line_width=1.5, opacity=0.7)
    fig_sc.add_hline(y=7,  line_dash="dash", line_color="#e53935", line_width=1.5, opacity=0.7)
    fig_sc.add_annotation(x=37, y=occ_agg["avg_Stress"].max()+0.3,
        text="<b>ZONA TARGET</b><br>PAL ≤ 45 & Stress ≥ 7",
        showarrow=False, font=dict(size=10, color="#c62828"),
        bgcolor="rgba(255,235,235,0.9)", bordercolor="#e53935", borderwidth=1)
    fig_sc.add_annotation(x=65, y=3.5,
        text="  Zona Aman  <br>  PAL tinggi & Stress rendah  ",
        showarrow=False, font=dict(size=10, color="#2e7d32"),
        bgcolor="rgba(232,245,233,0.9)", bordercolor="#4caf50", borderwidth=1,
        borderpad=8)

    for _, row in occ_agg.iterrows():
        fig_sc.add_trace(go.Scatter(
            x=[row["avg_PAL"]], y=[row["avg_Stress"]],
            mode="markers+text",
            marker=dict(size=row["size"], color=row["color"],
                        opacity=0.88, line=dict(width=2, color="white")),
            text=[f"<b>{row['Occupation']}</b>"],
            textposition="top center",
            textfont=dict(size=9,
                          color="#c62828" if row["target"] else "#1a2a3a",
                          family="DM Sans"),
            name=row["Occupation"],
            hovertemplate=(
                f"<b>{row['Occupation']}</b><br>"
                f"n: jumlah responden dari profesi ini = {row['n']}<br>"
                f"Avg PAL: rata-rata menit olahraga/hari = {row['avg_PAL']:.1f}<br>"
                f"Avg Stress: rata-rata tingkat stres (1–10) = {row['avg_Stress']:.1f}<br>"
                f"─────────────────<br>"
                f"High Risk: {row['pct_High Risk']:.1f}%<br>"
                f"Medium Risk: {row['pct_Medium Risk']:.1f}%<br>"
                f"Low Risk: {row['pct_Low Risk']:.1f}%<extra></extra>"
            ),
            showlegend=False,
        ))

    apply_base_layout(fig_sc,
        height=460,
        xaxis=dict(**ax("Rata-rata Physical Activity Level (PAL)")),
        yaxis=dict(**ax("Rata-rata Stress Level")),
        margin=dict(l=60, r=30, t=40, b=60),
    )

    # on_select — trigger saat user klik titik
    event = st.plotly_chart(fig_sc, use_container_width=True,
                            on_select="rerun", key="scatter_q1")

    # ── Baca hasil klik ──
    selected_occ = None
    if event and event.selection and event.selection.get("points"):
        pt          = event.selection["points"][0]
        curve_idx   = pt.get("curve_number", 0)
        # curve 0 = shape/annotation, trace dimulai dari indeks 0 (sesuai urutan add_trace)
        if 0 <= curve_idx < len(occ_agg):
            selected_occ = occ_agg.iloc[curve_idx]["Occupation"]

    # ── Panel bawah: tampil setelah klik ──
    if selected_occ is not None:
        occ_row  = occ_agg[occ_agg["Occupation"] == selected_occ].iloc[0]
        is_target = bool(occ_row["target"])

        st.markdown(f"### {selected_occ}")

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Jumlah (n)",   int(occ_row["n"]))
        c2.metric("Avg PAL",      f"{occ_row['avg_PAL']:.1f}")
        c3.metric("Avg Stress",   f"{occ_row['avg_Stress']:.1f}")
        c4.metric("% High Risk",  f"{occ_row['pct_High Risk']:.1f}%",
                  delta="⚠ Zona Target" if is_target else "Di luar zona",
                  delta_color="inverse" if is_target else "off")
        c5.metric("% Low Risk",   f"{occ_row['pct_Low Risk']:.1f}%")

        occ_df  = df[df["Occupation"] == selected_occ]
        rc_sel  = occ_df["Risk Level"].value_counts().reindex(RISK_ORDER, fill_value=0)
        pct_sel = (rc_sel / rc_sel.sum() * 100).round(1)

        fig_dist = go.Figure()
        for risk in RISK_ORDER:
            fig_dist.add_trace(go.Bar(
                x=[risk], y=[pct_sel[risk]], name=risk,
                marker_color=RISK_COLORS[risk],
                text=[f"{pct_sel[risk]:.1f}%"], textposition="outside",
                textfont=dict(color="#1a2a3a", size=12),
                width=0.45,
            ))
        apply_base_layout(fig_dist,
            height=300, showlegend=False,
            title=dict(text=f"Distribusi Risk Level — {selected_occ}",
                       font=dict(size=14, color="#1a2a3a")),
            yaxis=dict(**ax("Persentase (%)"), range=[0,115]),
            xaxis=dict(**ax("Risk Level")),
            margin=dict(l=60, r=30, t=50, b=50), bargap=0.35,
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    target_list = occ_agg[occ_agg["target"]]["Occupation"].tolist()
    non_target_list = occ_agg[~occ_agg["target"]]["Occupation"].tolist()
    st.markdown(f"""
    <div class="insight-box">
      💡 <b>Insight:</b>
      Titik <span style="color:#e53935;font-weight:600">merah</span> menandai pekerjaan yang masuk
      <b>zona target</b> — yaitu profesi dengan rata-rata olahraga ≤ 45 menit/hari <em>dan</em>
      tingkat stres ≥ 7. Terdapat <b>{len(target_list)} pekerjaan</b> dalam zona ini:
      <b>{", ".join(target_list)}</b>.
      Titik <span style="color:#378ADD;font-weight:600">biru</span> ({len(non_target_list)} pekerjaan)
      berada di luar zona target karena memiliki aktivitas fisik lebih tinggi atau tingkat stres lebih rendah.
      Profesi zona merah cenderung memiliki proporsi High Risk lebih tinggi —
      <b>Sales Representative</b> bahkan mencapai High Risk 100% dengan rata-rata olahraga terendah (30 menit/hari).
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# Q2 — SLEEP DURATION (tidak berubah, hanya fix warna)
# ══════════════════════════════════════════════
with tab2:
    st.markdown("""
    <div class="q-card">
      <div class="q-number">Pertanyaan 2</div>
      <div class="q-text">Bagaimana rata-rata Sleep Duration antara kelompok Low, Medium, dan High Risk —
      dan berapa persen individu di tiap kelompok yang tidur di bawah 7 jam (standar WHO)?</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    for col, risk in zip([c1, c2, c3], RISK_ORDER):
        sub     = df[df["Risk Level"] == risk]
        avg_sl  = sub["Sleep Duration"].mean()
        pct_low = (sub["Sleep Duration"] < 7).mean() * 100
        col.metric(f"Avg Sleep — {risk}", f"{avg_sl:.2f} jam",
                   delta=f"{pct_low:.1f}% tidur < 7 jam", delta_color="inverse")

    st.markdown("---")

    fig_box = go.Figure()
    for risk in RISK_ORDER:
        fig_box.add_trace(go.Box(
            y=df[df["Risk Level"] == risk]["Sleep Duration"],
            name=risk, marker_color=RISK_COLORS[risk],
            boxmean=True, line_width=2,
            line_color=RISK_COLORS[risk],
            hovertemplate="%{y:.2f} jam<extra></extra>",
            hoverlabel=dict(namelength=0),
        ))
    fig_box.add_hline(y=7, line_dash="dash", line_color="#e53935", line_width=2,
                      annotation_text="Standar WHO (7 jam)",
                      annotation_position="top right",
                      annotation_font=dict(color="#e53935", size=11))
    apply_base_layout(fig_box,
        height=340,
        title=dict(text="Distribusi Sleep Duration per Risk Level",
                   font=dict(size=14, color="#1a2a3a")),
        yaxis=dict(**ax("Sleep Duration (jam)")),
        margin=dict(l=60, r=30, t=50, b=50), showlegend=False,
    )
    st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")

    sleep_val = st.slider(
        "Pilih durasi tidur untuk melihat distribusi Risk Level:",
        min_value=float(df["Sleep Duration"].min()),
        max_value=float(df["Sleep Duration"].max()),
        value=7.0, step=0.1, format="%.1f jam",
    )
    who_status = sleep_val >= 7
    badge = ('<span class="badge-who-ok">✓ Memenuhi standar WHO (≥ 7 jam)</span>'
             if who_status else
             '<span class="badge-who-low">⚠ Di bawah standar WHO (< 7 jam)</span>')
    st.markdown(f"**Durasi dipilih: {sleep_val:.1f} jam** &nbsp; {badge}", unsafe_allow_html=True)

    tolerance = 0.3
    filtered  = df[(df["Sleep Duration"] >= sleep_val - tolerance) &
                   (df["Sleep Duration"] <= sleep_val + tolerance)]

    if len(filtered) == 0:
        st.info("Tidak ada data pada rentang durasi ini. Coba geser slider sedikit.")
    else:
        rc_q2  = filtered["Risk Level"].value_counts().reindex(RISK_ORDER, fill_value=0)
        pct_q2 = (rc_q2 / rc_q2.sum() * 100).round(1)

        col_chart, col_side = st.columns([2, 1])
        with col_chart:
            fig_bar = go.Figure()
            for risk in RISK_ORDER:
                fig_bar.add_trace(go.Bar(
                    x=[risk], y=[pct_q2[risk]], name=risk,
                    marker_color=RISK_COLORS[risk],
                    text=[f"{pct_q2[risk]:.1f}%"], textposition="outside",
                    textfont=dict(color="#1a2a3a", size=12),
                    width=0.45,
                ))
            apply_base_layout(fig_bar,
                height=320, showlegend=False,
                title=dict(
                    text=f"Risk Level · Sleep {sleep_val-tolerance:.1f}–{sleep_val+tolerance:.1f} jam  (n={len(filtered)})",
                    font=dict(size=13, color="#1a2a3a")),
                yaxis=dict(**ax("%"), range=[0,115]),
                xaxis=dict(**ax("Risk Level")),
                margin=dict(l=60, r=30, t=50, b=50), bargap=0.4,
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_side:
            st.markdown("**Breakdown:**")
            for risk in RISK_ORDER:
                pct = pct_q2[risk]; cnt = int(rc_q2[risk]); clr = RISK_COLORS[risk]
                st.markdown(
                    f'<div style="margin:8px 0;padding:10px 14px;background:white;'
                    f'border-left:4px solid {clr};border-radius:0 8px 8px 0;'
                    f'border:1px solid #e2eaf2;border-left:4px solid {clr}">'
                    f'<div style="font-size:11px;color:#7a9bb5">{risk}</div>'
                    f'<div style="font-size:20px;font-weight:600;color:{clr};'
                    f'font-family:DM Mono,monospace">{pct:.1f}%</div>'
                    f'<div style="font-size:11px;color:#aaa">n = {cnt}</div></div>',
                    unsafe_allow_html=True)

        hr_pct = pct_q2["High Risk"]; lr_pct = pct_q2["Low Risk"]
        insight = (
            f"Pada durasi {sleep_val:.1f} jam (di bawah standar WHO), "
            f"proporsi High Risk adalah {hr_pct:.1f}%. "
            "Kurang tidur berkorelasi kuat dengan peningkatan risk level."
            if not who_status else
            f"Pada durasi {sleep_val:.1f} jam (memenuhi standar WHO), "
            f"Low Risk mendominasi ({lr_pct:.1f}%). "
            "Tidur cukup secara signifikan menurunkan proporsi High Risk."
        )
        st.markdown(f'<div class="insight-box">💡 <b>Insight:</b> {insight}</div>',
                    unsafe_allow_html=True)


# ══════════════════════════════════════════════
# Q3 — MEDIS vs NON-MEDIS (hanya fix warna)
# ══════════════════════════════════════════════
with tab3:
    st.markdown("""
    <div class="q-card">
      <div class="q-number">Pertanyaan 3</div>
      <div class="q-text">Seberapa besar selisih rata-rata Daily Steps dan Physical Activity Level
      antara tenaga medis (Doctor & Nurse) dan profesi non-medis — dan apakah perbedaan aktivitas
      itu tercermin pada distribusi Risk Level?</div>
    </div>
    """, unsafe_allow_html=True)

    all_occs      = sorted(df["Occupation"].unique())
    non_medic_all = [o for o in all_occs if o not in MEDIC_OCCS]

    col_fl, col_fr = st.columns(2)
    with col_fl:
        sel_medic = st.multiselect("🩺 Pilih pekerjaan MEDIS:",
                                   options=MEDIC_OCCS, default=MEDIC_OCCS)
    with col_fr:
        sel_nonmedic = st.multiselect("Pilih pekerjaan NON-MEDIS:",
                                      options=non_medic_all, default=non_medic_all)

    df_med = df[df["Occupation"].isin(sel_medic)]    if sel_medic    else pd.DataFrame(columns=df.columns)
    df_non = df[df["Occupation"].isin(sel_nonmedic)] if sel_nonmedic else pd.DataFrame(columns=df.columns)

    def avg_fmt(series):
        return f"{series.mean():.1f}" if len(series) > 0 else "–"

    cm1, cm2, cm3, cm4 = st.columns(4)
    cm1.metric("Medis · Avg PAL",      avg_fmt(df_med["Physical Activity Level"]) if len(df_med) else "–")
    cm2.metric("Non-medis · Avg PAL",  avg_fmt(df_non["Physical Activity Level"]) if len(df_non) else "–")
    cm3.metric("Medis · Avg Steps",    f"{df_med['Daily Steps'].mean():,.0f}" if len(df_med) else "–")
    cm4.metric("Non-medis · Avg Steps",f"{df_non['Daily Steps'].mean():,.0f}" if len(df_non) else "–")

    st.markdown("---")

    def build_risk_bar(data, title):
        if len(data) == 0:
            fig = go.Figure()
            apply_base_layout(fig, height=300, title=title,
                annotations=[dict(text="Tidak ada data dipilih", showarrow=False,
                                  font=dict(size=13, color="#aaa"),
                                  xref="paper", yref="paper", x=0.5, y=0.5)])
            return fig
        rc   = data["Risk Level"].value_counts().reindex(RISK_ORDER, fill_value=0)
        pcts = (rc / rc.sum() * 100).round(1)
        fig  = go.Figure()
        for risk in RISK_ORDER:
            fig.add_trace(go.Bar(
                x=[risk], y=[pcts[risk]], name=risk,
                marker_color=RISK_COLORS[risk],
                text=[f"{pcts[risk]:.1f}%"], textposition="outside",
                textfont=dict(color="#1a2a3a", size=12),
                width=0.45,
            ))
        apply_base_layout(fig,
            height=310, showlegend=False,
            title=dict(text=f"{title} (n={len(data)})", font=dict(size=13, color="#1a2a3a")),
            yaxis=dict(**ax("%"), range=[0,115]),
            xaxis=dict(**ax("Risk Level")),
            margin=dict(l=50, r=20, t=50, b=50), bargap=0.4,
        )
        return fig

    col_l, col_r = st.columns(2)
    with col_l:
        st.plotly_chart(build_risk_bar(df_med, "Tenaga Medis"), use_container_width=True)
    with col_r:
        st.plotly_chart(build_risk_bar(df_non, "Non-Medis"), use_container_width=True)

    all_sel = sel_medic + sel_nonmedic
    if all_sel:
        st.markdown("**Perbandingan PAL dan Daily Steps per pekerjaan:**")
        occ_comp = (
            df[df["Occupation"].isin(all_sel)]
            .groupby("Occupation")
            .agg(avg_PAL=("Physical Activity Level","mean"),
                 avg_steps=("Daily Steps","mean"))
            .reset_index()
            .sort_values("avg_PAL", ascending=True)
        )
        occ_comp["group"] = occ_comp["Occupation"].apply(
            lambda o: "Medis" if o in MEDIC_OCCS else "Non-Medis")

        fig_comp = make_subplots(rows=1, cols=2,
            subplot_titles=["Rata-rata Physical Activity Level", "Rata-rata Daily Steps"],
            horizontal_spacing=0.12)

        added_legends = set()
        for _, row in occ_comp.iterrows():
            color   = "#4caf50" if row["group"] == "Medis" else "#f9a825"
            showleg = row["group"] not in added_legends
            added_legends.add(row["group"])
            for col_idx, (xval, fmt) in enumerate(
                    [(row["avg_PAL"], f"{row['avg_PAL']:.1f}"),
                     (row["avg_steps"], f"{row['avg_steps']:,.0f}")], start=1):
                fig_comp.add_trace(go.Bar(
                    y=[row["Occupation"]], x=[xval], orientation="h",
                    marker_color=color, name=row["group"],
                    text=[fmt], textposition="outside",
                    textfont=dict(color="#1a2a3a", size=11),
                    showlegend=(showleg and col_idx == 1),
                    legendgroup=row["group"],
                ), row=1, col=col_idx)

        fig_comp.add_vline(x=45, row=1, col=1,
                           line_dash="dash", line_color="#e53935", line_width=1.5, opacity=0.6)
        apply_base_layout(fig_comp,
            height=max(300, len(all_sel)*40+100),
            margin=dict(l=170, r=60, t=60, b=40),
            legend=dict(orientation="h", yanchor="bottom", y=1.08, x=0,
                        font=dict(color="#1a2a3a")),
            bargap=0.3,
        )
        st.plotly_chart(fig_comp, use_container_width=True)

    med_hr  = (df_med["Risk Level"] == "High Risk").mean()*100 if len(df_med) else 0
    non_hr  = (df_non["Risk Level"] == "High Risk").mean()*100 if len(df_non) else 0
    med_pal = df_med["Physical Activity Level"].mean() if len(df_med) else 0
    non_pal = df_non["Physical Activity Level"].mean() if len(df_non) else 0
    st.markdown(f"""
    <div class="insight-box">
      💡 <b>Insight:</b>
      Tenaga medis (n={len(df_med)}) memiliki rata-rata PAL {med_pal:.1f} dan High Risk {med_hr:.1f}%,
      sedangkan non-medis (n={len(df_non)}) PAL {non_pal:.1f} dan High Risk {non_hr:.1f}%.
      Meski beberapa profesi medis memiliki PAL lebih tinggi, tingkat stres yang juga tinggi
      membuat proporsi High Risk-nya tidak selalu lebih rendah dari non-medis.
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════
# Q4 — KELOMPOK USIA (hanya fix warna)
# ══════════════════════════════════════════════
with tab4:
    st.markdown("""
    <div class="q-card">
      <div class="q-number">Pertanyaan 4</div>
      <div class="q-text">Bagaimana distribusi Risk Level antara kelompok usia 27–35, 36–45,
      dan 46–59 tahun — dan kelompok usia mana yang memiliki proporsi High Risk tertinggi?</div>
    </div>
    """, unsafe_allow_html=True)

    age_range = st.slider(
        "👥 Pilih rentang usia:",
        min_value=int(df["Age"].min()), max_value=int(df["Age"].max()),
        value=(int(df["Age"].min()), int(df["Age"].max())), step=1,
    )
    age_min, age_max = age_range
    st.caption(f"Rentang aktif: **{age_min} – {age_max} tahun** "
               f"(n = {len(df[(df['Age']>=age_min)&(df['Age']<=age_max)])} responden)")

    df_age = df[(df["Age"] >= age_min) & (df["Age"] <= age_max)].copy()

    if len(df_age) == 0:
        st.warning("Tidak ada data pada rentang usia ini.")
    else:
        co1, co2, co3, co4 = st.columns(4)
        co1.metric("Jumlah responden", len(df_age))
        for col, risk in zip([co2, co3, co4], RISK_ORDER):
            col.metric(f"% {risk}", f"{(df_age['Risk Level']==risk).mean()*100:.1f}%")

        st.markdown("---")

        # 1 stacked bar untuk seluruh range yang dipilih
        rc_age  = df_age["Risk Level"].value_counts().reindex(RISK_ORDER, fill_value=0)
        pct_age = (rc_age / rc_age.sum() * 100).round(1)
        label   = f"Usia {age_min}–{age_max} thn"

        fig_stacked = go.Figure()
        for risk in RISK_ORDER:
            fig_stacked.add_trace(go.Bar(
                x=[label], y=[pct_age[risk]], name=risk,
                marker_color=RISK_COLORS[risk],
                text=[f"{pct_age[risk]:.1f}%" if pct_age[risk] > 3 else ""],
                textposition="inside",
                textfont=dict(size=13, color="white"),
                width=0.35,
            ))
        fig_stacked.add_annotation(
            x=label, y=-7, text=f"n={len(df_age)}",
            showarrow=False, font=dict(size=10, color="#334455"), yref="y")
        apply_base_layout(fig_stacked,
            barmode="stack", height=380,
            title=dict(text=f"Distribusi Risk Level · Usia {age_min}–{age_max} tahun",
                       font=dict(size=14, color="#1a2a3a")),
            xaxis=dict(**ax()),
            yaxis=dict(**ax("%"), range=[0,105]),
            margin=dict(l=60, r=30, t=50, b=70),
            legend=dict(orientation="h", yanchor="bottom", y=1.02,
                        xanchor="right", x=1, font=dict(color="#1a2a3a")),
            bargap=0.3,
        )
        st.plotly_chart(fig_stacked, use_container_width=True)

        st.markdown("**Tren proporsi High Risk per usia dalam rentang yang dipilih:**")
        age_trend = (
            df_age.groupby("Age")
            .apply(lambda x: (x["Risk Level"]=="High Risk").mean()*100)
            .reset_index(name="pct_HR")
        )
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=age_trend["Age"], y=age_trend["pct_HR"].round(1),
            mode="lines+markers",
            line=dict(color="#e53935", width=2.5),
            marker=dict(size=7, color="#e53935", line=dict(width=1.5, color="white")),
            fill="tozeroy", fillcolor="rgba(229,57,53,0.08)",
            hovertemplate="Usia %{x}<br>High Risk: %{y:.1f}%<extra></extra>",
        ))
        apply_base_layout(fig_trend,
            height=270,
            xaxis=dict(**ax("Usia"), dtick=2),
            yaxis=dict(**ax("% High Risk"), range=[0,105]),
            margin=dict(l=60, r=30, t=20, b=50),
            showlegend=False,
        )
        st.plotly_chart(fig_trend, use_container_width=True)

        st.markdown(f"""
        <div class="insight-box">
          💡 <b>Insight:</b>
          Dalam rentang usia <b>{age_min}–{age_max} tahun</b> (n={len(df_age)}),
          proporsi High Risk sebesar <b>{pct_age["High Risk"]:.1f}%</b>,
          Medium Risk {pct_age["Medium Risk"]:.1f}%, dan
          Low Risk {pct_age["Low Risk"]:.1f}%.
          Secara keseluruhan, High Risk meningkat seiring bertambahnya usia:
          13.8% (27–35) → 21.8% (36–45) → 36.4% (46–59 thn).
        </div>
        """, unsafe_allow_html=True)
