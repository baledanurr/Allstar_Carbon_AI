
from pathlib import Path
import html
import json
import math

import joblib
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from assets.planet import planet_svg
from model_logic import predict, get_level


# ==========================================
# 1. GENEL AYARLAR
# ==========================================

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Allstar Carbon AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown(
    "<style>"
    + (ROOT / "assets/styles.css").read_text(encoding="utf-8")
    + "</style>",
    unsafe_allow_html=True
)

st.markdown("""
<style>

[data-testid="stToolbar"] {
    display: none;
}

#MainMenu, footer {
    visibility: hidden;
}

.stButton > button {
    transition: all .25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
}

.stButton > button:active {
    transform: scale(.97);
}

.stButton > button:disabled {
    background: #E5EFD9 !important;
    color: #248A60 !important;
    border: 1px solid #A6D96A !important;
}


/* EKO LAB */

.ecolab-intro {
    background: #E8F0E3;
    border-radius: 20px;
    padding: 26px;
    margin: 12px 0 20px;
}

.ecolab-tag {
    font-size: 13px;
    color: #248A60;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 14px;
}

.ecolab-title {
    font-size: 30px;
    font-weight: 800;
    color: #102E25;
    margin-bottom: 12px;
    letter-spacing: -.8px;
}

.ecolab-description {
    color: #476457;
    font-size: 17px;
    line-height: 1.7;
}


/* SEÇİM KARTLARI */

div[class*="st-key-lab_choice_"] button {
    width: 100%;
    min-height: 70px;
    border: 1px solid #D2E0CE !important;
    border-radius: 14px !important;
    background: #FFFFFF !important;
    color: #102E25 !important;
    padding: 14px 20px !important;
    justify-content: flex-start !important;
    text-align: left !important;
    box-shadow: none !important;
}

div[class*="st-key-lab_choice_"] button p {
    font-size: 17px !important;
    font-weight: 650 !important;
    color: #102E25 !important;
}

div[class*="st-key-lab_choice_"] button[kind="primary"] {
    background: #DFECD5 !important;
    border: 2px solid #248A60 !important;
    color: #102E25 !important;
}

div[class*="st-key-lab_choice_"] button:hover {
    background: #E8F0E3 !important;
    border-color: #248A60 !important;
}


/* SEÇİM ÖZETİ */

.lab-summary {
    background: #102E25;
    border-radius: 20px;
    padding: 26px;
    color: white !important;
    margin: 18px 0;
    animation: ecoAppear .45s ease-out;
}

.lab-summary-number {
    color: #A6D96A !important;
    font-size: 35px;
    font-weight: 850;
    margin-bottom: 10px;
}

.lab-summary-text {
    color: #FFFFFF !important;
    font-size: 17px;
    margin-bottom: 9px;
}

.lab-summary-detail {
    color: #C9E0CD !important;
    font-size: 15px;
    line-height: 1.7;
}


/* ALIŞKANLIK DEĞİŞİMLERİ */

.change-card {
    background: #FFFFFF;
    border: 1px solid #D8E4D3;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 10px;
    animation: ecoAppear .4s ease-out;
}

.change-title {
    color: #102E25;
    font-size: 16px;
    font-weight: 750;
    margin-bottom: 10px;
}

.change-values {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 16px;
}

.change-old {
    color: #65786B;
    font-size: 17px;
    font-weight: 600;
}

.change-arrow {
    color: #248A60;
    font-size: 24px;
    font-weight: 800;
}

.change-new {
    background: #E0EED7;
    color: #176746;
    padding: 7px 14px;
    border-radius: 9px;
    font-size: 17px;
    font-weight: 750;
}


/* KİŞİSEL YOL HARİTASI */

.roadmap {
    background: #FFFFFF;
    border: 1px solid #D8E4D3;
    border-radius: 20px;
    padding: 24px;
    margin: 18px 0;
}

.roadmap-item {
    display: flex;
    gap: 16px;
    align-items: flex-start;
    background: #F5F7F0;
    border-radius: 14px;
    padding: 18px;
    margin: 12px 0;
    animation: ecoAppear .5s ease-out;
}

.roadmap-icon {
    flex-shrink: 0;
    width: 44px;
    height: 44px;
    background: #DFECD5;
    color: #248A60;
    border-radius: 12px;
    display: grid;
    place-items: center;
}

.roadmap-icon svg {
    width: 27px;
    height: 27px;
}

.roadmap-title {
    font-size: 17px;
    font-weight: 750;
    color: #102E25;
    margin-bottom: 7px;
}

.roadmap-text {
    color: #476457;
    line-height: 1.7;
    font-size: 15px;
}


/* YEŞİL BİLGİ KUTUSU */

.eco-scenario-box {
    background: #F5F7F0 !important;
    border: 1px solid #B8D0B5 !important;
    border-radius: 16px;
    overflow: hidden;
    margin: 18px 0 24px;
}

.eco-scenario-box summary {
    background: #E8EDE2 !important;
    color: #102E25 !important;
    padding: 20px 24px;
    cursor: pointer;
    font-size: 18px;
    font-weight: 750;
}

.eco-scenario-box[open] summary {
    border-bottom: 1px solid #B8D0B5;
}

.eco-scenario-content {
    padding: 24px;
}

.eco-scenario-content p {
    color: #20352B !important;
    font-size: 17px;
    line-height: 1.8;
    margin-bottom: 18px;
}

.eco-scenario-message {
    background: #E8F0E3 !important;
    border-left: 4px solid #248A60;
    border-radius: 10px;
    padding: 18px 22px;
    color: #248A60 !important;
    font-size: 18px;
    font-weight: 750;
    line-height: 1.6;
}


/* ROZETLER */

.eco-badge {
    text-align: center;
    border-radius: 20px;
    padding: 24px 12px;
    min-height: 205px;
    border: 1px solid #D8E4D3;
    background: #FFFFFF;
    transition: transform .3s ease;
}

.eco-badge:hover {
    transform: translateY(-5px);
}

.eco-badge.locked {
    opacity: .55;
}

.eco-badge svg {
    width: 95px;
    height: 95px;
}

.eco-badge h3 {
    margin: 12px 0 6px;
    color: #102E25;
    font-size: 20px;
}

.eco-badge p {
    color: #65786B;
    font-size: 13px;
}

@keyframes ecoAppear {
    from {
        opacity: 0;
        transform: translateY(9px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (max-width: 600px) {

    .ecolab-intro,
    .roadmap,
    .lab-summary {
        padding: 18px;
    }

    .ecolab-title {
        font-size: 24px;
    }
}

@media (prefers-reduced-motion: reduce) {

    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. MODEL VE SABİTLER
# ==========================================

@st.cache_resource
def load_model():
    return joblib.load(ROOT / "carbon_ai_model.pkl")


PAGES = [
    "Ana Sayfa",
    "Alışkanlıklarım",
    "Etki Analizim",
    "Eko Görevler"
]

TRANSPORT = {
    "Yürüyüş": "Walk",
    "Bisiklet": "Bike",
    "Otobüs": "Bus",
    "Otomobil": "Car",
    "Elektrikli araç": "EV"
}

TRANSPORT_NAMES = {
    value: key
    for key, value in TRANSPORT.items()
}

FOOD = {
    "Karışık": "Mixed",
    "Vejetaryen": "Veg",
    "Et ağırlıklı": "Non-Veg"
}

DEFAULTS = {
    "day": "Hafta içi",
    "transport": "Yürüyüş",
    "distance": 5.0,
    "food": "Karışık",
    "screen": 4.0,
    "electricity": 5.0,
    "renewable": 0,
    "waste": 0.7,
    "eco": 1
}

TASKS = [
    (
        "Işıkları kapat",
        "Kullanmadığın odaların ışıklarını kapat.",
        "light"
    ),
    (
        "Su tasarrufu yap",
        "Dişlerini fırçalarken musluğu kapat.",
        "water"
    ),
    (
        "Atıkları ayır",
        "Geri dönüştürülebilir atıkları uygun kutuya koy.",
        "recycle"
    ),
    (
        "Kısa mesafeyi yürü",
        "Güvenli ve uygun mesafelerde yürümeyi tercih et.",
        "walk"
    ),
    (
        "Matara kullan",
        "Tek kullanımlık şişe yerine mataranı kullan.",
        "bottle"
    )
]

LEVELS = [
    "Eko Çaylak",
    "Yeşil Kaşif",
    "Doğa Dostu",
    "Doğa Dostu",
    "Gezegen Koruyucusu",
    "Eko Kahraman"
]

ICONS = {
    "light":
        '<path d="M9 18h6M10 22h4M8 14a7 7 0 1 1 8 0l-1 2H9z"/>',

    "water":
        '<path d="M12 2C9 7 5 11 5 15a7 7 0 0 0 14 0c0-4-4-8-7-13Z"/>',

    "recycle":
        '<path d="m8 7 4-5 4 5m-4-5v7m7 2 3 6-6 1m6-1-6-3M9 21H3l2-6m-2 6 6-4"/>',

    "walk":
        '<circle cx="13" cy="4" r="2"/><path d="m7 22 4-8 4 3 2 5m-6-8 2-6 4 5h4M13 8 8 12H4"/>',

    "bottle":
        '<path d="M9 2h6v5l3 4v10H6V11l3-4zM6 13h12"/>',

    "sun":
        '<circle cx="12" cy="12" r="4"/>'
        '<path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2"/>',

    "phone":
        '<rect x="6" y="2" width="12" height="20" rx="3"/>'
        '<path d="M11 18h2"/>',

    "leaf":
        '<path d="M20 4C8 4 3 8 4 16c8 5 16-1 16-12ZM4 20l10-10"/>',

    "bike":
        '<circle cx="5" cy="17" r="4"/>'
        '<circle cx="19" cy="17" r="4"/>'
        '<path d="M5 17l5-10 5 10H5M10 7h5M15 17l3-11h3"/>'
}


# ==========================================
# 3. OTURUM YÖNETİMİ
# ==========================================

S = st.session_state

initial_state = {
    "page": PAGES[0],
    "step": 0,
    "habits": DEFAULTS.copy(),
    "done": set(),
    "show_how": False,
    "hero_seen": False,
    "intro_seen": False,
    "lab_selected": set()
}

for key, value in initial_state.items():

    if key not in S:
        S[key] = value


def go_page(page):
    S.page = page


def save(key):
    S.habits[key] = S["_habit_" + key]


def widget(key, fn, label, **kwargs):

    widget_key = "_habit_" + key

    if widget_key not in S:
        S[widget_key] = S.habits[key]

    return fn(
        label,
        key=widget_key,
        on_change=save,
        args=(key,),
        **kwargs
    )


def svg_icon(name):

    return (
        '<svg viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" '
        'stroke-linejoin="round">'
        + ICONS[name]
        + '</svg>'
    )


def icon(name):

    return (
        '<div class="task-icon">'
        + svg_icon(name)
        + '</div>'
    )


def game_level():
    return LEVELS[len(S.done)]


def complete_task(index):

    if index not in S.done:

        old_level = game_level()

        S.done.add(index)

        S.last_task = {
            "index": index,
            "old_level": old_level,
            "new_level": game_level()
        }


def toggle_lab(key):

    selected = set(S.lab_selected)

    if key in selected:
        selected.remove(key)

    else:
        selected.add(key)

    S.lab_selected = selected


def reset_lab():
    S.lab_selected = set()


# ==========================================
# 4. YARDIMCI FONKSİYONLAR
# ==========================================

def heading(tag, title, description):

    st.markdown(
        f'<div class="eyebrow">{html.escape(tag)}</div>'
        f'<div class="section-title">'
        f'{html.escape(title)}</div>',
        unsafe_allow_html=True
    )

    st.write(description)


def values():

    h = S.habits

    return {
        "day_type": (
            "Weekday"
            if h["day"] == "Hafta içi"
            else "Weekend"
        ),

        "transport_mode": TRANSPORT[h["transport"]],

        "distance_km": h["distance"],

        "electricity_kwh": h["electricity"],

        "renewable_usage_pct": h["renewable"],

        "food_type": FOOD[h["food"]],

        "screen_time_hours": h["screen"],

        "waste_generated_kg": h["waste"],

        "eco_actions": h["eco"]
    }


def planet_state(prediction):

    if prediction < 6:
        return "low"

    if prediction <= 11:
        return "medium"

    return "high"


def format_number(number, decimals=2):

    return f"{number:.{decimals}f}".replace(".", ",")


def safe_json(data):

    return (
        json.dumps(
            data,
            ensure_ascii=False,
            allow_nan=False
        )
        .replace("<", "\\u003c")
    )


def model_prediction(data):

    result = float(
        predict(
            data,
            load_model()
        )
    )

    if not math.isfinite(result) or result < 0:

        raise ValueError(
            "Model geçerli bir karbon ayak izi tahmini üretmedi."
        )

    return result


# ==========================================
# 5. ORİJİNAL ANİMASYONLU GEZEGEN
# ==========================================


def planet(level="intro", height=420):

    mood = level if level in ("low", "medium", "high") else "low"

    sea, land = {
        "low": ("#4BB7BD", "#31966A"),
        "medium": ("#76B6BB", "#719F75"),
        "high": ("#96B5B7", "#929E76"),
    }[mood]

    mouth = {
        "low": '<path d="M203 240Q220 264 237 240Z" fill="#173F48"/><path d="M210 250Q220 243 230 250Q220 258 210 250" fill="#EFA1B4"/>',

        "medium": '<path d="M207 246Q220 254 233 246" fill="none" stroke="#173F48" stroke-width="3" stroke-linecap="round"/>',

        "high": '<path d="M209 250Q220 240 231 250" fill="none" stroke="#173F48" stroke-width="3" stroke-linecap="round"/>',
    }[mood]

    template = """
<!DOCTYPE html>
<html lang="tr">

<head>
<meta charset="UTF-8">

<style>

* {
    box-sizing: border-box;
}

html, body {
    margin: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: transparent;
}

body {
    display: flex;
    align-items: center;
    justify-content: center;
}

svg {
    display: block;
    width: 100%;
    height: 100%;
    max-width: 540px;
}


/* GEZEGENİN SÜZÜLME EFEKTİ */

.float {
    animation: float 4.5s ease-in-out infinite;
}


/* GÖZ KIRPMA */

.eyes {
    transform-origin: 220px 222px;
    animation: blink 5s infinite;
}


/* KELEBEK VE ARI */

.butterfly {
    animation: fly 7s ease-in-out infinite;
}

.bee {
    animation: fly 5s ease-in-out infinite reverse;
}

.wing {
    transform-box: fill-box;
    transform-origin: center;
    animation: flap .25s infinite alternate;
}


/* KALP SABİT */

.heart-fixed {
    animation: none !important;
}


/* PARILTILAR */

.spark {
    animation: shine 2.4s ease-in-out infinite;
}


/* YAPRAK HAREKETLERİ */

.leaf-sway {
    transform-box: fill-box;
    transform-origin: center bottom;
    animation: sway 4s ease-in-out infinite alternate;
}


/* KUŞ KANADI */

.bird-wing {
    transform-box: fill-box;
    transform-origin: left center;
    animation: sway 1.8s ease-in-out infinite alternate;
}


/* ANİMASYONLAR */

@keyframes float {

    0%,100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-8px);
    }
}

@keyframes blink {

    0%,44%,48%,100% {
        transform: scaleY(1);
    }

    46% {
        transform: scaleY(.08);
    }
}

@keyframes fly {

    0%,100% {
        transform: translate(0,0);
    }

    25% {
        transform: translate(15px,-12px);
    }

    50% {
        transform: translate(-10px,8px);
    }

    75% {
        transform: translate(8px,15px);
    }
}

@keyframes flap {

    to {
        transform: scaleX(.45);
    }
}

@keyframes shine {

    50% {
        opacity: .25;
    }
}

@keyframes sway {

    from {
        transform: rotate(-3deg);
    }

    to {
        transform: rotate(4deg);
    }
}

@media (prefers-reduced-motion: reduce) {

    * {
        animation: none !important;
    }
}

</style>
</head>

<body>

<svg
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 440 440"
    role="img"
    aria-label="Çiçekli, kalp tutan Gaia gezegeni">

<defs>

    <radialGradient
        id="sea"
        cx=".32"
        cy=".22"
        r=".85">

        <stop stop-color="#9CE1DD"/>

        <stop offset=".5"
              stop-color="__SEA__"/>

        <stop offset="1"
              stop-color="#237D91"/>

    </radialGradient>


    <linearGradient
        id="land"
        x2=".8"
        y2="1">

        <stop stop-color="#A7D28B"/>

        <stop offset="1"
              stop-color="__LAND__"/>

    </linearGradient>


    <clipPath id="globe">

        <circle cx="220" cy="226" r="135"/>

    </clipPath>


    <!-- ÇİÇEK TASARIMI -->

    <g id="flower">

        <g fill="currentColor">

            <ellipse cy="-9" rx="5.8" ry="10"/>

            <ellipse cy="-9" rx="5.8" ry="10"
                     transform="rotate(72)"/>

            <ellipse cy="-9" rx="5.8" ry="10"
                     transform="rotate(144)"/>

            <ellipse cy="-9" rx="5.8" ry="10"
                     transform="rotate(216)"/>

            <ellipse cy="-9" rx="5.8" ry="10"
                     transform="rotate(288)"/>

        </g>

        <circle r="6" fill="#E8BD64"/>

    </g>


    <!-- YAPRAK TASARIMI -->

    <g id="leaf">

        <path
            d="M0 0C-28 -9 -29 -48 0 -58C23 -40 28 -15 0 0"
            fill="currentColor"/>

        <path
            d="M0 -2V-49M0 -20L-12 -32M0 -31L12 -42"
            fill="none"
            stroke="#E1EFC9"
            stroke-width="1.4"
            opacity=".6"/>

    </g>

</defs>


<!-- GEZEGENİN GÖLGESİ -->

<ellipse
    cx="220"
    cy="407"
    rx="115"
    ry="13"
    fill="#173F30"
    opacity=".09"/>


<!-- DIŞ YÖRÜNGE -->

<circle
    cx="220"
    cy="219"
    r="188"
    fill="none"
    stroke="#BED8B4"
    stroke-dasharray="3 8"/>


<!-- ANA GEZEGEN GRUBU -->

<g class="float">


    <!-- SOL YAPRAKLAR -->

    <g transform="translate(105 173) rotate(-55)"
       color="#76AC78">

        <g class="leaf-sway">
            <use href="#leaf"/>
        </g>

    </g>

    <g transform="translate(86 240) rotate(-85) scale(1.2)"
       color="#A6C980">

        <g class="leaf-sway">
            <use href="#leaf"/>
        </g>

    </g>

    <g transform="translate(104 306) rotate(-120)"
       color="#368E69">

        <use href="#leaf"/>

    </g>

    <g transform="translate(158 116) rotate(-30) scale(1.2)"
       color="#519E71">

        <use href="#leaf"/>

    </g>


    <!-- SAĞ YAPRAKLAR -->

    <g transform="translate(286 115) rotate(35) scale(1.15)"
       color="#8FBF79">

        <use href="#leaf"/>

    </g>

    <g transform="translate(337 167) rotate(55)"
       color="#378F70">

        <use href="#leaf"/>

    </g>

    <g transform="translate(350 241) rotate(85) scale(1.1)"
       color="#8FBB79">

        <g class="leaf-sway">
            <use href="#leaf"/>
        </g>

    </g>

    <g transform="translate(335 308) rotate(120)"
       color="#519C74">

        <use href="#leaf"/>

    </g>


    <!-- ÇİÇEK DALLARI -->

    <path
        d="M143 130Q102 83 82 100M307 131Q340 81 368 101"
        fill="none"
        stroke="#7CA96B"
        stroke-width="2"/>


    <!-- RENKLİ ÇİÇEKLER -->

    <g transform="translate(83 99)"
       color="#E5A6BC">

        <use href="#flower"/>

    </g>

    <g transform="translate(367 101)"
       color="#E9CF83">

        <use href="#flower"/>

    </g>

    <g transform="translate(107 146) scale(.7)"
       color="#C0ACDA">

        <use href="#flower"/>

    </g>

    <g transform="translate(350 186) scale(.8)"
       color="#EDB3BF">

        <use href="#flower"/>

    </g>


    <!-- DÜNYA -->

    <circle
        cx="220"
        cy="226"
        r="135"
        fill="url(#sea)"/>


    <!-- KIT ALAR -->

    <g clip-path="url(#globe)"
       fill="url(#land)">

        <path d="M88 156Q112 126 151 113Q182 100 205 117L190 139Q166 146 179 165L156 184Q167 200 143 214Q110 206 111 237L78 250Z"/>

        <path d="M153 225Q178 214 197 234L211 264Q196 282 190 311L169 354L146 329L157 293L132 268Z"/>

        <path d="M231 102Q269 91 309 113L345 149L334 171L306 164L294 184L265 183L253 205L230 197L213 164L230 145Z"/>

        <path d="M258 220Q283 207 311 228L302 259L279 292L251 282L240 249Z"/>

        <path d="M306 296Q338 279 356 302L347 331L313 342L293 320Z"/>

        <ellipse
            cx="220"
            cy="103"
            rx="70"
            ry="17"
            fill="#E5F1D2"
            opacity=".8"/>

    </g>


    <!-- IŞIK YANSIMASI -->

    <ellipse
        cx="176"
        cy="150"
        rx="55"
        ry="21"
        transform="rotate(-30 176 150)"
        fill="white"
        opacity=".13"/>


    <!-- GÖZLER -->

    <g class="eyes" fill="#173F48">

        <ellipse
            cx="171"
            cy="222"
            rx="10"
            ry="16"/>

        <ellipse
            cx="269"
            cy="222"
            rx="10"
            ry="16"/>

        <circle
            cx="174"
            cy="216"
            r="3.4"
            fill="white"/>

        <circle
            cx="272"
            cy="216"
            r="3.4"
            fill="white"/>

    </g>


    <!-- PEMBE YANAKLAR -->

    <ellipse
        cx="149"
        cy="245"
        rx="16"
        ry="9"
        fill="#F2A6AE"
        opacity=".8"/>

    <ellipse
        cx="291"
        cy="245"
        rx="16"
        ry="9"
        fill="#F2A6AE"
        opacity=".8"/>


    <!-- ETKİ SEVİYESİNE GÖRE YÜZ İFADESİ -->

    __MOUTH__


    <!-- ELLERİN ARASINDA SABİT KALP -->

    <g class="heart-fixed">

        <path
            d="M220 340C205 327 172 304 185 285Q201 267 220 289Q239 267 255 285C268 304 235 327 220 340Z"
            fill="#F1B2BF"/>

        <ellipse
            cx="199"
            cy="290"
            rx="9"
            ry="5"
            transform="rotate(-30 199 290)"
            fill="#FFFFFF"
            opacity=".2"/>

    </g>


    <!-- KALBİ TUTAN KOLLAR -->

    <path
        d="M98 277Q121 326 192 314M342 277Q319 326 248 314"
        stroke="#349873"
        stroke-width="19"
        fill="none"
        stroke-linecap="round"/>


    <!-- PARMAK DETAYLARI -->

    <path
        d="M188 308l12 1m-13 7l12 1M252 308l-12 1m13 7l-12 1"
        stroke="#287D61"
        stroke-width="2"
        stroke-linecap="round"
        opacity=".65"/>


    <!-- ÇİÇEK TACI -->

    <g transform="translate(220 94)">

        <path
            d="M0 15Q-19 -23 -43 -18M0 15Q12 -25 35 -27"
            stroke="#438A5C"
            stroke-width="3"
            fill="none"/>

        <g transform="translate(-39 -20) scale(.85)"
           color="#E9C86B">

            <use href="#flower"/>

        </g>

        <g transform="translate(1 -27)"
           color="#ECA4BA">

            <use href="#flower"/>

        </g>

        <g transform="translate(36 -22) scale(.8)"
           color="#FFF6DF">

            <use href="#flower"/>

        </g>

    </g>


    <!-- MİNİK MAVİ KUŞ -->

    <g transform="translate(278 78)">

        <path
            d="M-4 11Q-12 -8 0 -17Q11 -23 17 -9L38 -2L15 13Z"
            fill="#5D9EB5"/>

        <ellipse
            cx="3"
            cy="3"
            rx="8"
            ry="13"
            fill="#BDDFE2"/>

        <path
            class="bird-wing"
            d="M12 0Q31 -12 40 -5Q25 13 12 10"
            fill="#367D99"/>

        <circle
            cx="5"
            cy="-12"
            r="2"
            fill="#173F48"/>

        <path
            d="M-7 -12L-16 -8L-7 -6"
            fill="#DCB46A"/>

    </g>

</g>


<!-- HAREKETLİ KELEBEK -->

<g class="butterfly">

    <g transform="translate(65 67) rotate(-15)">

        <g class="wing" fill="#E8AD99">

            <ellipse
                cx="-8"
                cy="-4"
                rx="11"
                ry="7"
                transform="rotate(35)"/>

            <ellipse
                cx="8"
                cy="-4"
                rx="11"
                ry="7"
                transform="rotate(-35)"/>

            <ellipse
                cx="-6"
                cy="6"
                rx="7"
                ry="6"/>

            <ellipse
                cx="6"
                cy="6"
                rx="7"
                ry="6"/>

        </g>

        <path
            d="M0 -8V9M0 -8L-4 -12M0 -8L4 -12"
            stroke="#79634E"
            stroke-width="2"
            fill="none"/>

    </g>

</g>


<!-- HAREKETLİ ARI -->

<g class="bee">

    <g transform="translate(382 259)">

        <g class="wing" fill="#FFFFFF">

            <ellipse
                cx="-5"
                cy="-8"
                rx="7"
                ry="5"/>

            <ellipse
                cx="5"
                cy="-8"
                rx="7"
                ry="5"/>

        </g>

        <ellipse
            rx="10"
            ry="6"
            fill="#E8C86C"/>

        <path
            d="M-4 -5V5M2 -5V5"
            stroke="#65523B"
            stroke-width="2.5"/>

        <circle
            cx="9"
            r="3.5"
            fill="#65523B"/>

    </g>

</g>


<!-- ALTIN RENGİ PARILTILAR -->

<g class="spark"
   stroke="#D5B35F"
   stroke-width="2.5"
   stroke-linecap="round">

    <path d="M46 174v12m-6-6h12"/>

    <path d="M388 149v12m-6-6h12"/>

    <path d="M355 354v12m-6-6h12"/>

    <path d="M118 53v12m-6-6h12"/>

</g>

</svg>

</body>
</html>
"""

    content = (
        template
        .replace("__SEA__", sea)
        .replace("__LAND__", land)
        .replace("__MOUTH__", mouth)
    )

    components.html(
        content,
        height=height,
        scrolling=False
    )


# ==========================================
# 6. DAKTİLO EFEKTİ
# ==========================================

def typewriter_text(
    text,
    title=None,
    hero=False,
    animate=True,
    height=260
):

    if hero:

        header = """
<div class="eyebrow">
YAPAY ZEKÂ × SÜRDÜRÜLEBİLİRLİK
</div>

<h1>
Gelecek, senin seçimlerinle
<em>yeşerir.</em>
</h1>
"""

        box_class = "hero"

    else:

        header = f"<h2>{html.escape(title or '')}</h2>"

        box_class = "intro"

    template = """
<!DOCTYPE html>
<html lang="tr">

<head>
<meta charset="UTF-8">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: transparent;
    font-family: system-ui, -apple-system, sans-serif;
    color: #20352B;
}

.hero {
    padding: 18px 0;
}

.eyebrow {
    color: #248A60;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 20px;
}

h1 {
    color: #102E25;
    font-size: clamp(34px, 8vw, 60px);
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -2px;
    margin: 0 0 24px;
}

h1 em {
    color: #248A60;
    font-style: normal;
}

.intro {
    background: #E8F0E3;
    border-left: 4px solid #248A60;
    border-radius: 18px;
    padding: 24px;
}

h2 {
    color: #102E25;
    font-size: 24px;
    font-weight: 750;
    margin: 0 0 14px;
}

.copy {
    position: relative;
    color: #476457;
    font-size: 18px;
    line-height: 1.7;
}

.reserve {
    visibility: hidden;
    display: block;
}

.live {
    position: absolute;
    inset: 0;
    overflow-wrap: break-word;
}

.cursor {
    display: inline-block;
    width: 2px;
    height: 1.1em;
    background: #248A60;
    vertical-align: -.15em;
    margin-left: 3px;
    animation: blink .85s step-end infinite;
}

@keyframes blink {
    50% { opacity: 0; }
}

@media (max-width:480px) {

    h1 { font-size:34px; }

    h2 { font-size:21px; }

    .copy { font-size:16px; }

    .intro { padding:18px; }
}

@media (prefers-reduced-motion:reduce) {

    .cursor { animation:none; }
}

</style>
</head>

<body>

<section class="__BOX_CLASS__">

    __HEADER__

    <div class="copy">

        <span class="reserve" id="reserve"
              aria-hidden="true"></span>

        <span class="live" id="live">

            <span id="typing" aria-hidden="true"></span>

            <span class="cursor" aria-hidden="true"></span>

        </span>

    </div>

</section>

<script>

const text = __TEXT__;

const shouldAnimate = __ANIMATE__;

const target = document.getElementById("typing");

document.getElementById("reserve").textContent = text + "|";

document.getElementById("live")
    .setAttribute("aria-label", text);

let index = 0;

function typeWriter() {

    index++;

    target.textContent = text.slice(0, index);

    if (index < text.length) {
        setTimeout(typeWriter, 28);
    }
}

const reduced = matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;

if (reduced || !shouldAnimate) {

    target.textContent = text;

} else {

    typeWriter();
}

</script>

</body>
</html>
"""

    content = (
        template
        .replace("__BOX_CLASS__", box_class)
        .replace("__HEADER__", header)
        .replace("__TEXT__", safe_json(text))
        .replace(
            "__ANIMATE__",
            "true" if animate else "false"
        )
    )

    components.html(
        content,
        height=height,
        scrolling=True
    )


# ==========================================
# 7. YAŞAM BAHÇEM — ANA ANİMASYON
# ==========================================

def living_garden(current, new, selected_options):

    difference = current - new

    relative_change = (
        difference / current
        if current > 0
        else 0.0
    )

    # Bahçe büyümesi eğitim amaçlı görsel bir ölçektir.
    # Modelin karbon tahmini değiştirilmez.

    if difference > 0.05:

        growth = min(
            1.0,
            0.25 + max(0, relative_change) * 2.5
        )

        status = "BAHÇEN ÇİÇEK AÇIYOR"

        if current > 0:

            result = (
                f"%{format_number(relative_change * 100, 1)} "
                "tahmini azalma"
            )

        else:

            result = (
                f"{format_number(difference)} kg "
                "tahmini azalma"
            )

        message = (
            "Küçük seçimlerinle daha yeşil bir "
            "geleceğe adım atıyorsun!"
        )

        color = "#A6D96A"

    elif difference < -0.05:

        growth = 0.0

        status = "YENİ BİR KEŞİF"

        result = (
            f"%{format_number(abs(relative_change) * 100, 1)} "
            "tahmini artış"
            if current > 0
            else f"{format_number(abs(difference))} kg tahmini artış"
        )

        message = (
            "Bu seçimlerle model daha yüksek bir değer "
            "tahmin etti. Başka alışkanlıkları birlikte "
            "deneyerek yeni sonuçlar keşfedebilirsin."
        )

        color = "#E6BC65"

    else:

        growth = 0.0

        status = "KÜÇÜK ADIMLAR DA DEĞERLİ"

        result = "Tahminler birbirine yakın"

        message = (
            "Seçimlerin sonucunda büyük bir sayısal "
            "fark oluşmadı. Farklı kombinasyonları "
            "keşfetmeye devam et."
        )

        color = "#D9EBC7"

    data = {
        "current": current,
        "new": new,
        "growth": growth,
        "difference": difference,
        "status": status,
        "result": result,
        "message": message,
        "color": color,
        "count": len(selected_options)
    }

    template = """
<!DOCTYPE html>
<html lang="tr">

<head>
<meta charset="UTF-8">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: transparent;
    font-family: system-ui, -apple-system, sans-serif;
    color: #102E25;
}

.garden {
    background: #F1F4EA;
    border-radius: 24px;
    padding: 24px;
    max-width: 1000px;
    margin: 0 auto;
    overflow: hidden;
}

.tag {
    color: #248A60;
    font-size: 12px;
    letter-spacing: 1.6px;
    font-weight: 800;
}

h2 {
    font-size: clamp(23px, 4vw, 34px);
    letter-spacing: -1px;
    line-height: 1.25;
    margin: 16px 0 8px;
    font-weight: 800;
}

.subtitle {
    color: #65786B;
    font-size: 16px;
    margin-bottom: 20px;
}

.switch {
    display: flex;
    gap: 5px;
    padding: 5px;
    background: #DFE9D8;
    border-radius: 14px;
    margin-bottom: 16px;
}

.switch button {
    flex: 1;
    border: 0;
    background: transparent;
    color: #476457;
    padding: 14px 8px;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    transition: all .3s ease;
}

.switch button.active {
    background: #248A60;
    color: white;
    box-shadow: 0 3px 10px #248A6022;
}

.switch button:hover {
    filter: brightness(.96);
}

.switch button:focus-visible {
    outline: 2px solid #102E25;
    outline-offset: 2px;
}

.scene {
    width: 100%;
    max-height: 460px;
    display: block;
    border-radius: 20px;
    overflow: hidden;
}

.numbers {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin: 16px 0;
}

.metric {
    background: #FFFFFF;
    text-align: center;
    border-radius: 15px;
    padding: 20px 10px;
}

.metric span {
    color: #65786B;
    font-size: 14px;
    display: block;
}

.metric strong {
    display: block;
    font-size: 30px;
    margin-top: 8px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
}

.metric small {
    font-size: 18px;
}

.metric.future {
    background: #E0EED7;
    color: #248A60;
}

.result {
    background: #102E25;
    color: white;
    text-align: center;
    border-radius: 16px;
    padding: 23px;
}

#status {
    color: #C9E0CD;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

#percent {
    display: block;
    font-size: 27px;
    font-weight: 850;
    color: #A6D96A;
    margin: 9px 0;
}

#message {
    color: #DCEBDD;
    font-size: 14px;
    line-height: 1.6;
    margin: 0;
}

.footnote {
    font-size: 12px;
    color: #65786B;
    margin: 12px 0 0;
    line-height: 1.5;
}

#tree {
    opacity: 0;
    transform: scale(.2);
    transform-origin: 320px 294px;
    transition:
        transform 1.8s cubic-bezier(.2,.8,.2,1),
        opacity 1s ease;
}

#sprout {
    opacity: 1;
    transition: opacity .7s ease;
}

.bloom {
    transform-box: fill-box;
    transform-origin: center bottom;
    transform: scale(.08);
    opacity: 0;
    transition:
        transform .9s ease,
        opacity .8s ease;
    transition-delay: var(--delay, 0s);
}

.bloom.visible {
    transform: scale(1);
    opacity: 1;
}

.wildlife {
    opacity: 0;
    transition: opacity 1s ease;
}

.flight {
    animation: fly 6s ease-in-out infinite;
}

.second {
    animation-delay: -2s;
    animation-duration: 7s;
}

.bee-flight {
    animation: bee 4s ease-in-out infinite;
}

.wing {
    transform-origin: 0 0;
    animation: flutter .22s ease-in-out infinite alternate;
}

.cloud {
    animation: drift 15s ease-in-out infinite alternate;
}

.bird {
    animation: drift 8s ease-in-out infinite alternate;
}

.ladybug-motion {
    animation: ladybug 12s ease-in-out infinite alternate;
}

.twinkle {
    animation: twinkle 2s ease-in-out infinite;
    animation-delay: var(--delay);
}

.grass-sway {
    transform-box: fill-box;
    transform-origin: center bottom;
    animation: sway 3s ease-in-out infinite alternate;
}

@keyframes fly {

    0%,100% {
        transform: translate(0,0);
    }

    25% {
        transform: translate(28px,-35px);
    }

    50% {
        transform: translate(-22px,-12px);
    }

    75% {
        transform: translate(-10px,25px);
    }
}

@keyframes bee {

    0%,100% {
        transform: translate(0,0);
    }

    50% {
        transform: translate(43px,-45px);
    }
}

@keyframes flutter {
    to {
        transform: scaleX(.45);
    }
}

@keyframes drift {
    to {
        transform: translateX(22px);
    }
}

@keyframes ladybug {
    to {
        transform: translate(22px,5px);
    }
}

@keyframes twinkle {

    0%,100% { opacity:.25; }

    50% { opacity:1; }
}

@keyframes sway {

    from {
        transform: rotate(-3deg);
    }

    to {
        transform: rotate(4deg);
    }
}

@media (max-width:480px) {

    .garden {
        padding: 14px;
    }

    .switch button {
        font-size: 12px;
    }

    .metric strong {
        font-size: 23px;
    }

    #percent {
        font-size: 22px;
    }
}

@media (prefers-reduced-motion:reduce) {

    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
}

</style>
</head>

<body>

<div class="garden">

    <div class="tag">
        ECOLAB / YEŞEREN GELECEK
    </div>

    <h2>
        Senin seçimlerinle hayat bulan bir dünya.
    </h2>

    <div class="subtitle">
        Küçük adımlarınla doğanın renklerini keşfet.
    </div>

    <div class="switch">

        <button id="before" aria-pressed="true" class="active">
            Mevcut yaşamın
        </button>

        <button id="after" aria-pressed="false">
            Yeni yaşam senaryon
        </button>

    </div>

    <svg
        class="scene"
        viewBox="0 0 640 355"
        xmlns="http://www.w3.org/2000/svg"
        role="img"
        aria-label="Karbon ayak izi karşılaştırmasını temsil eden animasyonlu doğa bahçesi">

        <defs>

            <linearGradient id="sky" x2="0" y2="1">
                <stop stop-color="#DCEEE8"/>
                <stop offset="1" stop-color="#F4F5E8"/>
            </linearGradient>

            <linearGradient id="grass" x2=".3" y2="1">
                <stop stop-color="#B9D992"/>
                <stop offset="1" stop-color="#78AC69"/>
            </linearGradient>

            <linearGradient id="trunk">
                <stop stop-color="#8C6444"/>
                <stop offset=".55" stop-color="#B18A60"/>
                <stop offset="1" stop-color="#92704D"/>
            </linearGradient>

            <radialGradient id="crown">
                <stop stop-color="#B8DD85"/>
                <stop offset=".7" stop-color="#75B77A"/>
                <stop offset="1" stop-color="#29855E"/>
            </radialGradient>

            <radialGradient id="sun">
                <stop stop-color="#FFF4BB"/>
                <stop offset="1" stop-color="#EFCB71"/>
            </radialGradient>

        </defs>

        <!-- GÖKYÜZÜ -->

        <rect
            width="640"
            height="355"
            rx="22"
            fill="url(#sky)"/>

        <!-- GÜNEŞ -->

        <circle
            cx="525"
            cy="66"
            r="33"
            fill="url(#sun)"/>

        <!-- HAREKETLİ BULUTLAR -->

        <g fill="#FFFFFF" opacity=".82" class="cloud">

            <ellipse cx="112" cy="65" rx="48" ry="12"/>

            <circle cx="95" cy="53" r="19"/>

            <circle cx="124" cy="49" r="23"/>

            <circle cx="149" cy="60" r="12"/>

            <ellipse cx="435" cy="44" rx="38" ry="10"/>

            <circle cx="424" cy="32" r="17"/>

            <circle cx="447" cy="36" r="14"/>

        </g>

        <!-- YEŞİL TEPELER -->

        <path
            d="M0 210Q90 90 190 185T380 177T640 162V355H0Z"
            fill="#BED6B3"/>

        <path
            d="M0 241Q130 155 249 229T482 202T640 220V355H0Z"
            fill="#9EC58B"/>

        <path
            d="M0 282Q156 238 310 265T640 247V355H0Z"
            fill="url(#grass)"/>

        <ellipse
            cx="320"
            cy="294"
            rx="137"
            ry="24"
            fill="#537E48"
            opacity=".19"/>

        <!-- BAŞLANGIÇ FİLİZİ -->

        <g id="sprout">

            <path
                d="M320 290Q306 250 321 214M315 263L282 234M315 248L350 217"
                fill="none"
                stroke="#98764F"
                stroke-width="8"
                stroke-linecap="round"/>

            <ellipse
                cx="280"
                cy="230"
                rx="25"
                ry="13"
                transform="rotate(35 280 230)"
                fill="#86B76F"/>

            <ellipse
                cx="351"
                cy="217"
                rx="27"
                ry="14"
                transform="rotate(-40 351 217)"
                fill="#248A60"/>

            <ellipse
                cx="322"
                cy="204"
                rx="16"
                ry="28"
                fill="#A6CE7D"/>

        </g>

        <!-- BÜYÜYEN AĞAÇ -->

        <g id="tree">

            <path
                d="M300 291Q317 245 304 194L306 135L337 132Q327 210 340 290L355 300H286Z"
                fill="url(#trunk)"/>

            <path
                d="M317 228Q289 184 251 159M324 205Q353 175 386 144M316 185L314 105"
                fill="none"
                stroke="#9B7650"
                stroke-width="12"
                stroke-linecap="round"/>

            <g id="canopy"></g>

            <g id="treeBlossoms"></g>

        </g>

        <!-- ÇİMENLER VE ÇİÇEKLER -->

        <g id="grassTufts"></g>

        <g id="flowers"></g>

        <!-- BİRİNCİ KELEBEK -->

        <g class="wildlife" id="butterfly1">

            <g class="flight">

                <g transform="translate(170 160) rotate(-15)">

                    <g class="wing">

                        <path
                            d="M0 0C-36 -32 -37 8 -2 8C-26 35 2 28 0 0"
                            fill="#E8AD79"
                            stroke="#BA7D5E"/>

                    </g>

                    <g class="wing">

                        <path
                            d="M0 0C36 -32 37 8 2 8C26 35 -2 28 0 0"
                            fill="#F4CC8A"
                            stroke="#BA7D5E"/>

                    </g>

                    <path
                        d="M0 -8V12M0 -8L-5 -14M0 -8L5 -14"
                        stroke="#645C46"
                        stroke-width="2"
                        fill="none"/>

                </g>

            </g>

        </g>

        <!-- İKİNCİ KELEBEK -->

        <g class="wildlife" id="butterfly2">

            <g class="flight second">

                <g transform="translate(475 185) scale(.8)">

                    <g class="wing">

                        <path
                            d="M0 0C-30 -35 -36 4 -2 9C-25 30 1 27 0 0"
                            fill="#B6A2D5"/>

                    </g>

                    <g class="wing">

                        <path
                            d="M0 0C30 -35 36 4 2 9C25 30 -1 27 0 0"
                            fill="#D7B9E1"/>

                    </g>

                    <path
                        d="M0 -8V12"
                        stroke="#6B5B7E"
                        stroke-width="2"/>

                </g>

            </g>

        </g>

        <!-- UÇAN ARI -->

        <g class="wildlife" id="bee">

            <g class="bee-flight">

                <g transform="translate(431 260)">

                    <ellipse
                        cx="-4"
                        cy="-9"
                        rx="8"
                        ry="6"
                        fill="#FFFFFF"
                        opacity=".8"
                        transform="rotate(-25)"/>

                    <ellipse
                        cx="5"
                        cy="-9"
                        rx="8"
                        ry="6"
                        fill="#FFFFFF"
                        opacity=".8"
                        transform="rotate(25)"/>

                    <ellipse
                        rx="11"
                        ry="7"
                        fill="#EBC85E"/>

                    <path
                        d="M-4 -6V6M3 -6V6"
                        stroke="#514A36"
                        stroke-width="3"/>

                    <circle
                        cx="10"
                        cy="-1"
                        r="4"
                        fill="#514A36"/>

                </g>

            </g>

        </g>

        <!-- UĞUR BÖCEĞİ -->

        <g class="wildlife" id="ladybug">

            <g class="ladybug-motion">

                <g transform="translate(222 304)">

                    <ellipse
                        rx="9"
                        ry="11"
                        fill="#C95849"/>

                    <path
                        d="M0 -10V10"
                        stroke="#343D30"
                        stroke-width="1.5"/>

                    <circle
                        cy="-10"
                        r="4"
                        fill="#343D30"/>

                    <g fill="#343D30">

                        <circle cx="-4" cy="-3" r="2"/>

                        <circle cx="4" cy="-3" r="2"/>

                        <circle cx="-4" cy="5" r="2"/>

                        <circle cx="4" cy="5" r="2"/>

                    </g>

                </g>

            </g>

        </g>

        <!-- KUŞLAR -->

        <g class="wildlife" id="birds">

            <g
                class="bird"
                fill="none"
                stroke="#547E70"
                stroke-width="2.5"
                stroke-linecap="round">

                <path
                    d="M90 110Q100 101 110 112Q120 101 130 110M146 91Q154 83 162 92Q170 83 178 91"/>

            </g>

        </g>

        <!-- ALTIN PARILTILAR -->

        <g id="sparkles" class="wildlife"></g>

    </svg>

    <!-- SAYISAL KARŞILAŞTIRMA -->

    <div class="numbers">

        <div class="metric">

            <span>Mevcut yaşam tarzın</span>

            <strong>
                <span id="oldScore" style="display:inline;color:inherit;font-size:inherit"></span>
                <small>kg</small>
            </strong>

        </div>

        <div class="metric future" id="futureMetric">

            <span>Yeni yaşam tarzın</span>

            <strong>
                <span id="newScore" style="display:inline;color:inherit;font-size:inherit"></span>
                <small>kg</small>
            </strong>

        </div>

    </div>

    <div class="result">

        <div id="status"></div>

        <strong id="percent"></strong>

        <p id="message"></p>

    </div>

    <div class="footnote">

        Bahçenin büyümesi, karbon ayak izi tahminindeki
        değişimi sembolik olarak temsil eder.

    </div>

</div>

<script>

const data = __DATA__;

const reduced = matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;

const format = number => number.toLocaleString(
    "tr-TR",
    {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }
);

const canopy = document.getElementById("canopy");

const crownPositions = [
    [236,159,48],
    [270,117,57],
    [322,91,64],
    [379,116,54],
    [406,168,47],
    [347,171,65],
    [282,180,53],
    [321,139,58]
];

crownPositions.forEach(([x,y,r]) => {

    canopy.innerHTML += `
        <circle
            cx="${x}"
            cy="${y}"
            r="${r}"
            fill="url(#crown)"/>

        <ellipse
            cx="${x-r*.19}"
            cy="${y-r*.22}"
            rx="${r*.62}"
            ry="${r*.57}"
            fill="#A6D68B"
            opacity=".48"/>
    `;
});


/* RENKLİ ÇİÇEKLER */

const palette = [
    "#E6A5B3",
    "#F3DB88",
    "#FFFFFF",
    "#BBA6DB",
    "#EFB58E"
];

function flower(x,y,s,c,i) {

    return `
        <g transform="translate(${x} ${y}) scale(${s})">

            <g class="bloom"
               style="--delay:${i%9*.1+.15}s">

                <path
                    d="M0 0Q-3 -13 0 -25"
                    stroke="#478953"
                    stroke-width="2.6"
                    fill="none"/>

                <ellipse
                    cx="-5"
                    cy="-10"
                    rx="7"
                    ry="3.5"
                    fill="#478953"
                    transform="rotate(30 -5 -10)"/>

                <ellipse
                    cx="5"
                    cy="-16"
                    rx="6"
                    ry="3.5"
                    fill="#68A968"
                    transform="rotate(-30 5 -16)"/>

                ${Array.from(
                    {length:5},
                    (_,j) => `
                    <ellipse
                        cx="0"
                        cy="-33"
                        rx="4.8"
                        ry="7"
                        fill="${c}"
                        transform="rotate(${j*72} 0 -25)"/>
                    `
                ).join("")}

                <circle
                    cy="-25"
                    r="4.3"
                    fill="#DBAE4B"/>

            </g>

        </g>
    `;
}

const flowerPositions = [
    [41,295,1.1],
    [554,329,1.1],
    [160,334,1],
    [448,331,1.1],
    [99,283,.85],
    [522,281,.8],
    [193,282,.85],
    [403,299,.85],
    [65,323,.85],
    [481,304,1.25],
    [132,307,1.2],
    [594,302,1.1],
    [247,339,.9],
    [366,330,1.1],
    [278,319,.7],
    [618,340,.8]
];

const flowers = document.getElementById("flowers");

flowerPositions.forEach((p,i) => {

    flowers.innerHTML += flower(
        ...p,
        palette[i % palette.length],
        i
    );
});


/* AĞACIN ÜZERİNDE AÇAN ÇİÇEKLER */

const blossoms = document.getElementById(
    "treeBlossoms"
);

const blossomPositions = [
    [245,135],
    [290,91],
    [361,106],
    [386,153],
    [311,174],
    [270,171],
    [333,74]
];

blossomPositions.forEach(([x,y],i) => {

    blossoms.innerHTML += `

        <g transform="translate(${x} ${y})">

            <g class="bloom"
               style="--delay:${.8+i*.12}s">

                ${Array.from(
                    {length:5},
                    (_,j) => `
                    <ellipse
                        cy="-5"
                        rx="3.2"
                        ry="4.8"
                        fill="#F8DDDE"
                        transform="rotate(${j*72})"/>
                    `
                ).join("")}

                <circle
                    r="2.8"
                    fill="#E9C36C"/>

            </g>

        </g>
    `;
});


/* ÇİMENLER */

const grass = document.getElementById("grassTufts");

for (let i=0; i<38; i++) {

    const x = 10 + (i*73)%620;

    const y = 275 + (i*19)%75;

    grass.innerHTML += `

        <g transform="translate(${x} ${y})">

            <path
                class="grass-sway"
                d="M0 0l-5 -10m5 10l1 -15m-1 15l7 -9"
                fill="none"
                stroke="#5D9959"
                stroke-width="1.7"
                stroke-linecap="round"
                opacity=".65"/>

        </g>
    `;
}


/* PARILTILAR */

const sparklePositions = [
    [214,91],
    [423,86],
    [455,137],
    [180,209],
    [393,50]
];

sparklePositions.forEach(([x,y],i) => {

    document.getElementById("sparkles").innerHTML += `

        <path
            class="twinkle"
            style="--delay:${i*.3}s"
            d="M${x} ${y-7}v14m-7-7h14"
            stroke="#D6B259"
            stroke-width="2.5"
            stroke-linecap="round"/>

    `;
});


/* MODEL SONUÇLARI */

document.getElementById("oldScore").textContent =
    format(data.current);

document.getElementById("newScore").textContent =
    format(data.new);

const tree = document.getElementById("tree");

const sprout = document.getElementById("sprout");

const allFlowers = flowers.querySelectorAll(".bloom");

const allBlossoms = blossoms.querySelectorAll(".bloom");

function showAnimal(id, visible) {

    document.getElementById(id).style.opacity =
        visible ? "1" : "0";
}


/* BAHÇEYİ SONUCA GÖRE ŞEKİLLENDİR */

function update(future) {

    const growth = future ? data.growth : 0;

    const hasImprovement = growth > 0;

    document.getElementById("before")
        .classList.toggle("active", !future);

    document.getElementById("after")
        .classList.toggle("active", future);

    document.getElementById("before")
        .setAttribute("aria-pressed", String(!future));

    document.getElementById("after")
        .setAttribute("aria-pressed", String(future));

    // Tahmini iyileşme arttıkça ağaç büyür.

    const treeScale = hasImprovement
        ? 0.45 + growth * 0.55
        : 0.2;

    tree.style.transform = `scale(${treeScale})`;

    tree.style.opacity =
        hasImprovement ? "1" : "0";

    sprout.style.opacity =
        hasImprovement ? "0" : "1";


    // Çiçek sayısı tahmini iyileşmeye göre artar.

    const flowerCount = hasImprovement
        ? Math.round(3 + growth * 13)
        : 3;

    allFlowers.forEach((f,i) => {

        f.classList.toggle(
            "visible",
            i < flowerCount
        );
    });


    // Ağacın dallarında çiçekler açar.

    const blossomCount = hasImprovement
        ? Math.round(growth * 7)
        : 0;

    allBlossoms.forEach((f,i) => {

        f.classList.toggle(
            "visible",
            i < blossomCount
        );
    });


    // Bahçedeki canlılar büyüme oranına göre belirir.

    showAnimal("butterfly1", growth >= .3);

    showAnimal("bee", growth >= .4);

    showAnimal("ladybug", growth >= .5);

    showAnimal("butterfly2", growth >= .65);

    showAnimal("birds", growth >= .7);

    showAnimal("sparkles", growth >= .8);


    // Sonuç paneli

    const result = document.getElementById("percent");

    const message = document.getElementById("message");

    const status = document.getElementById("status");

    const futureMetric = document.getElementById(
        "futureMetric"
    );

    if (data.difference < -.05) {

        futureMetric.style.background = "#F5ECD3";

        futureMetric.style.color = "#987226";

    } else if (data.difference > .05) {

        futureMetric.style.background = "#E0EED7";

        futureMetric.style.color = "#248A60";

    } else {

        futureMetric.style.background = "#E9EDE4";

        futureMetric.style.color = "#476457";
    }

    if (future) {

        status.textContent = data.status;

        result.textContent = data.result;

        result.style.color = data.color;

        message.textContent = data.message;

    } else {

        status.textContent = "MEVCUT YAŞAMIN";

        result.textContent = format(data.current) + " kg";

        result.style.color = "#A6D96A";

        message.textContent =
            "Yeni yaşam senaryona geçerek seçimlerinin " +
            "bahçendeki sembolik değişimini keşfet.";
    }
}

document.getElementById("before").onclick = () => {

    update(false);
};

document.getElementById("after").onclick = () => {

    update(true);
};


// İlk olarak mevcut durum gösterilir.
// Ardından yeni senaryoya otomatik geçilir.
// Animasyon sürekli başa dönmez.

update(false);

let autoTimer = setTimeout(
    () => update(true),
    reduced ? 0 : 650
);

document.querySelectorAll(".switch button")
    .forEach(button => {

        button.addEventListener(
            "click",
            () => clearTimeout(autoTimer)
        );
    });

</script>

</body>
</html>
"""

    components.html(
        template.replace("__DATA__", safe_json(data)),
        height=960,
        scrolling=True
    )


# ==========================================
# 8. YEŞİL BİLGİ KUTUSU
# ==========================================

def scenario_information():

    st.markdown(
        '<details class="eco-scenario-box" open>'

        '<summary>'
        'Küçük Seçimler, Büyük Etkiler'
        '</summary>'

        '<div class="eco-scenario-content">'

        '<p>Günlük hayatında yapacağın küçük '
        'değişiklikler, daha sürdürülebilir bir '
        'geleceğin başlangıcı olabilir.</p>'

        '<p>Allstar Carbon AI ile farklı yaşam '
        'alışkanlıklarını keşfet. Kendi yeşil geleceğini '
        'tasarlarken gezegenimiz için daha bilinçli '
        'seçimler yapmayı öğren.</p>'

        '<div class="eco-scenario-message">'
        'Unutma, geleceğin şekillenmesi bugün '
        'yaptığımız seçimlerle başlar!'
        '</div>'

        '</div></details>',

        unsafe_allow_html=True
    )


# ==========================================
# 9. EKO LAB SEÇENEKLERİ
# ==========================================

def get_lab_options(v):

    options = []

    if v["renewable_usage_pct"] < 75:

        options.append({
            "id": "renewable",
            "field": "renewable_usage_pct",
            "value": 75,
            "title": "Yenilenebilir enerji",
            "label": "Yenilenebilir enerji oranını %75 yap",
            "icon": "sun",
            "symbol": "☀",
            "before": f"%{v['renewable_usage_pct']:g}",
            "after": "%75",
            "guide_title": "Enerjini doğadan al",
            "guide": (
                "Güneş ve rüzgâr enerjisi gibi yenilenebilir "
                "enerji kaynaklarını araştır. Ailenle birlikte "
                "evinizde kullanılan enerjinin hangi "
                "kaynaklardan geldiğini öğren."
            )
        })

    if v["screen_time_hours"] > 2:

        options.append({
            "id": "screen",
            "field": "screen_time_hours",
            "value": 2.0,
            "title": "Dijital denge",
            "label": "Ekran süresini 2 saate indir",
            "icon": "phone",
            "symbol": "▣",
            "before": f"{v['screen_time_hours']:g} saat",
            "after": "2 saat",
            "guide_title": "Ekran dışında hayatı keşfet",
            "guide": (
                "Gereksiz ekran kullanımını azalt. "
                "Boş zamanının bir bölümünü kitap okumaya, "
                "spor yapmaya veya doğada vakit geçirmeye ayır. "
                "Kullanmadığın cihazları kapatmayı unutma."
            )
        })

    if v["eco_actions"] < 5:

        options.append({
            "id": "eco",
            "field": "eco_actions",
            "value": 5,
            "title": "Çevreci yaşam",
            "label": "5 çevreci davranış gerçekleştir",
            "icon": "leaf",
            "symbol": "♧",
            "before": f"{v['eco_actions']} davranış",
            "after": "5 davranış",
            "guide_title": "Küçük görevlerle fark yarat",
            "guide": (
                "Işıkları kapat, su tasarrufu yap, atıkları ayır, "
                "matara kullan ve uygun mesafelerde yürümeyi "
                "tercih et. Eko Görevler bölümünden bu "
                "alışkanlıkları günlük yaşamına kazandır."
            )
        })

    if v["transport_mode"] in ["Car", "Bus", "EV"]:

        options.append({
            "id": "transport",
            "field": "transport_mode",
            "value": "Bike",
            "title": "Çevre dostu ulaşım",
            "label": "Uygun mesafelerde bisikleti tercih et",
            "icon": "bike",
            "symbol": "🚲",
            "before": TRANSPORT_NAMES.get(
                v["transport_mode"],
                v["transport_mode"]
            ),
            "after": "Bisiklet",
            "guide_title": "Pedallarını geleceğe çevir",
            "guide": (
                "Mesafenin uygun, güzergâhın güvenli ve "
                "ailenin onayının olduğu durumlarda "
                "bisiklet kullanmayı değerlendir. "
                "Kaskını takmayı ve trafik kurallarına "
                "uymayı unutma."
            )
        })

    return options


# ==========================================
# 10. ANİMASYONLU KARBON TAHMİN PANELİ
# ==========================================

def lab_result_panel(current, new):

    difference = current - new

    percentage = (
        abs(difference) / current * 100
        if current > 0
        else None
    )

    percent_text = (
        f" (%{format_number(percentage, 1)})"
        if percentage is not None
        else ""
    )

    if difference > 0.05:

        title = "Daha Yeşil Bir Adım!"

        color = "#A6D96A"

        change = (
            f"↓ {format_number(difference)} kg "
            f"tahmini azalma{percent_text}"
        )

        message = (
            "Seçtiğin alışkanlıklarla model daha düşük "
            "bir karbon ayak izi tahmin ediyor."
        )

    elif difference < -0.05:

        title = "Yeni Bir Keşif"

        color = "#E6BC65"

        change = (
            f"↑ {format_number(abs(difference))} kg "
            f"tahmini artış{percent_text}"
        )

        message = (
            "Bu seçimlerle model daha yüksek bir değer "
            "tahmin etti. Farklı kombinasyonları "
            "deneyerek yeni sonuçlar keşfedebilirsin."
        )

    else:

        title = "Küçük Adımlar da Değerli"

        color = "#D9EBC7"

        change = (
            f"≈ {format_number(abs(difference))} kg "
            "tahmini fark"
        )

        message = (
            "Yeni tahminin mevcut sonucuna oldukça yakın. "
            "Farklı alışkanlıkları birlikte deneyebilirsin."
        )

    data = {
        "current": current,
        "new": new,
        "title": title,
        "color": color,
        "change": change,
        "message": message
    }

    template = """
<!DOCTYPE html>
<html lang="tr">
<meta charset="UTF-8">

<style>

* { box-sizing:border-box; }

body {
    margin:0;
    background:transparent;
    font-family:system-ui,sans-serif;
}

.panel {
    background:#102E25;
    border-radius:22px;
    padding:26px;
    color:white;
}

.tag {
    color:#A6D96A;
    font-weight:800;
    font-size:11px;
    letter-spacing:1.5px;
    margin-bottom:20px;
}

.numbers {
    display:grid;
    grid-template-columns:1fr auto 1fr;
    align-items:center;
    gap:20px;
}

.label {
    color:#C9E0CD;
    font-size:14px;
}

.number {
    font-size:clamp(27px,5vw,46px);
    font-weight:850;
    font-variant-numeric:tabular-nums;
}

.unit {
    font-size:17px;
}

.arrow {
    color:#A6D96A;
    font-size:30px;
}

.track {
    height:11px;
    border-radius:12px;
    background:#36564A;
    overflow:hidden;
    margin-top:12px;
}

.bar {
    height:100%;
    width:0;
    border-radius:12px;
    transition:width 1s ease;
}

.divider {
    height:1px;
    background:#FFFFFF22;
    margin:24px 0 18px;
}

#title {
    font-size:24px;
    font-weight:800;
}

#change {
    font-size:22px;
    font-weight:750;
    margin:9px 0;
}

#message {
    color:#DCEBDD;
    font-size:15px;
    line-height:1.7;
}

@media(max-width:480px) {

    .panel { padding:18px; }

    .numbers { gap:8px; }

    .label { font-size:12px; }

    .unit { font-size:13px; }

    #title { font-size:20px; }

    #change { font-size:18px; }
}

@media(prefers-reduced-motion:reduce) {

    * { transition:none!important; }
}

</style>

<body>

<div class="panel">

    <div class="tag">
        YENİ YAŞAM SENARYON
    </div>

    <div class="numbers">

        <div>

            <div class="label">Mevcut tahmin</div>

            <div class="number">

                <span id="old"></span>

                <span class="unit">kg</span>

            </div>

            <div class="track">

                <div
                    id="oldBar"
                    class="bar"
                    style="background:#A8C3AE">
                </div>

            </div>

        </div>

        <div class="arrow">→</div>

        <div>

            <div class="label">Yeni tahmin</div>

            <div class="number">

                <span id="new"></span>

                <span class="unit">kg</span>

            </div>

            <div class="track">

                <div id="newBar" class="bar"></div>

            </div>

        </div>

    </div>

    <div class="divider"></div>

    <div id="title"></div>

    <div id="change"></div>

    <div id="message"></div>

</div>

<script>

const data = __DATA__;

const reduced = matchMedia(
    "(prefers-reduced-motion:reduce)"
).matches;

const format = n => n.toLocaleString(
    "tr-TR",
    {
        minimumFractionDigits:2,
        maximumFractionDigits:2
    }
);

document.getElementById("old").textContent =
    format(data.current);

const number = document.getElementById("new");

number.style.color = data.color;

document.getElementById("title").textContent =
    data.title;

document.getElementById("change").textContent =
    data.change;

document.getElementById("change").style.color =
    data.color;

document.getElementById("message").textContent =
    data.message;

const maximum = Math.max(
    data.current,
    data.new,
    0.01
) * 1.12;

const oldBar = document.getElementById("oldBar");

const newBar = document.getElementById("newBar");

newBar.style.background = data.color;

function bars() {

    oldBar.style.width =
        data.current / maximum * 100 + "%";

    newBar.style.width =
        data.new / maximum * 100 + "%";
}

if (reduced) {

    number.textContent = format(data.new);

    bars();

} else {

    number.textContent = format(data.current);

    requestAnimationFrame(() => {

        requestAnimationFrame(bars);
    });

    const start = performance.now();

    function animate(now) {

        const t = Math.min(
            1,
            (now-start)/950
        );

        const eased = 1-Math.pow(1-t,3);

        const value =
            data.current +
            (data.new-data.current)*eased;

        number.textContent = format(value);

        if(t<1) {

            requestAnimationFrame(animate);

        } else {

            number.textContent = format(data.new);
        }
    }

    requestAnimationFrame(animate);
}

</script>

</body>
</html>
"""

    components.html(
        template.replace("__DATA__", safe_json(data)),
        height=350,
        scrolling=True
    )


# ==========================================
# 11. KİŞİSEL YEŞİL YOL HARİTASI
# ==========================================

def show_roadmap(selected_options):

    content = (
        '<div class="roadmap">'

        '<div class="ecolab-tag">'
        'KİŞİSEL EKO REHBERİN'
        '</div>'

        '<div class="ecolab-title">'
        'Sana Özel Yeşil Yol Haritası'
        '</div>'

        '<div class="ecolab-description">'
        'Seçtiğin alışkanlıklara göre günlük yaşamında '
        'uygulayabileceğin küçük adımlar.'
        '</div>'
    )

    for option in selected_options:

        content += (
            '<div class="roadmap-item">'

            '<div class="roadmap-icon">'
            + svg_icon(option["icon"])
            + '</div>'

            '<div>'

            '<div class="roadmap-title">'
            + html.escape(option["guide_title"])
            + '</div>'

            '<div class="roadmap-text">'
            + html.escape(option["guide"])
            + '</div>'

            '</div></div>'
        )

    content += (
        '<div class="eco-scenario-message">'
        'Her yeni alışkanlık, daha bilinçli ve '
        'sürdürülebilir bir yaşam için yeni bir başlangıçtır.'
        '</div></div>'
    )

    st.markdown(
        content,
        unsafe_allow_html=True
    )


# ==========================================
# 12. EKO LAB ANA SİMÜLATÖRÜ
# ==========================================

def eco_lab(v, current_prediction):

    st.markdown(
        '<div class="ecolab-intro">'

        '<div class="ecolab-tag">'
        'ECO LAB / YAŞAM SİMÜLATÖRÜ'
        '</div>'

        '<div class="ecolab-title">'
        'Kendi Yeşil Geleceğini Tasarla'
        '</div>'

        '<div class="ecolab-description">'
        'Yeni yaşam tarzında hangi alışkanlıkları '
        'değiştirmek istersin? Birden fazla seçim '
        'yaparak gezegen üzerindeki olası etkilerini '
        'birlikte keşfet.'
        '</div>'

        '</div>',

        unsafe_allow_html=True
    )

    options = get_lab_options(v)

    valid_ids = {
        option["id"]
        for option in options
    }

    S.lab_selected = (
        set(S.lab_selected) & valid_ids
    )

    if not options:

        st.success(
            "Harika! Mevcut alışkanlıkların EkoLab'daki "
            "tüm hedefleri zaten karşılıyor."
        )

        st.button(
            "Eko görevlerine devam et",
            type="primary",
            key="lab_no_options_tasks",
            on_click=go_page,
            args=(PAGES[3],)
        )

        return

    # Çoklu seçim kartları

    for option in options:

        key = option["id"]

        selected = key in S.lab_selected

        label = (
            option["symbol"]
            + "  "
            + option["label"]
            + ("    ✓" if selected else "    ○")
        )

        st.button(
            label,
            key="lab_choice_" + key,
            type="primary" if selected else "secondary",
            use_container_width=True,
            on_click=toggle_lab,
            args=(key,)
        )

    selected_options = [
        option
        for option in options
        if option["id"] in S.lab_selected
    ]

    count = len(selected_options)

    st.markdown(
        '<div class="lab-summary">'

        f'<div class="lab-summary-number">'
        f'{count} yeni seçim'
        '</div>'

        '<div class="lab-summary-text">'
        'Kendi çevreci yaşam senaryonu oluşturuyorsun.'
        '</div>'

        '<div class="lab-summary-detail">'
        'Seçimlerinle yaşam bahçeni şekillendir. '
        'Farklı alışkanlıkların birlikte oluşturabileceği '
        'etkileri keşfet.'
        '</div>'

        '</div>',

        unsafe_allow_html=True
    )

    if count == 0:

        st.info(
            "Bahçenin dönüşümünü keşfetmek için "
            "yukarıdaki alışkanlıklardan en az birini seç."
        )

        return

    st.button(
        "Seçimlerimi temizle",
        key="lab_reset",
        on_click=reset_lab
    )

    # Önce ve sonra alışkanlıkları

    st.subheader("Hayatında neler değişiyor?")

    for option in selected_options:

        st.markdown(
            '<div class="change-card">'

            '<div class="change-title">'
            + html.escape(option["title"])
            + '</div>'

            '<div class="change-values">'

            '<div class="change-old">'
            + html.escape(option["before"])
            + '</div>'

            '<div class="change-arrow">→</div>'

            '<div class="change-new">'
            + html.escape(option["after"])
            + '</div>'

            '</div></div>',

            unsafe_allow_html=True
        )

    # Orijinal kullanıcı değerleri korunur.
    # Seçilen alışkanlıklar yeni bir kopyada değiştirilir.

    new_values = v.copy()

    for option in selected_options:

        new_values[option["field"]] = option["value"]

    try:

        new_prediction = model_prediction(new_values)

    except Exception as error:

        st.error(
            f"Yeni yaşam senaryosu hesaplanamadı: {error}"
        )

        return

    # Animasyonlu model sonucu

    st.subheader("Seçimlerinin etkisini keşfet.")

    lab_result_panel(
        current_prediction,
        new_prediction
    )

    # ======================================
    # YENİ YAŞAM BAHÇEM
    # İKİ AYNI GEZEGEN YERİNE
    # ======================================

    living_garden(
        current=current_prediction,
        new=new_prediction,
        selected_options=selected_options
    )

    # Karşılaştırma grafiği

    difference = current_prediction - new_prediction

    new_color = (
        "#248A60"
        if difference > 0.05
        else "#E6BC65"
        if difference < -0.05
        else "#A9B9AD"
    )

    fig = go.Figure(
        go.Bar(
            x=[
                current_prediction,
                new_prediction
            ],
            y=[
                "Mevcut yaşam tarzın",
                "Yeni yaşam senaryon"
            ],
            orientation="h",
            marker_color=[
                "#102E25",
                new_color
            ],
            text=[
                f"{format_number(current_prediction)} kg",
                f"{format_number(new_prediction)} kg"
            ],
            textposition="auto",
            hovertemplate=(
                "%{y}: %{x:.2f} kg"
                "<extra></extra>"
            )
        )
    )

    fig.update_layout(
        height=220,
        margin=dict(
            l=10,
            r=20,
            t=15,
            b=30
        ),
        paper_bgcolor="#F5F7F0",
        plot_bgcolor="#F5F7F0",
        font=dict(
            color="#20352B",
            size=14
        ),
        xaxis=dict(
            title="Günlük karbon ayak izi tahmini (kg)",
            rangemode="tozero"
        ),
        yaxis=dict(
            autorange="reversed"
        ),
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )

    # Kişisel öneriler

    show_roadmap(selected_options)

    st.button(
        "Yeşil yolculuğuma başla",
        key="lab_start_tasks",
        type="primary",
        use_container_width=True,
        on_click=go_page,
        args=(PAGES[3],)
    )


# ==========================================
# 13. XP VE OYUN ANİMASYONU
# ==========================================


def xp_panel(completed, reward=None):

    total_xp = completed * 25
    max_xp = len(TASKS) * 25
    old_xp = total_xp - 25 if reward else total_xp

    level = game_level()

    level_up = bool(
        reward
        and reward["old_level"] != reward["new_level"]
    )

    # Sıradaki seviye ve gereken XP

    next_goal = "Tüm hedefler tamamlandı"
    remaining = 0

    for index in range(completed + 1, len(LEVELS)):

        if LEVELS[index] != level:

            next_goal = LEVELS[index]
            remaining = index * 25 - total_xp
            break

    if completed == 5:

        rank = "Eko Kahraman rozeti"

    elif completed >= 3:

        rank = "Doğa Dostu rozeti"

    elif completed >= 1:

        rank = "İlk Filiz rozeti"

    else:

        rank = "İlk rozetini keşfet"

    if completed == len(TASKS):

        reward_title = "EKO KAHRAMAN"
        congrats = "Doğanın kahramanı sensin!"
        message = (
            "Tüm görevleri tamamladın ve "
            "bütün rozetleri kazandın."
        )

    elif level_up:

        reward_title = "YENİ SEVİYE"
        congrats = f"Harikasın, {level}!"
        message = (
            "Küçük seçimlerin büyük bir "
            "geleceğin parçası."
        )

    elif reward:

        reward_title = "GÖREV TAMAMLANDI"
        congrats = "Bir adım daha ileri!"
        message = TASKS[reward["index"]][0]

    else:

        reward_title = "YEŞİL MACERAN"
        congrats = "Geleceği birlikte yeşertelim."
        message = (
            "Görevlerini tamamla, deneyim kazan "
            "ve yeni seviyelerin kilidini aç."
        )

    data = {
        "completed": completed,
        "total": len(TASKS),
        "xp": total_xp,
        "maxXP": max_xp,
        "oldXP": old_xp,
        "level": level,
        "levelUp": level_up,
        "reward": bool(reward),
        "rank": rank,
        "rewardTitle": reward_title,
        "congrats": congrats,
        "message": message,
        "nextGoal": next_goal,
        "remaining": remaining
    }

    data_json = (
        json.dumps(data, ensure_ascii=False)
        .replace("<", "\\u003c")
    )

    template = """
<!DOCTYPE html>
<html lang="tr">

<head>
<meta charset="UTF-8">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: transparent;
    font-family: system-ui, -apple-system, sans-serif;
    color: #EDF5E7;
}


/* ANA OYUN PANELİ */

.quest {

    background: radial-gradient(
        ellipse at 12% 0%,
        #245944 0%,
        #102E25 47%,
        #0D271F 100%
    );

    padding: 30px;
    border-radius: 26px;
    overflow: hidden;
    border: 1px solid #47705A;
}


/* ÜST MARKA */

.topline {

    display: flex;
    justify-content: space-between;
    gap: 10px;

    font-size: 11px;
    font-weight: 750;
    letter-spacing: 1.6px;

    color: #A7C6AF;

    border-bottom: 1px solid #FFFFFF18;
    padding-bottom: 16px;
}

.topline span:first-child {
    color: #DCC17B;
}


/* SEVİYE VE MADALYON */

.hero {

    display: flex;
    gap: 24px;
    align-items: center;

    margin: 22px 0 26px;
}

.medal {

    width: 145px;
    flex-shrink: 0;

    filter: drop-shadow(
        0 0 16px #E6C77835
    );

    animation: medalFloat 4s ease-in-out infinite;
}

.details {
    flex: 1;
    min-width: 0;
}

.tag {

    font-size: 13px;
    letter-spacing: 2.5px;
    color: #DCC17B;
    font-weight: 800;
}

.details h2 {

    font-size: clamp(23px, 4vw, 38px);
    letter-spacing: -1px;

    margin: 9px 0;

    color: #FFFFFF;

    line-height: 1.15;
}

.details p {

    font-size: 15px;
    line-height: 1.5;

    color: #B6CEBA;
    margin: 8px 0 15px;
}

.rank {

    display: inline-flex;
    align-items: center;
    gap: 8px;

    color: #E6C778;

    font-size: 12px;

    border: 1px solid #DCC17B44;
    padding: 8px 12px;

    border-radius: 8px;
    background: #DCC17B0B;
}


/* XP SAYACI */

.score {

    text-align: right;
    white-space: nowrap;
}

.score small {

    font-size: 11px;
    letter-spacing: 1.5px;
    color: #B6CEBA;
}

.score div {

    font-size: clamp(34px, 5vw, 52px);
    font-weight: 850;

    color: #B3E17D;

    font-variant-numeric: tabular-nums;
}

.score b {
    font-size: 22px;
}

.score p {

    font-size: 14px;

    color: #B6CEBA;
    margin: 0;
}


/* IŞIKLI İLERLEME ÇUBUĞU */

.track {

    height: 16px;
    padding: 3px;

    border-radius: 20px;
    background: #071E17;

    border: 1px solid #73977B44;
}

#fill {

    height: 100%;
    width: 0;

    border-radius: 15px;

    background: linear-gradient(
        90deg,
        #419B6D,
        #A6D96A,
        #D2ED9C
    );

    box-shadow: 0 0 15px #A6D96A55;

    transition: width 1s
        cubic-bezier(.2,.8,.2,1);
}

.tracklabels {

    display: flex;
    justify-content: space-between;

    color: #B6CEBA;
    font-size: 14px;

    margin-top: 12px;
}

.tracklabels strong {
    color: #B3E17D;
}


/* XP YOLCULUĞU */

.journey {

    display: flex;
    justify-content: space-between;

    position: relative;

    margin: 30px 0 18px;
}

.journey:before {

    content: "";

    height: 1px;
    position: absolute;

    background: #6F937750;

    left: 10%;
    right: 10%;
    top: 24px;
}

.milestone {

    position: relative;
    text-align: center;

    width: 20%;

    font-size: 12px;
    color: #8CA998;
}

.node {

    margin: auto auto 10px;

    border-radius: 50%;

    width: 48px;
    height: 48px;

    background: #1A3B2F;
    border: 1px solid #496858;

    display: grid;
    place-items: center;

    color: #7F9F8C;

    font-size: 21px;

    transition: all .6s ease;
}

.milestone.done .node {

    background: #A6D96A;
    color: #163A29;

    border-color: #D7EDAE;

    box-shadow: 0 0 14px #A6D96A35;
}

.milestone.current .node {

    outline: 2px solid #E6BC65;
    outline-offset: 4px;

    animation: nodeGlow 2s ease-in-out infinite;
}

.milestone.done {
    color: #C8E6A7;
}


/* BAŞARI KUTLAMASI */

.celebration {

    position: relative;
    overflow: hidden;

    background: radial-gradient(
        ellipse,
        #32614666,
        transparent 70%
    );

    border-top: 1px solid #ADC9AC22;
    border-bottom: 1px solid #ADC9AC22;

    min-height: 230px;

    display: grid;
    place-items: center;

    margin: 24px 0;
    padding: 30px 0;
}

.celebratecontent {

    position: relative;
    text-align: center;
    z-index: 2;
}

.eyebrow {

    font-size: 15px;
    color: #E9C773;

    font-weight: 850;
    letter-spacing: 3px;
}

.reward {

    font-size: clamp(48px, 9vw, 86px);

    font-weight: 900;
    color: #B3E17D;

    letter-spacing: -3px;
    line-height: 1.3;

    text-shadow: 0 0 32px #A6D96A55;
}

.congrats {

    font-size: 24px;
    font-weight: 750;

    color: #EDF5E7;
}

.celebration p {

    font-size: 15px;
    line-height: 1.6;

    color: #BBD3BE;

    margin: 10px 0;
}


/* ARKA PLAN IŞIK EFEKTİ */

.rays {

    position: absolute;

    width: 400px;
    height: 400px;

    background: repeating-conic-gradient(
        from 0deg,
        transparent 0deg 16deg,
        #C2E4970D 16deg 25deg
    );

    border-radius: 50%;

    animation: spin 38s linear infinite;

    mask-image: radial-gradient(
        black,
        transparent 68%
    );

    -webkit-mask-image: radial-gradient(
        black,
        transparent 68%
    );
}


/* YAPRAK VE YILDIZ KONFETİLERİ */

#particles {

    position: absolute;
    inset: 0;

    pointer-events: none;
}

.particle {

    position: absolute;

    left: 50%;
    top: 50%;

    font-size: 21px;
    color: #DCC17B;

    animation: burst 2.8s ease-out forwards;

    pointer-events: none;
}

.particle.leaf {

    width: 14px;
    height: 23px;

    border-radius: 95% 0 95% 0;

    background: var(--color);
}

.particle.flower {

    color: var(--color);
    font-size: 22px;
}

.celebration.pop .reward {

    animation: pop .8s
        cubic-bezier(.2,.8,.2,1.4);
}


/* SIRADAKİ HEDEF */

.next {

    display: flex;

    justify-content: space-between;
    align-items: center;

    gap: 12px;

    border: 1px solid #C0D5B726;
    border-radius: 14px;

    background: #FFFFFF06;

    padding: 18px;

    margin-top: 18px;
}

.next small {

    display: block;

    font-size: 11px;
    letter-spacing: 1.5px;

    color: #9CBCA4;

    font-weight: 750;
}

.next strong {

    display: block;

    margin-top: 7px;

    font-size: 19px;
    color: #EDF5E7;
}

.next > span {

    font-size: 15px;
    color: #E6C778;
}


/* ANİMASYONLAR */

@keyframes medalFloat {

    0%,100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-5px);
    }
}

@keyframes spin {

    to {
        transform: rotate(360deg);
    }
}

@keyframes pop {

    0% {
        transform: scale(.25);
        opacity: 0;
    }

    70% {
        transform: scale(1.12);
        opacity: 1;
    }

    100% {
        transform: scale(1);
        opacity: 1;
    }
}

@keyframes burst {

    0% {

        transform:
            translate(0,0)
            rotate(0);

        opacity: 1;
    }

    70% {
        opacity: 1;
    }

    100% {

        transform:
            translate(var(--x),var(--y))
            rotate(var(--r));

        opacity: 0;
    }
}

@keyframes shine {

    to {
        opacity: .25;
    }
}

@keyframes nodeGlow {

    50% {

        box-shadow:
            0 0 20px #E6BC6555;
    }
}

.medalspark {

    animation: shine 2s
        ease-in-out infinite alternate;
}


/* MOBİL UYUM */

@media(max-width:600px) {

    .quest {
        padding: 18px;
    }

    .hero {
        gap: 10px;
    }

    .medal {
        width: 85px;
    }

    .details h2 {
        font-size: 22px;
    }

    .details p {
        display: none;
    }

    .rank {
        font-size: 9px;
        padding: 6px;
    }

    .score small {
        font-size: 8px;
    }

    .score div {
        font-size: 29px;
    }

    .score b {
        font-size: 13px;
    }

    .score p {
        font-size: 10px;
    }

    .node {
        width: 36px;
        height: 36px;
    }

    .journey:before {
        top: 18px;
    }

    .congrats {
        font-size: 20px;
    }

    .eyebrow {
        font-size: 12px;
    }

    .next strong {
        font-size: 15px;
    }
}

@media(prefers-reduced-motion:reduce) {

    * {

        animation: none !important;
        transition: none !important;
    }

    .particle {
        display: none;
    }
}

</style>
</head>

<body>

<div class="quest">

    <div class="topline">

        <span>
            ✦ ALLSTAR CARBON AI
        </span>

        <span>
            ECOQUEST / BAŞARI YOLCULUĞUN
        </span>

    </div>


    <!-- SEVİYE MADALYONU -->

    <div class="hero">

        <div class="medal">

            <svg viewBox="0 0 180 190" width="100%">

                <defs>

                    <linearGradient
                        id="gold"
                        x2="1"
                        y2="1">

                        <stop stop-color="#FFF0B6"/>

                        <stop offset=".45"
                              stop-color="#E4BF69"/>

                        <stop offset=".7"
                              stop-color="#A77B37"/>

                        <stop offset="1"
                              stop-color="#F4D990"/>

                    </linearGradient>

                    <radialGradient id="emerald">

                        <stop stop-color="#499C71"/>

                        <stop offset="1"
                              stop-color="#1B4838"/>

                    </radialGradient>

                </defs>


                <circle
                    cx="90"
                    cy="83"
                    r="77"
                    fill="none"
                    stroke="#E6C778"
                    opacity=".3"
                    stroke-dasharray="2 7"/>


                <!-- MADALYON KURDELESİ -->

                <path
                    d="M57 122L42 183L89 160L132 183L123 122Z"
                    fill="#478A68"
                    stroke="#D8B96B"
                    stroke-width="1"/>


                <!-- ALTIN ÇERÇEVE -->

                <path
                    d="M90 12L150 46L150 114L90 150L30 114L30 46Z"
                    fill="url(#emerald)"
                    stroke="url(#gold)"
                    stroke-width="4"/>

                <path
                    d="M90 22L140 51V109L90 138L40 109V51Z"
                    fill="none"
                    stroke="#EAD094"
                    opacity=".45"/>


                <!-- ALTIN MADALYON -->

                <circle
                    cx="90"
                    cy="81"
                    r="43"
                    fill="url(#gold)"/>

                <circle
                    cx="90"
                    cy="81"
                    r="35"
                    fill="none"
                    stroke="#FFF1BF"
                    stroke-width="2"/>


                <!-- SEVİYEYE GÖRE DEĞİŞEN İKON -->

                <g id="medalSymbol"></g>


                <!-- SON SEVİYE TACI -->

                <g
                    id="crown"
                    opacity="0"
                    fill="#F9E5A6"
                    stroke="#B78C40">

                    <path
                        d="M65 18L60 0L77 10L90 1L103 10L120 0L115 18Z"/>

                </g>


                <!-- ALTIN PARILTILAR -->

                <g class="medalspark" fill="#F1D28D">

                    <path
                        d="M19 19l3 7 7 3-7 3-3 7-3-7-7-3 7-3Z"/>

                    <path
                        d="M158 130l3 8 8 3-8 3-3 8-3-8-8-3 8-3Z"/>

                </g>

            </svg>

        </div>


        <!-- SEVİYE BİLGİLERİ -->

        <div class="details">

            <div class="tag" id="levelnum"></div>

            <h2 id="level"></h2>

            <p>
                Doğanın geleceği seninle yeşeriyor.
            </p>

            <div class="rank">

                <span>✦</span>

                <span id="rank"></span>

            </div>

        </div>


        <!-- TOPLAM XP -->

        <div class="score">

            <small>TOPLAM DENEYİM</small>

            <div>

                <span id="xp">0</span>

                <b>XP</b>

            </div>

            <p id="maximum"></p>

        </div>

    </div>


    <!-- İLERLEME ÇUBUĞU -->

    <div class="track">

        <div id="fill"></div>

    </div>

    <div class="tracklabels">

        <span id="tasks"></span>

        <strong id="percent"></strong>

    </div>


    <!-- XP AŞAMALARI -->

    <div class="journey" id="journey"></div>


    <!-- BAŞARI EKRANI -->

    <div class="celebration" id="celebration">

        <div class="rays"></div>

        <div id="particles"></div>

        <div class="celebratecontent">

            <div
                class="eyebrow"
                id="rewardTitle">
            </div>

            <div
                class="reward"
                id="reward">
            </div>

            <div
                class="congrats"
                id="congrats">
            </div>

            <p id="message"></p>

        </div>

    </div>


    <!-- SONRAKİ HEDEF -->

    <div class="next">

        <div>

            <small>SIRADAKİ HEDEF</small>

            <strong id="nextGoal"></strong>

        </div>

        <span id="remaining"></span>

    </div>

</div>


<script>

const data = __DATA__;

const $ = id => document.getElementById(id);

const reduced = matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;


// =========================================
// SEVİYEYE ÖZEL MADALYONLAR
// =========================================

const sprout = `
    <path
        d="M90 106V62"
        fill="none"
        stroke="#285B40"
        stroke-width="4"
        stroke-linecap="round"/>

    <path
        d="M90 84Q52 85 57 52Q90 47 90 84Z"
        fill="#59986A"
        stroke="#285B40"
        stroke-width="2.5"/>

    <path
        d="M90 74Q91 43 124 48Q125 78 90 74Z"
        fill="#7BB278"
        stroke="#285B40"
        stroke-width="2.5"/>
`;

const tree = `
    <path
        d="M90 110V65M90 90L70 75M90 78L110 63"
        fill="none"
        stroke="#8B6543"
        stroke-width="7"
        stroke-linecap="round"/>

    <circle cx="70" cy="68" r="17" fill="#398B61"/>

    <circle cx="110" cy="65" r="19" fill="#4C9C6D"/>

    <circle cx="90" cy="53" r="20" fill="#83B976"/>

    <circle cx="87" cy="49" r="10"
            fill="#B5D98A" opacity=".6"/>
`;

const earth = `
    <circle
        cx="90"
        cy="81"
        r="29"
        fill="#5EBCBD"/>

    <path
        d="M64 69L78 54L91 65L80 82L65 79Z"
        fill="#368E65"/>

    <path
        d="M84 87L97 83L103 98L89 109Z"
        fill="#368E65"/>

    <path
        d="M98 54L116 68L118 82L103 88L96 70Z"
        fill="#368E65"/>

    <path
        d="M76 84L86 95L107 72"
        fill="none"
        stroke="#FFF4D2"
        stroke-width="4"
        stroke-linecap="round"
        stroke-linejoin="round"/>
`;

const heart = `
    <path
        d="M90 113C75 99 51 82 64 66Q77 54 90 71Q103 54 116 66C129 82 105 99 90 113"
        fill="#248A60"/>

    <path
        d="M90 102V76"
        stroke="#C7E9A1"
        stroke-width="3"
        stroke-linecap="round"/>

    <path
        d="M90 88Q75 87 77 76Q90 75 90 88M90 83Q91 71 104 72Q106 83 90 83"
        fill="#B5D98A"/>
`;

if (data.completed === 5) {

    $("medalSymbol").innerHTML = heart;

} else if (data.completed === 4) {

    $("medalSymbol").innerHTML = earth;

} else if (data.completed >= 2) {

    $("medalSymbol").innerHTML = tree;

} else {

    $("medalSymbol").innerHTML = sprout;
}

$("crown").style.opacity =
    data.completed === 5 ? "1" : "0";


// =========================================
// SEVİYE VE XP BİLGİLERİ
// =========================================

const percent = Math.round(
    data.xp / data.maxXP * 100
);

const levelNumbers = [
    1, 2, 3, 3, 4, 5
];

$("levelnum").textContent =
    "SEVİYE " +
    String(
        levelNumbers[data.completed]
    ).padStart(2,"0");

$("level").textContent = data.level;

$("rank").textContent = data.rank;

$("maximum").textContent =
    data.maxXP + " XP hedefi";

$("tasks").textContent =
    data.completed + " / " +
    data.total + " görev tamamlandı";

$("percent").textContent =
    "%" + percent;

$("nextGoal").textContent =
    data.nextGoal;

$("remaining").textContent =
    data.remaining > 0
        ? data.remaining + " XP kaldı"
        : "%100 başarı";


// =========================================
// XP AŞAMALARI
// =========================================

$("journey").innerHTML = Array.from(
    {length:data.total},
    (_,i) => {

        const done =
            i < data.completed;

        const current =
            i === data.completed - 1;

        return `
            <div class="milestone
                ${done ? "done" : ""}
                ${current ? "current" : ""}">

                <div class="node">

                    ${done
                        ? "✓"
                        : i === data.total-1
                        ? "♛"
                        : "◇"}

                </div>

                ${(i+1)*25} XP

            </div>
        `;
    }
).join("");


// =========================================
// BAŞARI MESAJLARI
// =========================================

$("rewardTitle").textContent =
    "✧ " + data.rewardTitle + " ✧";

$("congrats").textContent =
    data.congrats;

$("message").textContent =
    data.message;

if (data.reward) {

    $("reward").textContent =
        "+25 XP";

} else {

    $("reward").textContent =
        data.xp + " XP";
}


// =========================================
// XP SAYACI ANİMASYONU
// =========================================

$("xp").textContent = data.oldXP;

$("fill").style.width =
    data.oldXP / data.maxXP * 100 + "%";

if (data.reward && !reduced) {

    const start = performance.now();

    function animateXP(now) {

        const t = Math.min(
            1,
            (now-start)/1000
        );

        const eased =
            1-Math.pow(1-t,3);

        const value = Math.round(
            data.oldXP +
            (data.xp-data.oldXP)*eased
        );

        $("xp").textContent = value;

        if (t<1) {

            requestAnimationFrame(animateXP);

        } else {

            $("xp").textContent = data.xp;
        }
    }

    requestAnimationFrame(animateXP);

    requestAnimationFrame(() => {

        requestAnimationFrame(() => {

            $("fill").style.width =
                percent + "%";
        });
    });

} else {

    $("xp").textContent = data.xp;

    $("fill").style.width =
        percent + "%";
}


// =========================================
// YAPRAK, ÇİÇEK VE YILDIZ KUTLAMASI
// =========================================

if (data.reward && !reduced) {

    $("celebration").classList.add("pop");

    const colors = [
        "#A6D96A",
        "#6CAA80",
        "#E8BC78",
        "#E9A6BA",
        "#D5B9E7"
    ];

    const quantity =
        data.completed === data.total
            ? 65
            : data.levelUp
            ? 45
            : 28;

    for (let i=0; i<quantity; i++) {

        const particle =
            document.createElement("span");

        const type = i%5;

        if (type===0) {

            particle.className = "particle";

            particle.textContent = "✦";

        } else if (type===1) {

            particle.className =
                "particle flower";

            particle.textContent = "✿";

        } else {

            particle.className =
                "particle leaf";
        }

        const angle =
            i * Math.PI*2 / quantity;

        const distance =
            80 + Math.random()*270;

        particle.style.setProperty(
            "--x",
            Math.cos(angle)*distance+"px"
        );

        particle.style.setProperty(
            "--y",
            Math.sin(angle)*distance*.65+"px"
        );

        particle.style.setProperty(
            "--r",
            i*47+"deg"
        );

        particle.style.setProperty(
            "--color",
            colors[i%colors.length]
        );

        $("particles").appendChild(
            particle
        );

        setTimeout(
            () => particle.remove(),
            2900
        );
    }
}

</script>

</body>
</html>
"""

    components.html(
        template.replace("__DATA__", data_json),
        height=720,
        scrolling=True
    )

# ==========================================
# 14. BAŞARI ROZETLERİ
# ==========================================


def badge_card(title, threshold, color, symbol):

    completed = len(S.done)
    unlocked = completed >= threshold

    required_xp = threshold * 25
    remaining = max(0, threshold - completed)

    # ======================================
    # ROZET RENKLERİ VE ÖZELLİKLERİ
    # ======================================

    designs = {
        1: {
            "rank": "BRONZ",
            "light": "#F5D2A5",
            "metal": "#B47846",
            "background": "#FCF4E9",
            "description": "Yeşil yolculuğunun ilk adımı."
        },

        3: {
            "rank": "GÜMÜŞ",
            "light": "#EDF4F1",
            "metal": "#819E9A",
            "background": "#EEF5F1",
            "description": "Doğanın güçlü bir dostusun."
        },

        5: {
            "rank": "ALTIN",
            "light": "#FFF0AE",
            "metal": "#C4973D",
            "background": "#FFF7DF",
            "description": "Gezegenin gerçek kahramanı."
        }
    }

    design = designs[threshold]

    rank = design["rank"]
    light = design["light"]
    metal = design["metal"]
    background = design["background"]
    description = design["description"]

    uid = f"eco_award_{threshold}"

    # ======================================
    # BRONZ ROZET — İLK FİLİZ
    # ======================================

    sprout = """
    <ellipse
        cx="90" cy="116"
        rx="25" ry="6"
        fill="#B3C394"/>

    <path
        d="M90 116Q85 96 91 69"
        stroke="#775A3D"
        stroke-width="4"
        stroke-linecap="round"
        fill="none"/>

    <path
        d="M89 94Q56 94 59 69Q87 66 89 94Z"
        fill="#54996A"
        stroke="#28744F"
        stroke-width="1.5"/>

    <path
        d="M90 83Q91 57 117 60Q120 85 90 83Z"
        fill="#8BC17B"
        stroke="#28744F"
        stroke-width="1.5"/>

    <circle
        cx="110" cy="101"
        r="3"
        fill="#E0B962"/>

    <circle
        cx="72" cy="104"
        r="2"
        fill="#E0B962"/>
    """

    # ======================================
    # GÜMÜŞ ROZET — ÇİÇEKLİ YAŞAM AĞACI
    # ======================================

    tree = """
    <path
        d="M84 119L87 70H96L98 119Z"
        fill="#97704D"/>
    """

    tree_positions = [
        (69, 83, 20),
        (111, 82, 20),
        (90, 66, 23),
        (91, 92, 23)
    ]

    for x, y, r in tree_positions:

        tree += (
            f'<circle cx="{x}" cy="{y}" '
            f'r="{r}" fill="#348B60"/>'

            f'<circle cx="{x-3}" cy="{y-5}" '
            f'r="{r*0.75}" fill="#83B976"/>'
        )

    # Ağacın üzerindeki pembe çiçekler

    flower_positions = [
        (69, 75),
        (107, 91),
        (88, 60)
    ]

    for x, y in flower_positions:

        tree += f'<g transform="translate({x} {y})">'

        for angle in [0, 72, 144, 216, 288]:

            tree += (
                '<ellipse cy="-4" '
                'rx="2.6" ry="4" '
                f'transform="rotate({angle})" '
                'fill="#ECA7BE"/>'
            )

        tree += (
            '<circle r="2.4" fill="#F2CE76"/>'
            '</g>'
        )

    # ======================================
    # ALTIN ROZET — GAIA
    # ======================================

    gaia = f"""
    <defs>

        <clipPath id="{uid}_earth">

            <circle
                cx="90"
                cy="86"
                r="33"/>

        </clipPath>

    </defs>

    <circle
        cx="90" cy="86"
        r="33"
        fill="#65C4C7"/>

    <g clip-path="url(#{uid}_earth)"
       fill="#399D73">

        <path
            d="M63 67Q78 50 89 60L84 75L68 85L60 78Z"/>

        <path
            d="M84 91L100 85L108 98L92 118L80 104Z"/>

        <path
            d="M97 55Q122 62 123 81L108 83L100 71Z"/>

    </g>

    <!-- GÖZLER -->

    <g class="award-eyes">

        <ellipse
            cx="79" cy="84"
            rx="3" ry="5"
            fill="#173F48"/>

        <ellipse
            cx="101" cy="84"
            rx="3" ry="5"
            fill="#173F48"/>

        <circle
            cx="80" cy="82"
            r="1"
            fill="white"/>

        <circle
            cx="102" cy="82"
            r="1"
            fill="white"/>

    </g>

    <!-- GÜLÜMSEME -->

    <path
        d="M85 91Q90 98 95 91"
        stroke="#173F48"
        fill="none"
        stroke-width="2"
        stroke-linecap="round"/>

    <!-- PEMBE YANAKLAR -->

    <ellipse
        cx="73" cy="92"
        rx="5" ry="3"
        fill="#ECA8B4"/>

    <ellipse
        cx="107" cy="92"
        rx="5" ry="3"
        fill="#ECA8B4"/>

    <!-- SABİT KALP -->

    <path
        d="M90 112C72 99 81 92 90 101C99 92 108 99 90 112"
        fill="#ECA8B4"/>

    <!-- KALBİ TUTAN KOLLAR -->

    <path
        d="M64 96Q71 111 83 105M116 96Q109 111 97 105"
        fill="none"
        stroke="#349873"
        stroke-width="5"
        stroke-linecap="round"/>
    """

    # ======================================
    # KİLİTLİ ROZET
    # ======================================

    lock = """
    <rect
        x="72" y="82"
        width="36" height="30"
        rx="6"
        fill="#A5B8AD"/>

    <path
        d="M79 82V69A11 11 0 0 1 101 69V82"
        fill="none"
        stroke="#A5B8AD"
        stroke-width="6"/>

    <circle
        cx="90" cy="94"
        r="4"
        fill="#476457"/>

    <path
        d="M90 94V102"
        stroke="#476457"
        stroke-width="3"
        stroke-linecap="round"/>
    """

    # ======================================
    # ROZET SEMBOLÜNÜ BELİRLE
    # ======================================

    if threshold == 1:

        artwork = sprout

    elif threshold == 3:

        artwork = tree

    else:

        artwork = gaia

    if not unlocked:

        artwork = lock

    # Altın rozete özel taç

    crown = ""

    if threshold == 5 and unlocked:

        crown = """
        <g class="award-crown">

            <path
                d="M65 19L59 1L77 11L90 0L103 11L121 1L115 19Z"
                fill="#F2D17D"
                stroke="#B58B40"
                stroke-width="1.5"/>

            <circle
                cx="90"
                cy="13"
                r="4"
                fill="#57A477"/>

        </g>
        """

    # ======================================
    # ALTIN, GÜMÜŞ VE BRONZ ÇERÇEVE
    # ======================================

    svg = f"""
    <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox="0 0 180 205"
        class="award-svg"
        role="img"
        aria-label="{html.escape(title)} rozeti">

        <defs>

            <linearGradient
                id="{uid}_metal"
                x1="0"
                y1="0"
                x2="1"
                y2="1">

                <stop
                    stop-color="{light}"/>

                <stop
                    offset=".45"
                    stop-color="{metal}"/>

                <stop
                    offset=".75"
                    stop-color="{light}"/>

                <stop
                    offset="1"
                    stop-color="{metal}"/>

            </linearGradient>

            <radialGradient id="{uid}_green">

                <stop stop-color="#407A58"/>

                <stop
                    offset="1"
                    stop-color="#153D2E"/>

            </radialGradient>

        </defs>

        <!-- GÖLGE -->

        <ellipse
            cx="90"
            cy="188"
            rx="48"
            ry="8"
            fill="#102E25"
            opacity=".10"/>

        <g class="award-float">

            <!-- NOKTALI DIŞ ÇERÇEVE -->

            <circle
                cx="90"
                cy="91"
                r="76"
                stroke="{metal}"
                stroke-dasharray="2 6"
                fill="none"/>

            <!-- KURDELE -->

            <path
                d="M49 123L35 182L88 160L144 182L131 123Z"
                fill="#287D5B"
                stroke="{metal}"
                stroke-width="1.4"/>

            <!-- METAL ÇERÇEVE -->

            <path
                d="M90 15L155 50V119L90 158L25 119V50Z"
                fill="url(#{uid}_metal)"/>

            <!-- ZÜMRÜT YEŞİLİ İÇ KISIM -->

            <path
                d="M90 23L147 55V114L90 149L33 114V55Z"
                fill="url(#{uid}_green)"/>

            <!-- MADALYON -->

            <circle
                cx="90"
                cy="86"
                r="45"
                fill="url(#{uid}_metal)"/>

            <circle
                cx="90"
                cy="86"
                r="39"
                fill="#E6EED5"
                stroke="#FFFFFF"
                stroke-width="1.7"/>

            <!-- ROZETİN İÇ SEMBOLÜ -->

            {artwork}

            <!-- ALTIN TAÇ -->

            {crown}

            <!-- PARILTI EFEKTLERİ -->

            <g
                class="award-sparkles"
                stroke="{metal}"
                stroke-width="2.5"
                stroke-linecap="round">

                <path d="M17 22v12m-6-6h12"/>

                <path d="M158 133v12m-6-6h12"/>

                <path d="M154 19v12m-6-6h12"/>

            </g>

        </g>

    </svg>
    """

    # ======================================
    # KAZANIM DURUMU
    # ======================================

    if unlocked:

        status = """
        <div class="award-status earned">
            <span class="award-check">✓</span>
            Kazanıldı
        </div>
        """

        state_class = "unlocked"

    else:

        status = f"""
        <div class="award-status locked-text">
            🔒 {remaining} görev kaldı
        </div>
        """

        state_class = "locked"

    # ======================================
    # KART TASARIMI VE ANİMASYONLAR
    # ======================================

    css = """
    <style>

    * {
        box-sizing: border-box;
    }

    body {
        margin: 0;
        padding: 10px 3px;
        background: transparent;
        font-family: system-ui, -apple-system, sans-serif;
    }

    .premium-award {

        position: relative;

        display: flex;
        flex-direction: column;
        align-items: center;

        text-align: center;

        background: var(--award-bg);

        border: 1px solid var(--award-metal);

        border-radius: 22px;

        padding: 20px 16px;

        overflow: hidden;

        transition:
            transform .35s ease,
            box-shadow .35s ease;
    }

    .premium-award.unlocked:hover {

        transform: translateY(-5px);

        box-shadow:
            0 10px 25px #102E2515;
    }

    .award-rank {

        color: var(--award-metal);

        font-size: 14px;

        font-weight: 800;

        letter-spacing: 1.8px;

        margin-bottom: 12px;
    }

    .award-svg {

        display: block;

        width: 100%;

        max-width: 245px;

        height: 245px;

        margin: 0 auto;
    }

    .award-name {

        color: #102E25;

        font-size: 22px;

        font-weight: 800;

        margin: 14px 0 8px;

        line-height: 1.3;
    }

    .award-description {

        color: #65786B;

        font-size: 14px;

        line-height: 1.5;

        min-height: 42px;

        display: flex;
        align-items: center;
        justify-content: center;

        margin: 0;
    }

    .award-xp {

        color: var(--award-metal);

        font-size: 25px;

        font-weight: 800;

        margin: 12px 0 20px;
    }

    .award-divider {

        width: 100%;

        height: 1px;

        background: #102E2520;

        margin-bottom: 18px;
    }

    .award-status {

        display: flex;
        align-items: center;
        justify-content: center;

        gap: 7px;

        font-size: 14px;

        font-weight: 700;

        min-height: 25px;
    }

    .award-status.earned {

        color: #248A60;
    }

    .award-check {

        display: inline-flex;

        justify-content: center;
        align-items: center;

        width: 18px;
        height: 18px;

        border-radius: 50%;

        background: #248A60;

        color: white;

        font-size: 11px;
    }

    .premium-award.locked {

        background: #EEF0EB;

        border-color: #BEC9BD;
    }

    .premium-award.locked .award-svg {

        filter: grayscale(1);

        opacity: .60;
    }

    .premium-award.locked .award-rank,
    .premium-award.locked .award-xp {

        color: #7F9084;
    }

    .locked-text {

        color: #65786B;
    }


    /* MADALYON SÜZÜLME EFEKTİ */

    .unlocked .award-float {

        animation:
            awardFloat 4s ease-in-out infinite;
    }


    /* ALTIN PARILTILAR */

    .unlocked .award-sparkles {

        animation:
            awardShine 2.5s ease-in-out infinite;
    }


    /* GAIA GÖZ KIRPMA */

    .award-eyes {

        transform-box: fill-box;

        transform-origin: center;

        animation:
            awardBlink 5s infinite;
    }


    /* MADALYONUN ÜZERİNDE IŞIK GEÇİŞİ */

    .premium-award.unlocked::after {

        content: "";

        position: absolute;

        top: -30%;

        left: -100%;

        width: 45%;

        height: 150%;

        background: linear-gradient(
            90deg,
            transparent,
            #FFFFFF55,
            transparent
        );

        transform: rotate(25deg);

        animation:
            awardReflection 7s ease-in-out infinite;

        pointer-events: none;
    }


    @keyframes awardFloat {

        0%, 100% {

            transform: translateY(0);
        }

        50% {

            transform: translateY(-5px);
        }
    }

    @keyframes awardShine {

        0%, 100% {

            opacity: 1;
        }

        50% {

            opacity: .25;
        }
    }

    @keyframes awardBlink {

        0%, 44%, 48%, 100% {

            transform: scaleY(1);
        }

        46% {

            transform: scaleY(.08);
        }
    }

    @keyframes awardReflection {

        0%, 65% {

            left: -100%;
        }

        90%, 100% {

            left: 150%;
        }
    }


    /* MOBİL EKRANLAR */

    @media (max-width: 350px) {

        .premium-award {

            padding: 15px 10px;
        }

        .award-svg {

            height: 205px;
        }

        .award-name {

            font-size: 19px;
        }

        .award-description {

            font-size: 12px;
        }

        .award-xp {

            font-size: 22px;
        }
    }

    @media (prefers-reduced-motion: reduce) {

        *, *::before, *::after {

            animation: none !important;

            transition: none !important;
        }
    }

    </style>
    """

    # ======================================
    # ROZET KARTINI OLUŞTUR
    # ======================================

    card_html = f"""
    <!DOCTYPE html>

    <html lang="tr">

    <head>

        <meta charset="UTF-8">

        {css}

    </head>

    <body>

        <div
            class="premium-award {state_class}"
            style="
                --award-bg: {background};
                --award-metal: {metal};
            ">

            <div class="award-rank">

                {rank}

            </div>

            {svg}

            <div class="award-name">

                {html.escape(title)}

            </div>

            <div class="award-description">

                {html.escape(description)}

            </div>

            <div class="award-xp">

                {required_xp} XP

            </div>

            <div class="award-divider"></div>

            {status}

        </div>

    </body>

    </html>
    """

    components.html(
        card_html,
        height=510,
        scrolling=False
    )


# ==========================================
# 15. ÜST NAVİGASYON
# ==========================================

nav = st.columns(
    [2.0, 1, 1.35, 1.2, 1.1, 1.25],
    gap="small"
)

with nav[0]:

    st.markdown(
        '<div class="brand">'
        '◉ Allstar <span>Carbon AI</span>'
        '</div>',
        unsafe_allow_html=True
    )

for col, page in zip(nav[1:5], PAGES):

    with col:

        st.button(
            page,
            key="nav_" + page,
            type=(
                "primary"
                if S.page == page
                else "secondary"
            ),
            use_container_width=True,
            on_click=go_page,
            args=(page,)
        )

with nav[5]:

    st.caption(
        f"{game_level()} · {25 * len(S.done)} XP"
    )

st.divider()


# ==========================================
# 16. ANA SAYFA
# ==========================================

if S.page == PAGES[0]:

    left, right = st.columns(
        [1.15, 1],
        gap="large"
    )

    with left:

        typewriter_text(
            text=(
                "Günlük alışkanlıklarının gezegenimiz "
                "üzerindeki etkisini keşfet. "
                "Yapay zekâ ile karbon ayak izini öğren, "
                "çevreci seçimler yap ve daha yeşil "
                "bir geleceğin parçası ol."
            ),
            hero=True,
            animate=not S.hero_seen,
            height=360
        )

        S.hero_seen = True

        a, b = st.columns(2)

        with a:

            st.button(
                "Gezegenimi Keşfet",
                type="primary",
                use_container_width=True,
                on_click=go_page,
                args=(PAGES[1],)
            )

        with b:

            st.button(
                "Nasıl Çalışıyor?",
                use_container_width=True,
                on_click=lambda: S.update(
                    show_how=not S.show_how
                )
            )

    with right:

        planet()

      

    if S.show_how:

        typewriter_text(
            title="Teknoloji ile Daha Yeşil Bir Gelecek",
            text=(
                "Allstar Carbon AI, yapay zekâ ile "
                "sürdürülebilirliği bir araya getirerek "
                "günlük alışkanlıklarının çevre üzerindeki "
                "etkisini keşfetmeni sağlar. Karbon ayak "
                "izini öğren, farklı seçimlerin etkilerini "
                "karşılaştır ve daha sürdürülebilir bir "
                "gelecek için kendi yolculuğunu başlat."
            ),
            animate=not S.intro_seen,
            height=240
        )

        S.intro_seen = True

    heading(
        "01 / KEŞİF YOLCULUĞU",
        "Üç adımda kendi etkini keşfet.",
        "Küçük seçimler üzerine düşünmekle başla."
    )

    steps = [
        (
            "01",
            "Alışkanlıklarını paylaş.",
            "Ulaşım, beslenme, enerji ve günlük yaşam."
        ),
        (
            "02",
            "Yapay zekâ ile öğren.",
            "Günlük karbon ayak izi tahminini incele."
        ),
        (
            "03",
            "Geleceğini yeşert.",
            "EkoLab ile yaşam bahçeni şekillendir "
            "ve eko görevleri tamamla."
        )
    ]

    for col, (number, title, desc) in zip(
        st.columns(3),
        steps
    ):

        with col:

            st.markdown(
                f'<div class="step">'
                f'<b>{number}</b>'
                f'<h3>{html.escape(title)}</h3>'
                f'<p>{html.escape(desc)}</p>'
                '</div>',
                unsafe_allow_html=True
            )

    st.divider()

    a, b = st.columns(2)

    with a:

        st.subheader("Karbon ayak izi nedir?")

        st.write(
            "Günlük faaliyetlerimiz sonucunda ortaya çıkan "
            "sera gazı salımlarının toplam etkisini ifade "
            "eden bir göstergedir. Ulaşım, enerji, "
            "beslenme ve tüketim alışkanlıklarımız "
            "karbon ayak izimizi etkileyebilir."
        )

    with b:

        st.subheader("Yapay zekâ nasıl yardımcı olur?")

        st.write(
            "Allstar Carbon AI, makine öğrenmesi "
            "teknolojisiyle günlük yaşam alışkanlıklarını "
            "analiz eder. Farklı seçimlerin çevresel "
            "etkilerini karşılaştırmana ve daha bilinçli "
            "kararlar vermene yardımcı olur."
        )


# ==========================================
# 17. ALIŞKANLIKLARIM
# ==========================================

elif S.page == PAGES[1]:

    heading(
        "02 / ALIŞKANLIKLAR",
        "Bugün gezegenin için neler yaptın?",
        "Dört kısa adımda günlük yaşamını anlat."
    )

    labels = [
        "Günlük yaşam ve ulaşım",
        "Beslenme ve teknoloji",
        "Ev ve enerji",
        "Atık ve çevreci davranışlar"
    ]

    st.progress(
        (S.step + 1) / 4,
        text=(
            f"Adım {S.step + 1} / 4 · "
            f"{labels[S.step]}"
        )
    )

    with st.container(border=True):

        st.subheader(labels[S.step])

        if S.step == 0:

            widget(
                "day",
                st.radio,
                "Hangi gün?",
                options=[
                    "Hafta içi",
                    "Hafta sonu"
                ],
                horizontal=True
            )

            st.write("**Nasıl yolculuk yaptın?**")

            for col, label in zip(
                st.columns(5),
                TRANSPORT
            ):

                with col:

                    st.button(
                        label,
                        key="transport_" + label,
                        type=(
                            "primary"
                            if S.habits["transport"] == label
                            else "secondary"
                        ),
                        use_container_width=True,
                        on_click=lambda x=label: S.habits.update(
                            transport=x
                        )
                    )

            widget(
                "distance",
                st.slider,
                "Gidilen mesafe (km)",
                min_value=0.5,
                max_value=23.0,
                step=0.5
            )

        elif S.step == 1:

            st.write("**Nasıl besleniyorsun?**")

            for col, label in zip(
                st.columns(3),
                FOOD
            ):

                with col:

                    st.button(
                        label,
                        key="food_" + label,
                        type=(
                            "primary"
                            if S.habits["food"] == label
                            else "secondary"
                        ),
                        use_container_width=True,
                        on_click=lambda x=label: S.habits.update(
                            food=x
                        )
                    )

            widget(
                "screen",
                st.slider,
                "Ekran süresi (saat)",
                min_value=2.0,
                max_value=9.0,
                step=0.5
            )

        elif S.step == 2:

            widget(
                "electricity",
                st.slider,
                "Günlük elektrik tüketimi (kWh)",
                min_value=2.0,
                max_value=12.5,
                step=0.5,
                help=(
                    "Kilovat saat elektrik enerjisi birimidir. "
                    "Ailenden yardım alabilirsin."
                )
            )

            widget(
                "renewable",
                st.select_slider,
                "Yenilenebilir enerji oranı (%)",
                options=[0, 25, 50, 75, 100],
                help=(
                    "Güneş ve rüzgâr gibi yenilenebilir "
                    "kaynaklardan gelen enerji oranıdır."
                )
            )

        else:

            widget(
                "waste",
                st.slider,
                "Günlük atık miktarı (kg)",
                min_value=0.1,
                max_value=1.6,
                step=0.1,
                help=(
                    "Gün içinde ortaya çıkan "
                    "atıkların tahmini ağırlığı."
                )
            )

            widget(
                "eco",
                st.slider,
                "Çevreci davranış sayısı",
                min_value=0,
                max_value=5,
                step=1,
                help=(
                    "Su tasarrufu ve geri dönüşüm "
                    "gibi günlük davranışlar."
                )
            )

    a, b = st.columns(2)

    with a:

        st.button(
            "Geri",
            disabled=S.step == 0,
            on_click=lambda: S.update(
                step=S.step - 1
            ),
            use_container_width=True
        )

    with b:

        if S.step < 3:

            st.button(
                "Devam et",
                type="primary",
                on_click=lambda: S.update(
                    step=S.step + 1
                ),
                use_container_width=True
            )

        elif st.button(
            "Karbon Ayak İzimi Keşfet",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Yapay zekâ tahmini oluşturuluyor..."
                ):

                    user_values = values()

                    prediction = model_prediction(
                        user_values
                    )

                S.update(
                    user_values=user_values,
                    prediction=prediction,
                    lab_selected=set(),
                    page=PAGES[2]
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Model tahmini oluşturulamadı: {error}"
                )


# ==========================================
# 18. ETKİ ANALİZİM
# ==========================================

elif S.page == PAGES[2]:

    heading(
        "03 / ETKİ ANALİZİ",
        "Benim Çevresel Etkim",
        "Günlük seçimlerinin çevresel etkisini keşfet."
    )

    if "prediction" not in S:

        st.info(
            "Henüz bir tahmin oluşturmadın. "
            "Önce günlük alışkanlıklarını paylaş."
        )

        st.button(
            "Alışkanlıklarımı gir",
            type="primary",
            on_click=go_page,
            args=(PAGES[1],)
        )

    else:

        p = float(S.prediction)

        v = S.user_values

        level, message = get_level(p)

        state = planet_state(p)

        level_names = {
            "low": "Düşük",
            "medium": "Orta",
            "high": "Yüksek"
        }

        name = level_names[state]

        a, b = st.columns([1.1, 1])

        with a:

            result_html = (
                '<div class="result">'

                '<div style="letter-spacing:.1em;'
                'font-size:.8rem;">'
                'GÜNLÜK TAHMİNİ KARBON AYAK İZİ'
                '</div>'

                f'<div class="number">'
                f'{format_number(p)} '

                '<span style="font-size:1.6rem;">'
                'kg'
                '</span>'

                '</div>'

                f'<p>{html.escape(name)} etki · '
                f'{html.escape(str(message))}</p>'

                '</div>'
            )

            st.markdown(
                result_html,
                unsafe_allow_html=True
            )

            scale = [
                ("low", "#A6D96A", "Düşük"),
                ("medium", "#E6BC65", "Orta"),
                ("high", "#D8D5C8", "Yüksek")
            ]

            scale_html = (
                '<div style="display:flex;gap:5px;">'
            )

            for key, color, label in scale:

                border = (
                    "#102E25"
                    if state == key
                    else "transparent"
                )

                scale_html += (
                    '<div style="flex:1;padding:12px;'
                    'border-radius:8px;'
                    f'background:{color};'
                    'color:#102E25;'
                    f'border:2px solid {border};'
                    'text-align:center;">'
                    f'{label}</div>'
                )

            scale_html += "</div>"

            st.markdown(
                scale_html,
                unsafe_allow_html=True
            )

            x, y = st.columns(2)

            x.metric(
                "Çevreci davranış",
                v["eco_actions"]
            )

            y.metric(
                "Çevre puanı",
                f"{len(S.done) * 25} XP"
            )

        with b:

            planet(state)

       
        st.markdown(
            '<details class="eco-scenario-box">'

            '<summary>'
            'Seçimlerin Nasıl Fark Yaratıyor?'
            '</summary>'

            '<div class="eco-scenario-content">'

            '<p>Her gün yaptığımız seçimler doğada '
            'bir iz bırakır. Okula nasıl gittiğimiz, '
            'kullandığımız enerji, tükettiğimiz besinler '
            've günlük alışkanlıklarımız bu izin '
            'bir parçasıdır.</p>'

            '<div style="display:flex;gap:18px;'
            'align-items:flex-start;margin:24px 0;">'

            '<div class="roadmap-icon">'
            + svg_icon("leaf")
            + '</div>'

            '<div>'

            '<div class="roadmap-title">'
            'Keşfet, değiştir ve gözlemle!'
            '</div>'

            '<div class="roadmap-text">'
            'EkoLab ile farklı alışkanlıkları dene, '
            'karbon ayak izi tahminindeki değişimi keşfet '
            've yaşam bahçenin nasıl şekillendiğini izle.'
            '</div>'

            '</div></div>'

            '<div class="eco-scenario-message">'
            'Her büyük değişim küçük bir tohumla başlar. '
            'Geleceğin tohumları senin ellerinde!'
            '</div>'

            '<p style="font-size:12px;margin-top:18px;">'
            'Yaşam bahçen, model tahminlerindeki değişimin '
            'sembolik bir görselleştirmesidir.'
            '</p>'

            '</div></details>',

            unsafe_allow_html=True
        )


        st.divider()

        # EKO LAB VE YAŞAM BAHÇEM

        eco_lab(
            v=v,
            current_prediction=p
        )

        scenario_information()

        st.divider()

        st.subheader("Bugünkü seçimlerin")

        x, y, z = st.columns(3)

        x.metric(
            "Gidilen mesafe",
            f"{v['distance_km']:.1f} km"
        )

        y.metric(
            "Ekran süresi",
            f"{v['screen_time_hours']:.1f} saat"
        )

        z.metric(
            "Elektrik tüketimi",
            f"{v['electricity_kwh']:.1f} kWh"
        )

        st.button(
            "Eko görevleri keşfet",
            key="analysis_tasks",
            type="primary",
            on_click=go_page,
            args=(PAGES[3],)
        )


# ==========================================
# 19. EKO GÖREVLER
# ==========================================

elif S.page == PAGES[3]:

    heading(
        "04 / EKO GÖREVLER",
        "Küçük Görevler, Büyük Değişimler",
        "Gezegenimiz için küçük bir adım at, "
        "çevreci alışkanlıklar kazan ve kendi "
        "başarı yolculuğunu oluştur."
    )

    reward = S.pop("last_task", None)

    if not isinstance(reward, dict):

        reward = None

    xp_panel(
        completed=len(S.done),
        reward=reward
    )

    st.subheader("Bugünün görevleri")

    for index, (
        title,
        desc,
        task_icon
    ) in enumerate(TASKS):

        completed = index in S.done

        with st.container(border=True):

            a, b, c = st.columns(
                [0.6, 3, 1.4]
            )

            with a:

                st.markdown(
                    icon(task_icon),
                    unsafe_allow_html=True
                )

            with b:

                if completed:

                    st.markdown(
                        '<div style="color:#248A60;'
                        'font-weight:750;">'
                        f'✓ {html.escape(title)}'
                        '</div>',
                        unsafe_allow_html=True
                    )

                    st.caption(
                        "Görev tamamlandı · 25 XP kazanıldı"
                    )

                else:

                    st.markdown(f"**{title}**")

                    st.caption(desc + " · +25 XP")

            with c:

                st.button(
                    (
                        "Tamamlandı ✓"
                        if completed
                        else "Tamamla · +25 XP"
                    ),
                    key=f"task_{index}",
                    disabled=completed,
                    type=(
                        "secondary"
                        if completed
                        else "primary"
                    ),
                    use_container_width=True,
                    on_click=complete_task,
                    args=(index,)
                )

    st.divider()

    heading(
        "ECOQUEST / BAŞARI KOLEKSİYONU",
        "Doğanın sana armağanları.",
        "Her rozet, yeşil yolculuğunda attığın "
        "özel bir adımı temsil eder."
    )

    badges = [
        (
            "İlk Filiz",
            1,
            "#C99165",
            "walk"
        ),
        (
            "Doğa Dostu",
            3,
            "#C6D4D2",
            "recycle"
        ),
        (
            "Eko Kahraman",
            5,
            "#E6BC65",
            "light"
        )
    ]

    for col, badge in zip(
        st.columns(3),
        badges
    ):

        with col:

            badge_card(*badge)

    if len(S.done) == len(TASKS):

        st.markdown(
            '<div style="background:#E5EFDA;'
            'border:1px solid #A6D96A;'
            'border-radius:20px;padding:24px;'
            'margin-top:20px;text-align:center;">'

            '<h2 style="color:#102E25;margin:0 0 10px;">'
            'Gezegenin yeni kahramanı sensin!'
            '</h2>'

            '<p style="color:#248A60;font-weight:700;">'
            '125 XP · Tüm rozetler kazanıldı'
            '</p>'

            '<p>Küçük seçimlerinle büyük bir '
            'değişimin parçası oldun.</p>'

            '</div>',
            unsafe_allow_html=True
        )


# ==========================================
# 20. ALT BİLGİ
# ==========================================

st.divider()

st.markdown(
    '<div class="footer">'
    'ALLSTAR CARBON AI'
    '&nbsp; / &nbsp;'
    'Yapay zekâ destekli çevre eğitimi'
    '&nbsp; · &nbsp;'
    'Küçük seçimler, ortak gelecek.'
    '</div>',
    unsafe_allow_html=True
)
