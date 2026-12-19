import copy
import json
import math
import time
import pandas as pd
import pydeck as pdk
import streamlit as st
import streamlit.components.v1 as components

from road_network.graph import Graph
from road_network.sorting import selection_sort, insertion_sort
from emergency_management.ambulance import Ambulance
from emergency_management.incident import Incident
from emergency_management.dispatch import Dispatcher
from connectivity.traversal import bfs, dfs
from connectivity.components import connected_components, find_unreachable_areas
from connectivity.radio_network import RadioNetwork
from connectivity.symbol_table import SymbolTable


# ==============================================================================
# 1. PAGE CONFIG & CSS
# ==============================================================================
st.set_page_config(
    page_title="Benha Emergency Command Center",
    page_icon="🚑",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    #MainMenu, footer {visibility: hidden;}
    .stApp {
        background: radial-gradient(1200px 600px at 80% -10%, #10213f 0%, #0a0f1c 55%, #070b14 100%);
    }
    .block-container {padding-top: 2.4rem; padding-bottom: 2rem; max-width: 1480px;}

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b132b 0%, #0a0f1c 100%);
        border-right: 1px solid #1e293b;
    }

    /* Hero */
    .hero-banner {
        position: relative; overflow: hidden;
        background: linear-gradient(135deg, #0b132b 0%, #1c2541 55%, #0f4c81 100%);
        padding: 1.3rem 1.6rem; border-radius: 16px;
        border: 1px solid rgba(56,189,248,.25); border-left: 6px solid #ef4444;
        box-shadow: 0 10px 30px rgba(0,0,0,.35); margin-bottom: 1.1rem;
        display: flex; justify-content: space-between; align-items: center;
        flex-wrap: wrap; gap: 12px;
    }
    .hero-title {margin: 0; font-size: 1.7rem; font-weight: 800; color: #f8fafc;}
    .hero-sub {margin: .35rem 0 0 0; color: #94a3b8; font-size: .88rem;}
    .live-pill {
        background: rgba(239,68,68,.16); border: 1px solid #ef4444; color: #fca5a5;
        padding: 6px 14px; border-radius: 999px; font-size: .8rem; font-weight: 700;
        letter-spacing: .6px; animation: pulse 1.8s infinite;
    }
    @keyframes pulse {
        0% {box-shadow: 0 0 0 0 rgba(239,68,68,.55);}
        70% {box-shadow: 0 0 0 10px rgba(239,68,68,0);}
        100% {box-shadow: 0 0 0 0 rgba(239,68,68,0);}
    }

    /* KPI */
    .kpi-card {
        background: linear-gradient(180deg, #111827 0%, #0f172a 100%);
        border: 1px solid #1e293b; border-radius: 14px; padding: .95rem 1.1rem;
        box-shadow: 0 4px 14px rgba(0,0,0,.25); min-height: 122px;
        transition: transform .15s ease, border-color .15s ease;
    }
    .kpi-card:hover {border-color: #38bdf8; transform: translateY(-2px);}
    .kpi-label {color: #94a3b8; font-size: .76rem; font-weight: 700; text-transform: uppercase; letter-spacing: .5px; margin-bottom: .25rem;}
    .kpi-value {color: #f8fafc; font-size: 1.75rem; font-weight: 800; line-height: 1.15;}
    .kpi-sub {margin-top: .35rem; font-size: .78rem; font-weight: 600;}

    /* Dispatch card */
    .dispatch-card {
        background: linear-gradient(90deg, rgba(6,182,212,.16) 0%, rgba(15,23,42,.95) 100%);
        border: 1px solid #06b6d4; border-left: 5px solid #06b6d4; border-radius: 12px;
        padding: .9rem 1.1rem; margin-top: .7rem; color: #e2e8f0;
    }
    .route-step {
        display: inline-block; background: #0f172a; border: 1px solid #38bdf8; color: #38bdf8;
        padding: 2px 9px; border-radius: 6px; font-size: .82rem; font-weight: 700; margin: 2px 0;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px; background: #0f172a; padding: 6px; border-radius: 12px; border: 1px solid #1e293b;
    }
    .stTabs [data-baseweb="tab"] {border-radius: 8px; padding: 8px 16px; font-weight: 600;}
    .stTabs [aria-selected="true"] {background: #1e293b; color: #38bdf8;}

    /* Buttons / widgets */
    .stButton > button {
        border-radius: 10px; font-weight: 700; border: 1px solid #334155; transition: all .15s ease;
    }
    .stButton > button:hover {border-color: #38bdf8; transform: translateY(-1px);}
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #dc2626, #ef4444); border: none; color: #fff;
        box-shadow: 0 4px 16px rgba(239,68,68,.35);
    }
    [data-testid="stExpander"] {border: 1px solid #1e293b; border-radius: 14px; background: #0f172a;}
    [data-testid="stForm"] {border: 1px solid #1e293b; border-radius: 12px; background: #0b1220;}
    [data-testid="stDataFrame"] {border: 1px solid #1e293b; border-radius: 12px; overflow: hidden;}
    [data-testid="stDeckGlJsonChart"], .stDeckGlChart {
        border: 1px solid #1e293b; border-radius: 16px; overflow: hidden;
        box-shadow: 0 10px 28px rgba(0,0,0,.4);
    }
    h2, h3 {letter-spacing: .2px;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# 2. DATA
# ==============================================================================
BENHA_LANDMARKS = {
    "Benha University Hospital": {"lat": 30.4662, "lon": 31.1842, "type": "Hospital HQ", "ar": "مستشفى بنها الجامعي"},
    "Benha Teaching Hospital":   {"lat": 30.4614, "lon": 31.1794, "type": "Hospital",    "ar": "مستشفى بنها التعليمي"},
    "Faculty of Engineering":    {"lat": 30.4720, "lon": 31.1868, "type": "University",  "ar": "كلية الهندسة ببنها"},
    "Benha Train Station":       {"lat": 30.4556, "lon": 31.1825, "type": "Transit Hub", "ar": "محطة قطار بنها"},
    "Nile Corniche & Bridge":    {"lat": 30.4686, "lon": 31.1734, "type": "Bridge",      "ar": "كورنيش النيل وكوبري بنها"},
    "El-Vilal District":         {"lat": 30.4732, "lon": 31.1782, "type": "Residential", "ar": "حي الفلل"},
    "Kafr El-Gazzar":            {"lat": 30.4632, "lon": 31.1658, "type": "West Bank",   "ar": "كفر الجزار (غرب النيل)"},
    "Banha El-Gedida":           {"lat": 30.4518, "lon": 31.1922, "type": "Residential", "ar": "بنها الجديدة"},
    "Athribis Industrial Zone":  {"lat": 30.4592, "lon": 31.1956, "type": "Industrial",  "ar": "أتريب والمنطقة الصناعية"},
}

INITIAL_ROADS = [
    ("Benha University Hospital", "Faculty of Engineering", 2.1),
    ("Faculty of Engineering", "Benha University Hospital", 2.1),
    ("Benha University Hospital", "El-Vilal District", 1.8),
    ("El-Vilal District", "Benha University Hospital", 1.8),
    ("El-Vilal District", "Nile Corniche & Bridge", 1.5),
    ("Nile Corniche & Bridge", "El-Vilal District", 1.5),
    ("Nile Corniche & Bridge", "Kafr El-Gazzar", 2.4),
    ("Kafr El-Gazzar", "Nile Corniche & Bridge", 2.4),
    ("Benha University Hospital", "Benha Teaching Hospital", 1.4),
    ("Benha Teaching Hospital", "Benha University Hospital", 1.4),
    ("Benha Teaching Hospital", "Nile Corniche & Bridge", 2.0),
    ("Nile Corniche & Bridge", "Benha Teaching Hospital", 2.0),
    ("Benha Teaching Hospital", "Benha Train Station", 1.6),
    ("Benha Train Station", "Benha Teaching Hospital", 1.6),
    ("Benha Train Station", "Banha El-Gedida", 2.8),
    ("Banha El-Gedida", "Benha Train Station", 2.8),
    ("Banha El-Gedida", "Athribis Industrial Zone", 2.2),
    ("Athribis Industrial Zone", "Banha El-Gedida", 2.2),
    ("Benha University Hospital", "Athribis Industrial Zone", 3.5),
    ("Athribis Industrial Zone", "Benha University Hospital", 3.5),
]


def initialize_system(force_reset=False):
    if "initialized" in st.session_state and not force_reset:
        return

    graph = Graph()
    coords = {}
    for name, info in BENHA_LANDMARKS.items():
        graph.add_vertex(name)
        coords[name] = (info["lat"], info["lon"])

    for src, dst, w in INITIAL_ROADS:
        graph.add_edge(src, dst, w)

    dispatcher = Dispatcher(graph)

    for amb in [
        Ambulance("AMB-101", "Benha University Hospital"),
        Ambulance("AMB-102", "Benha Teaching Hospital"),
        Ambulance("AMB-103", "Banha El-Gedida"),
    ]:
        dispatcher.register_ambulance(amb)

    incident_ids = []
    for inc in [
        Incident("INC-01", "Benha Train Station", 3),
        Incident("INC-02", "Athribis Industrial Zone", 5),
        Incident("INC-03", "El-Vilal District", 2),
    ]:
        dispatcher.report_incident(inc)
        incident_ids.append(inc.incident_id)

    radio = RadioNetwork()
    for station in BENHA_LANDMARKS.keys():
        radio.add_station(station)

    for u, v, cost in [
        ("Benha University Hospital", "Benha Teaching Hospital", 14),
        ("Benha University Hospital", "Faculty of Engineering", 18),
        ("Benha University Hospital", "El-Vilal District", 15),
        ("El-Vilal District", "Nile Corniche & Bridge", 12),
        ("Nile Corniche & Bridge", "Kafr El-Gazzar", 22),
        ("Benha Teaching Hospital", "Benha Train Station", 16),
        ("Benha Train Station", "Banha El-Gedida", 25),
        ("Banha El-Gedida", "Athribis Industrial Zone", 20),
        ("Benha University Hospital", "Athribis Industrial Zone", 34),
        ("Faculty of Engineering", "El-Vilal District", 13),
    ]:
        radio.add_connection(u, v, cost)

    sym_table = SymbolTable()
    for name, info in BENHA_LANDMARKS.items():
        sym_table.put(name, f"{info['ar']} | Zone Type: {info['type']} | VHF Ch-123")

    st.session_state.graph = graph
    st.session_state.coords = coords
    st.session_state.dispatcher = dispatcher
    st.session_state.incident_ids = incident_ids
    st.session_state.radio = radio
    st.session_state.sym_table = sym_table
    st.session_state.last_dispatch = None
    st.session_state.active_routes = {}
    st.session_state.route_meta = {}
    st.session_state.return_routes = {}
    st.session_state.active_mst = radio.design_network("Benha University Hospital")
    st.session_state.initialized = True


initialize_system()
if "active_routes" not in st.session_state:
    st.session_state.active_routes = {}
if "route_meta" not in st.session_state:
    st.session_state.route_meta = {}
if "return_routes" not in st.session_state:
    st.session_state.return_routes = {}

graph: Graph = st.session_state.graph
dispatcher: Dispatcher = st.session_state.dispatcher
radio: RadioNetwork = st.session_state.radio
sym_table: SymbolTable = st.session_state.sym_table
coords: dict = st.session_state.coords


# ==============================================================================
# 3. HELPERS
# ==============================================================================
def get_priority_queue_snapshot():
    temp_q = copy.deepcopy(dispatcher.incident_queue)
    ordered = []
    while not temp_q.is_empty():
        inc = temp_q.get_next_incident()
        if inc.status == "Pending":
            ordered.append(inc)
    return ordered


def get_all_incidents():
    return [
        dispatcher.incidents.get(i)
        for i in st.session_state.incident_ids
        if dispatcher.incidents.get(i) is not None
    ]


def get_all_ambulances():
    return [
        dispatcher.ambulances.get(i)
        for i in dispatcher.ambulance_ids
        if dispatcher.ambulances.get(i) is not None
    ]


def offset_directed_segment(lat1, lon1, lat2, lon2, offset_deg=0.00018):
    dlat, dlon = lat2 - lat1, lon2 - lon1
    length = math.hypot(dlat, dlon)
    if length == 0:
        return lat1, lon1, lat2, lon2
    perp_lat = (-dlon / length) * offset_deg
    perp_lon = (dlat / length) * offset_deg
    return lat1 + perp_lat, lon1 + perp_lon, lat2 + perp_lat, lon2 + perp_lon


def collect_highlight_pairs(highlight_path=None):
    """All directed edges of every active dispatch route (multiple ambulances at once)."""
    paths = list(st.session_state.active_routes.values())
    if highlight_path:
        paths.append(highlight_path)
    pairs = set()
    for p in paths:
        for i in range(len(p) - 1):
            pairs.add((p[i], p[i + 1]))
    return pairs


LABEL_POS = {  # (anchor, pixel offset) so landmark names never collide
    "Benha University Hospital": ("start", [14, -2]),
    "Benha Teaching Hospital": ("end", [-14, 0]),
    "Faculty of Engineering": ("start", [14, -8]),
    "Benha Train Station": ("end", [-14, 6]),
    "Nile Corniche & Bridge": ("end", [-12, -10]),
    "El-Vilal District": ("middle", [0, -18]),
    "Kafr El-Gazzar": ("middle", [0, -18]),
    "Banha El-Gedida": ("end", [-14, 4]),
    "Athribis Industrial Zone": ("start", [14, 0]),
}


def dot_layer(df, fill, px, line=None, pickable=False):
    """Circle with a fixed pixel size (works on every deck.gl version)."""
    kw = dict(
        data=df,
        get_position="[lon, lat]",
        get_fill_color=fill,
        get_radius=30,
        radius_min_pixels=px,
        radius_max_pixels=px,
        filled=True,
        pickable=pickable,
    )
    if line is not None:
        kw.update(
            stroked=True,
            get_line_color=line,
            get_line_width=1,
            line_width_min_pixels=2,
            line_width_max_pixels=2,
        )
    return pdk.Layer("ScatterplotLayer", **kw)


def text_layer(df, text, color, size, offset, anchor="'middle'", background=False, bg=None):
    kw = dict(
        data=df,
        get_position="[lon, lat]",
        get_text=text,
        get_size=size,
        get_color=color,
        get_pixel_offset=offset,
        get_text_anchor=anchor,
        get_alignment_baseline="'center'",
        font_weight=700,
        font_settings={"sdf": True},
        outline_width=2,
        outline_color=[0, 0, 0, 230],
    )
    if background:
        kw.update(background=True, get_background_color=bg or [15, 23, 42, 215], background_padding=[4, 2])
    return pdk.Layer("TextLayer", **kw)


def line_layer(df, color, width, min_px, max_px, pickable=False):
    return pdk.Layer(
        "LineLayer",
        data=df,
        get_source_position="[from_lon, from_lat]",
        get_target_position="[to_lon, to_lat]",
        get_color=color,
        get_width=width,
        width_min_pixels=min_px,
        width_max_pixels=max_px,
        pickable=pickable,
    )


def show_map(deck, height=540):
    try:
        st.pydeck_chart(deck, use_container_width=True, height=height)
    except TypeError:
        st.pydeck_chart(deck, use_container_width=True)


def build_benha_pydeck_map(
    highlight_path=None,
    mst_edges=None,
    map_theme="Dark Tactical",
    is_3d=False,
    show_distances=True,
    street_labels=True,
):
    highlight_pairs = collect_highlight_pairs(highlight_path)

    is_dark = map_theme == "Dark Tactical"
    base = "dark-matter" if is_dark else "positron"
    basemap_url = (
        f"https://basemaps.cartocdn.com/gl/{base}-gl-style/style.json"
        if street_labels
        else f"https://basemaps.cartocdn.com/gl/{base}-nolabels-gl-style/style.json"
    )

    layers = []
    road_rows, glow_rows, edge_label_rows = [], [], []
    edge_map = {(v.vertex_id, e.destination): e for v in graph.vertices for e in v.edges}
    seen_labels = set()

    for v in graph.vertices:
        if v.vertex_id not in coords:
            continue
        raw_lat1, raw_lon1 = coords[v.vertex_id]
        for edge in v.edges:
            if edge.destination not in coords:
                continue
            raw_lat2, raw_lon2 = coords[edge.destination]
            lat1, lon1, lat2, lon2 = offset_directed_segment(raw_lat1, raw_lon1, raw_lat2, raw_lon2)

            if (v.vertex_id, edge.destination) in highlight_pairs:
                color, w, status_txt = [0, 245, 255, 255], 3.5, "ACTIVE DIJKSTRA ROUTE"
                glow_rows.append({"from_lon": lon1, "from_lat": lat1, "to_lon": lon2, "to_lat": lat2})
            elif edge.is_open:
                color = [16, 185, 129, 230] if is_dark else [5, 150, 105, 240]
                w, status_txt = 1.2, "Open"
            else:
                color, w, status_txt = [239, 68, 68, 245], 2, "CLOSED"

            road_rows.append(
                {
                    "from_lon": lon1, "from_lat": lat1, "to_lon": lon2, "to_lat": lat2,
                    "color": color, "width": w,
                    "tooltip": f"🛣️ {v.vertex_id} → {edge.destination} | {edge.weight} km | {status_txt}",
                }
            )

            if show_distances:
                rev = edge_map.get((edge.destination, v.vertex_id))
                same = rev is not None and rev.weight == edge.weight and rev.is_open == edge.is_open
                key = frozenset((v.vertex_id, edge.destination))
                if same and key in seen_labels:
                    continue
                seen_labels.add(key)
                if same:  # two-way road with identical state -> ONE label on the centre line
                    mlat, mlon = (raw_lat1 + raw_lat2) / 2.0, (raw_lon1 + raw_lon2) / 2.0
                else:  # one-way / different state -> label on its own lane
                    mlat, mlon = (lat1 + lat2) / 2.0, (lon1 + lon2) / 2.0
                closed = not edge.is_open
                edge_label_rows.append(
                    {
                        "lon": mlon, "lat": mlat,
                        "label": ("X " if closed else "") + f"{edge.weight} km",
                        "color": [248, 113, 113, 255] if closed
                        else ([226, 232, 240, 255] if is_dark else [30, 41, 59, 255]),
                    }
                )

    if glow_rows:
        layers.append(line_layer(pd.DataFrame(glow_rows), [6, 182, 212, 95], 40, 12, 14))
    if road_rows:
        layers.append(line_layer(pd.DataFrame(road_rows), "color", "width * 2", 2, 9, pickable=True))
    if edge_label_rows:
        layers.append(
            text_layer(pd.DataFrame(edge_label_rows), "label", "color", 11, [0, 0], background=True,
                       bg=[15, 23, 42, 215] if is_dark else [255, 255, 255, 230])
        )

    # Radio MST backbone
    if mst_edges:
        mst_rows = []
        for u, v, cost in mst_edges:
            if u in coords and v in coords:
                lat1, lon1 = coords[u]
                lat2, lon2 = coords[v]
                mst_rows.append(
                    {
                        "from_lon": lon1, "from_lat": lat1, "to_lon": lon2, "to_lat": lat2,
                        "tooltip": f"📡 Radio MST Link: {u} ↔ {v} | Cost: {cost}",
                    }
                )
        if mst_rows:
            layers.append(line_layer(pd.DataFrame(mst_rows), [168, 85, 247, 245], 40, 4, 5, pickable=True))

    # Landmarks
    node_rows = []
    for v in graph.vertices:
        if v.vertex_id in coords:
            lat, lon = coords[v.vertex_id]
            meta = BENHA_LANDMARKS.get(v.vertex_id, {})
            l_type = meta.get("type", "Location")
            is_hosp = "Hospital" in l_type
            node_rows.append(
                {
                    "lon": lon, "lat": lat, "name": v.vertex_id,
                    "anchor": LABEL_POS.get(v.vertex_id, ("middle", [0, -18]))[0],
                    "off": LABEL_POS.get(v.vertex_id, ("middle", [0, -18]))[1],
                    "fill": [244, 63, 94, 255] if is_hosp else [248, 250, 252, 255],
                    "line": [255, 255, 255, 255] if is_hosp else [15, 23, 42, 255],
                    "tooltip": f"📍 {v.vertex_id} ({meta.get('ar', '')}) — {l_type}",
                }
            )
    if node_rows:
        df_nodes = pd.DataFrame(node_rows)
        layers.append(dot_layer(df_nodes, "fill", 7, line="line", pickable=True))
        layers.append(
            text_layer(df_nodes, "name", [248, 250, 252, 255] if is_dark else [15, 23, 42, 255], 13, "off",
                       anchor="anchor")
        )

    # Ambulances
    amb_rows = []
    amb_slots = {}
    for amb in get_all_ambulances():
        if amb.location in coords:
            lat, lon = coords[amb.location]
            slot = amb_slots.get(amb.location, 0)
            amb_slots[amb.location] = slot + 1
            avail = amb.status == "Available"
            amb_rows.append(
                {
                    "lon": lon + slot * 0.0006,
                    "lat": lat + 0.00045,
                    "label": amb.ambulance_id,
                    "color": [59, 130, 246, 255] if avail else [245, 158, 11, 255],
                    "halo": [59, 130, 246, 85] if avail else [245, 158, 11, 85],
                    "text_color": [96, 165, 250, 255] if avail else [251, 191, 36, 255],
                    "tooltip": f"🚑 {amb.ambulance_id} | Status: {amb.status} | At: {amb.location}",
                }
            )
    if amb_rows:
        df_amb = pd.DataFrame(amb_rows)
        layers.append(dot_layer(df_amb, "halo", 16))
        layers.append(dot_layer(df_amb, "color", 8, line=[255, 255, 255, 255], pickable=True))
        layers.append(text_layer(df_amb, "label", "text_color" if is_dark else [15, 23, 42, 255], 12, [0, 20]))

    # Incidents (Pending / Assigned / Resolved; Cancelled are hidden)
    status_style = {
        "Pending": ([239, 68, 68, 255], [239, 68, 68, 95], [252, 165, 165, 255]),
        "Assigned": ([249, 115, 22, 255], [249, 115, 22, 95], [253, 186, 116, 255]),
        "Resolved": ([34, 197, 94, 255], [34, 197, 94, 70], [134, 239, 172, 255]),
    }
    inc_rows = []
    inc_slots = {}
    for inc in get_all_incidents():
        if inc.status in status_style and inc.location in coords:
            lat, lon = coords[inc.location]
            slot = inc_slots.get(inc.location, 0)
            inc_slots[inc.location] = slot + 1
            c, h, t = status_style[inc.status]
            tag = " DONE" if inc.status == "Resolved" else f" [S{inc.severity}]"
            inc_rows.append(
                {
                    "lon": lon - 0.00045 - slot * 0.0004,
                    "lat": lat - 0.00045,
                    "label": f"{inc.incident_id}{tag}",
                    "color": c, "halo": h, "text_color": t,
                    "tooltip": f"🚨 {inc.incident_id} | Severity: {inc.severity}/5 | Status: {inc.status} | At: {inc.location}",
                }
            )
    if inc_rows:
        df_inc = pd.DataFrame(inc_rows)
        layers.append(dot_layer(df_inc, "halo", 19))
        layers.append(dot_layer(df_inc, "color", 9, line=[255, 255, 255, 255], pickable=True))
        layers.append(text_layer(df_inc, "label", "text_color", 12, [0, 22]))

    return pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(
            latitude=30.4638, longitude=31.1812, zoom=13.3, pitch=45 if is_3d else 0, bearing=-12 if is_3d else 0
        ),
        tooltip={
            "html": "<b>{tooltip}</b>",
            "style": {"backgroundColor": "#0f172a", "color": "#e2e8f0", "fontSize": "12px",
                      "border": "1px solid #38bdf8", "borderRadius": "8px"},
        },
        map_style=basemap_url,
    )


def build_graphviz_diagram(highlight_path=None):
    highlight_pairs = collect_highlight_pairs(highlight_path)

    amb_locations = {a.location for a in get_all_ambulances() if a.status == "Available"}
    inc_locations = {i.location for i in get_all_incidents() if i.status == "Pending"}

    lines = [
        "digraph BenhaRoadNetwork {",
        "  rankdir=LR;",
        '  bgcolor="transparent";',
        '  node [shape=box, style="rounded,filled", fontname="Arial", fontsize=10, color="#38bdf8", fontcolor="white"];',
        '  edge [fontname="Arial", fontsize=9];',
    ]
    for v in graph.vertices:
        vid = v.vertex_id
        if vid in inc_locations and vid in amb_locations:
            fill = "#7c3aed"
        elif vid in inc_locations:
            fill = "#dc2626"
        elif vid in amb_locations:
            fill = "#2563eb"
        else:
            fill = "#1e293b"
        lines.append(f'  "{vid}" [fillcolor="{fill}"];')

    for v in graph.vertices:
        for e in v.edges:
            if (v.vertex_id, e.destination) in highlight_pairs:
                color, pw, style = "#06b6d4", "3.0", "solid"
            elif e.is_open:
                color, pw, style = "#10b981", "1.4", "solid"
            else:
                color, pw, style = "#ef4444", "1.4", "dashed"
            lines.append(
                f'  "{v.vertex_id}" -> "{e.destination}" [label="{e.weight} km", color="{color}", '
                f'fontcolor="{color}", penwidth={pw}, style={style}];'
            )
    lines.append("}")
    return "\n".join(lines)


# ==============================================================================
# 3b. LIVE AMBULANCE TRACKER (animated Leaflet map, runs smoothly in the browser)
# ==============================================================================
TRACKER_HTML = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<style>
html,body{margin:0;height:100%;background:#0a0f1c;font-family:'Segoe UI',Inter,Arial,sans-serif;color:#e2e8f0}
#wrap{display:flex;flex-direction:column;height:100%;gap:10px}
#mapbox{position:relative;flex:1;min-height:340px;border-radius:16px;overflow:hidden;border:1px solid #1e293b;box-shadow:0 10px 28px rgba(0,0,0,.4)}
#map.inv .leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) brightness(.92) contrast(.9)}
#map{position:absolute;top:0;left:0;right:0;bottom:0;background:#0f172a}
#banner{position:absolute;top:10px;left:10px;right:10px;z-index:1000;display:none;align-items:center;gap:14px;
 background:linear-gradient(90deg,#0f6b4c,#0a5a40);border-radius:14px;padding:10px 16px;box-shadow:0 8px 20px rgba(0,0,0,.45)}
#bigNum{font-size:26px;font-weight:800;min-width:92px;color:#fff}
#bMain{font-size:16px;font-weight:700;color:#fff}
#bSub{font-size:12.5px;color:#a7f3d0;margin-top:2px}
#tools{position:absolute;right:10px;bottom:10px;z-index:1000;display:flex;flex-direction:column;gap:6px}
#tools button{background:#fff;color:#0f172a;border:none;border-radius:999px;padding:8px 14px;font-weight:700;font-size:13px;cursor:pointer;box-shadow:0 3px 10px rgba(0,0,0,.35)}
#tools button.on{background:#0ea5e9;color:#fff}
#panel{background:linear-gradient(180deg,#111827,#0f172a);border:1px solid #1e293b;border-radius:16px;padding:12px 16px}
#etaRow{display:flex;align-items:baseline;gap:12px}
#eta{font-size:28px;font-weight:800;color:#34d399}
#kmLeft{font-size:15px;color:#94a3b8;font-weight:600}
#sub{font-size:12.5px;color:#94a3b8;margin:2px 0 8px 0}
#bar{height:8px;border-radius:99px;background:#1e293b;overflow:hidden}
#fill{height:100%;width:0;background:linear-gradient(90deg,#0ea5e9,#22c55e);transition:width .15s linear}
#ctrls{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
#ctrls button,#chips button{background:#0b1220;color:#e2e8f0;border:1px solid #334155;border-radius:999px;padding:7px 16px;font-weight:700;font-size:13px;cursor:pointer}
#ctrls button.on,#chips button.on{background:#e2e8f0;color:#0f172a}
#chips{display:flex;gap:8px;margin-top:8px;flex-wrap:wrap}
.lbl{background:rgba(15,23,42,.82)!important;color:#f8fafc!important;border:1px solid rgba(148,163,184,.35)!important;
 border-radius:7px!important;font-weight:700;font-size:11.5px;padding:2px 7px!important;box-shadow:none!important}
.lbl:before{display:none!important}
.kml{position:absolute;transform:translate(-50%,-50%);white-space:nowrap;font-size:10.5px;font-weight:700;padding:1px 6px;
 border-radius:6px;background:rgba(15,23,42,.88);color:#e2e8f0}
.kml.closed{color:#fca5a5;border:1px solid #ef4444}
.amb{position:relative;width:64px;height:36px;transform-origin:center center}
.halo{position:absolute;left:8px;top:-6px;width:48px;height:48px;border-radius:50%;opacity:.3;animation:pu 1.3s ease-out infinite}
.amb svg{position:absolute;left:0;top:0;filter:drop-shadow(0 3px 4px rgba(0,0,0,.55))}
.sa{animation:sa .45s steps(1) infinite}.sb{animation:sb .45s steps(1) infinite}
@keyframes sa{0%{fill:#ef4444}50%{fill:#3b82f6}}
@keyframes sb{0%{fill:#3b82f6}50%{fill:#ef4444}}
@keyframes pu{0%{transform:scale(.7);opacity:.45}100%{transform:scale(1.5);opacity:0}}
.inc{position:relative;width:26px;height:26px}
.inc .dot{position:absolute;left:5px;top:5px;width:16px;height:16px;border-radius:50%;background:var(--c);border:2px solid #fff;box-sizing:border-box}
.inc .ring{position:absolute;left:0;top:0;width:26px;height:26px;border-radius:50%;background:var(--c);opacity:.35}
.inc.pulse .ring{animation:pu 1.4s ease-out infinite}
</style></head><body>
<div id="wrap">
 <div id="mapbox">
  <div id="map"></div>
  <div id="banner"><div id="bigNum">--</div><div><div id="bMain"></div><div id="bSub"></div></div></div>
  <div id="tools"><button id="follow">Follow car</button><button id="overview">Overview</button></div>
 </div>
 <div id="panel">
  <div id="etaRow"><span id="eta">Idle</span><span id="kmLeft"></span></div>
  <div id="sub"></div>
  <div id="bar"><div id="fill"></div></div>
  <div id="ctrls">
   <button id="bp">Pause</button>
   <button class="sp on" data-s="1">1x</button><button class="sp" data-s="2">2x</button><button class="sp" data-s="3">3x</button>
   <button id="replay">Replay</button>
  </div>
  <div id="chips"></div>
 </div>
</div>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);

const map = L.map('map', {zoomControl:false, attributionControl:false});
L.control.zoom({position:'bottomleft'}).addTo(map);
let baseLayer = L.tileLayer(D.tiles.base, {maxNativeZoom:16, maxZoom:19}).addTo(map);
let refLayer = D.tiles.ref ? L.tileLayer(D.tiles.ref, {maxNativeZoom:16, maxZoom:19}).addTo(map) : null;
let tileErrors = 0;
baseLayer.on('tileerror', () => {
  tileErrors++;
  if (tileErrors === 6) {  // fallback to OpenStreetMap if the primary tiles are blocked
    map.removeLayer(baseLayer);
    if (refLayer) map.removeLayer(refLayer);
    baseLayer = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {maxZoom:19}).addTo(map);
    baseLayer.bringToBack();
    if (D.tiles.dark) $('map').classList.add('inv');
  }
});
map.fitBounds(D.bounds, {padding:[70,70]});

// roads
D.roads.forEach(r => {
  L.polyline(r.p, {color:r.c, weight:r.w, opacity:.85, dashArray:r.dash ? '6 6' : null})
    .bindTooltip(r.tip, {sticky:true}).addTo(map);
});
D.labels.forEach(l => {
  L.marker([l.lat, l.lon], {
    icon: L.divIcon({className:'', html:'<div class="kml' + (l.closed ? ' closed' : '') + '">' + l.t + '</div>', iconSize:[0,0]}),
    interactive:false
  }).addTo(map);
});

// landmarks
D.nodes.forEach(n => {
  L.circleMarker([n.lat, n.lon], {radius:7, weight:2, color:n.hosp ? '#ffffff' : '#0f172a',
    fillColor:n.hosp ? '#f43f5e' : '#f8fafc', fillOpacity:1})
    .bindTooltip(n.name, {permanent:true, direction:n.dir, offset:n.off, className:'lbl'}).addTo(map);
});

// incidents
const incColors = {Pending:'#ef4444', Assigned:'#f97316', Resolved:'#22c55e'};
D.incidents.forEach(i => {
  const c = incColors[i.status] || '#ef4444';
  const pulse = i.status === 'Resolved' ? '' : ' pulse';
  const txt = i.status === 'Resolved' ? i.id + ' DONE' : i.id + ' [S' + i.sev + ']';
  L.marker([i.lat, i.lon], {
    icon: L.divIcon({className:'', html:'<div class="inc' + pulse + '" style="--c:' + c + '"><span class="ring"></span><span class="dot"></span></div>', iconSize:[26,26], iconAnchor:[13,13]})
  }).bindTooltip(txt, {permanent:true, direction:'bottom', offset:[0,10], className:'lbl'}).addTo(map);
});

// ambulance sprite
function ambHtml(halo, scale) {
  return '<div class="amb" style="transform:scale(' + scale + ')"><div class="halo" style="background:' + halo + '"></div>' +
  '<svg viewBox="0 0 64 36" width="64" height="36">' +
  '<rect x="4" y="7" width="38" height="20" rx="4" fill="#fff" stroke="#0f172a" stroke-width="1.5"/>' +
  '<path d="M42 12h9l8 8v7H42z" fill="#fff" stroke="#0f172a" stroke-width="1.5" stroke-linejoin="round"/>' +
  '<path d="M46 14.5h4.5l4.5 4.5H46z" fill="#7dd3fc"/>' +
  '<rect x="5" y="21" width="53" height="3" fill="#ef4444"/>' +
  '<rect x="21" y="9" width="4" height="11" fill="#dc2626"/><rect x="17.5" y="12.5" width="11" height="4" fill="#dc2626"/>' +
  '<rect x="20" y="2.5" width="16" height="4.5" rx="2" fill="#1e293b"/>' +
  '<circle class="sa" cx="24.5" cy="4.8" r="2.3" fill="#ef4444"/><circle class="sb" cx="31.5" cy="4.8" r="2.3" fill="#3b82f6"/>' +
  '<circle cx="15" cy="28" r="5" fill="#0f172a"/><circle cx="15" cy="28" r="2" fill="#94a3b8"/>' +
  '<circle cx="50" cy="28" r="5" fill="#0f172a"/><circle cx="50" cy="28" r="2" fill="#94a3b8"/>' +
  '</svg></div>';
}
const ambIcon = (halo, scale) => L.divIcon({className:'', html:ambHtml(halo, scale), iconSize:[64,36], iconAnchor:[32,18]});

// parked ambulances
D.ambulances.forEach(a => {
  const col = a.status === 'Available' ? '#3b82f6' : '#f59e0b';
  L.marker([a.lat, a.lon], {icon: ambIcon(col, .7)})
    .bindTooltip(a.id + ' (' + a.status + ')', {permanent:true, direction:'bottom', offset:[0,12], className:'lbl'}).addTo(map);
});

// animated routes
const routes = D.routes.map(r => {
  const all = []; r.segs.forEach(s => { all.push(s[0], s[1]); });
  const ret = r.kind === 'return';
  L.polyline(all, {color: ret ? '#22c55e' : '#06b6d4', weight:14, opacity:.22}).addTo(map);
  L.polyline(all, {color: ret ? '#4ade80' : '#38bdf8', weight:3, dashArray:'2 8', opacity:.95}).addTo(map);
  const trail = L.polyline([], {color: ret ? '#4ade80' : '#22d3ee', weight:6, opacity:1}).addTo(map);
  const marker = L.marker(r.segs[0][0], {icon: ambIcon(ret ? '#22c55e' : '#22d3ee', 1), zIndexOffset:1000}).addTo(map);
  marker.bindTooltip(ret ? r.amb + ' (returning)' : r.amb, {permanent:true, direction:'bottom', offset:[0,16], className:'lbl'});
  const cum = [0]; r.kms.forEach(k => cum.push(cum[cum.length - 1] + k));
  return Object.assign({}, r, {trail:trail, marker:marker, cum:cum, sim:r.elapsed, done:false, dur:Math.max(6, r.km * 2.2)});
});

function pos(R, f) {
  const tot = R.cum[R.cum.length - 1];
  const d = f * tot;
  let i = 0;
  while (i < R.kms.length - 1 && d >= R.cum[i + 1]) i++;
  const k = R.kms[i] || 1;
  let t = (d - R.cum[i]) / k;
  t = Math.min(1, Math.max(0, t));
  const a = R.segs[i][0], b = R.segs[i][1];
  return {i:i, t:t, lat:a[0] + (b[0] - a[0]) * t, lon:a[1] + (b[1] - a[1]) * t, a:a, b:b};
}

let speed = 1, paused = false, follow = false, sel = 0;

function update(R) {
  const f = Math.min(1, R.sim / R.dur);
  if (f >= 1) R.done = true; else R.done = false;
  const p = pos(R, f);
  R.marker.setLatLng([p.lat, p.lon]);
  const dx = (p.b[1] - p.a[1]) * Math.cos(p.a[0] * Math.PI / 180);
  const dy = p.b[0] - p.a[0];
  let deg = Math.atan2(dy, Math.abs(dx)) * 180 / Math.PI;
  deg = Math.max(-35, Math.min(35, deg));
  const el = R.marker.getElement();
  if (el) {
    const amb = el.querySelector('.amb');
    if (amb) amb.style.transform = (dx >= 0 ? '' : 'scaleX(-1) ') + 'rotate(' + (-deg) + 'deg)';
  }
  const pts = [];
  for (let j = 0; j < p.i; j++) { pts.push(R.segs[j][0], R.segs[j][1]); }
  pts.push(R.segs[p.i][0], [p.lat, p.lon]);
  R.trail.setLatLngs(pts);
  if (follow && routes[sel] === R) map.panTo([p.lat, p.lon], {animate:false});
}

function hud() {
  const R = routes[sel];
  if (!R) {
    $('banner').style.display = 'none';
    $('eta').textContent = 'Idle';
    $('kmLeft').textContent = '';
    $('sub').textContent = 'No active dispatch. Press DISPATCH in the control panel to send an ambulance.';
    $('fill').style.width = '0%';
    return;
  }
  const f = Math.min(1, R.sim / R.dur);
  const tot = R.cum[R.cum.length - 1];
  const d = f * tot;
  const p = pos(R, f);
  const sev = R.sev ? ' (Severity ' + R.sev + '/5)' : '';
  const isRet = R.kind === 'return';
  const last = R.names[R.names.length - 1];
  $('banner').style.display = 'flex';
  $('banner').style.background = isRet ? 'linear-gradient(90deg,#0b5a8a,#0a4a70)' : 'linear-gradient(90deg,#0f6b4c,#0a5a40)';
  if (R.done) {
    $('bigNum').textContent = 'OK';
    $('bMain').textContent = isRet ? 'Back at base: ' + last : 'Arrived at ' + last;
    $('bSub').textContent = isRet ? R.amb + ' is Available and ready for the next call.' : R.amb + ' reached ' + R.inc + '. Press Complete Mission when care is delivered.';
    $('eta').textContent = isRet ? 'At base' : 'Arrived';
    $('kmLeft').textContent = '0.0 km left';
  } else {
    const stepLeft = Math.max(0, R.cum[p.i + 1] - d);
    const rem = Math.max(0, tot - d);
    $('bigNum').textContent = stepLeft.toFixed(1) + ' km';
    $('bMain').textContent = isRet ? 'Returning to base: ' + last : 'Continue to ' + R.names[p.i + 1];
    $('bSub').textContent = isRet ? 'Via ' + R.names[p.i + 1] + ' - ' + R.amb + ' - ' + R.inc + ' completed' : 'Stop ' + (p.i + 1) + ' of ' + R.kms.length + ' - ' + R.inc + sev;
    $('eta').textContent = (rem / 40 * 60).toFixed(1) + ' min';
    $('kmLeft').textContent = rem.toFixed(1) + ' km left';
  }
  $('sub').textContent = R.amb + ': ' + R.names.join(' > ');
  $('fill').style.width = (f * 100) + '%';
}

let last = performance.now();
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  routes.forEach(R => {
    if (!paused && !R.done) R.sim += dt * speed;
    update(R);
  });
  hud();
  requestAnimationFrame(frame);
}

// controls
$('bp').onclick = () => { paused = !paused; $('bp').textContent = paused ? 'Resume' : 'Pause'; $('bp').classList.toggle('on', paused); };
document.querySelectorAll('.sp').forEach(b => b.onclick = () => {
  speed = parseFloat(b.dataset.s);
  document.querySelectorAll('.sp').forEach(x => x.classList.toggle('on', x === b));
});
$('replay').onclick = () => { routes.forEach(R => { R.sim = 0; R.done = false; }); };
$('follow').onclick = () => { follow = !follow; $('follow').classList.toggle('on', follow); if (follow && routes[sel]) map.setZoom(16); };
$('overview').onclick = () => { follow = false; $('follow').classList.remove('on'); map.fitBounds(D.bounds, {padding:[70,70]}); };
if (routes.length > 1) {
  routes.forEach((R, idx) => {
    const b = document.createElement('button');
    b.textContent = R.kind === 'return' ? R.amb + ' > base' : R.amb + ' > ' + R.inc;
    if (idx === 0) b.classList.add('on');
    b.onclick = () => {
      sel = idx;
      Array.from($('chips').children).forEach((c, j) => c.classList.toggle('on', j === idx));
    };
    $('chips').appendChild(b);
  });
}
requestAnimationFrame(frame);
</script></body></html>
"""


def build_tracker_html(map_theme="Dark Tactical", street_labels=True, show_distances=True):
    """Animated Leaflet map: the ambulance sprite drives along every active Dijkstra route."""
    is_dark = map_theme == "Dark Tactical"
    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/"
    shade = "World_Dark_Gray" if is_dark else "World_Light_Gray"
    tiles = {
        "base": esri + shade + "_Base/MapServer/tile/{z}/{y}/{x}",
        "ref": (esri + shade + "_Reference/MapServer/tile/{z}/{y}/{x}") if street_labels else None,
        "dark": is_dark,
    }

    edge_map = {(v.vertex_id, e.destination): e for v in graph.vertices for e in v.edges}

    roads, labels, seen = [], [], set()
    for (src, dst), edge in edge_map.items():
        if src not in coords or dst not in coords:
            continue
        la1, lo1 = coords[src]
        la2, lo2 = coords[dst]
        a1, b1, a2, b2 = offset_directed_segment(la1, lo1, la2, lo2)
        if edge.is_open:
            color, width, dash, status_txt = ("#10b981" if is_dark else "#059669"), 3, False, "Open"
        else:
            color, width, dash, status_txt = "#ef4444", 4, True, "CLOSED"
        roads.append(
            {
                "p": [[a1, b1], [a2, b2]], "c": color, "w": width, "dash": dash,
                "tip": f"{src} -> {dst} | {edge.weight} km | {status_txt}",
            }
        )
        if show_distances:
            rev = edge_map.get((dst, src))
            same = rev is not None and rev.weight == edge.weight and rev.is_open == edge.is_open
            key = frozenset((src, dst))
            if same and key in seen:
                continue
            seen.add(key)
            if same:
                mlat, mlon = (la1 + la2) / 2.0, (lo1 + lo2) / 2.0
            else:
                mlat, mlon = (a1 + a2) / 2.0, (b1 + b2) / 2.0
            labels.append(
                {
                    "lat": mlat, "lon": mlon,
                    "t": ("X " if not edge.is_open else "") + f"{edge.weight} km",
                    "closed": not edge.is_open,
                }
            )

    dir_map = {"start": ("right", [10, 0]), "end": ("left", [-10, 0]), "middle": ("top", [0, -10])}
    nodes = []
    for v in graph.vertices:
        if v.vertex_id in coords:
            lat, lon = coords[v.vertex_id]
            anchor, _ = LABEL_POS.get(v.vertex_id, ("middle", [0, -18]))
            direction, off = dir_map[anchor]
            l_type = BENHA_LANDMARKS.get(v.vertex_id, {}).get("type", "Location")
            nodes.append(
                {"name": v.vertex_id, "lat": lat, "lon": lon, "dir": direction, "off": off,
                 "hosp": "Hospital" in l_type}
            )

    incidents, inc_slots = [], {}
    for inc in get_all_incidents():
        if inc.status in ("Pending", "Assigned", "Resolved") and inc.location in coords:
            lat, lon = coords[inc.location]
            slot = inc_slots.get(inc.location, 0)
            inc_slots[inc.location] = slot + 1
            incidents.append(
                {"id": inc.incident_id, "lat": lat - 0.00045, "lon": lon - 0.00045 - slot * 0.0004,
                 "status": inc.status, "sev": inc.severity}
            )

    def make_segments(path):
        segs, kms = [], []
        for a_, b_ in zip(path, path[1:]):
            if a_ in coords and b_ in coords:
                la1, lo1 = coords[a_]
                la2, lo2 = coords[b_]
                p1, p2, p3, p4 = offset_directed_segment(la1, lo1, la2, lo2)
                segs.append([[p1, p2], [p3, p4]])
                e = edge_map.get((a_, b_))
                kms.append(float(e.weight) if e is not None else 1.0)
        return segs, kms

    routes = []
    for amb_id, path in list(st.session_state.active_routes.items()):
        if len(path) < 2:
            continue
        meta = st.session_state.route_meta.setdefault(amb_id, {"t0": time.time()})
        amb_obj = dispatcher.ambulances.get(amb_id)
        cur_inc = getattr(amb_obj, "current_incident", None) if amb_obj is not None else None
        segs, kms = make_segments(path)
        if not segs:
            continue
        routes.append(
            {
                "kind": "dispatch",
                "amb": amb_id,
                "inc": meta.get("incident") or (cur_inc.incident_id if cur_inc else "incident"),
                "sev": meta.get("sev") or (cur_inc.severity if cur_inc else 0),
                "names": path,
                "segs": segs,
                "kms": kms,
                "km": sum(kms),
                "elapsed": max(0.0, time.time() - meta["t0"]),
            }
        )

    # ambulances driving back to their home base after a completed mission
    for amb_id, ret in list(st.session_state.return_routes.items()):
        segs, kms = make_segments(ret["path"])
        if not segs:
            st.session_state.return_routes.pop(amb_id, None)
            continue
        km = sum(kms)
        elapsed = max(0.0, time.time() - ret["t0"])
        if elapsed > max(6, km * 2.2) + 4:  # trip finished earlier: parked marker takes over
            st.session_state.return_routes.pop(amb_id, None)
            continue
        routes.append(
            {
                "kind": "return",
                "amb": amb_id,
                "inc": ret["incident"],
                "sev": 0,
                "names": ret["path"],
                "segs": segs,
                "kms": kms,
                "km": km,
                "elapsed": elapsed,
            }
        )

    routed = {r["amb"] for r in routes}
    ambulances, amb_slots = [], {}
    for amb in get_all_ambulances():
        if amb.ambulance_id in routed or amb.location not in coords:
            continue
        lat, lon = coords[amb.location]
        slot = amb_slots.get(amb.location, 0)
        amb_slots[amb.location] = slot + 1
        ambulances.append(
            {"id": amb.ambulance_id, "lat": lat + 0.00045, "lon": lon + slot * 0.0006, "status": amb.status}
        )

    lats = [c[0] for c in coords.values()]
    lons = [c[1] for c in coords.values()]
    data = {
        "tiles": tiles,
        "bounds": [[min(lats), min(lons)], [max(lats), max(lons)]],
        "roads": roads, "labels": labels, "nodes": nodes,
        "incidents": incidents, "ambulances": ambulances, "routes": routes,
    }
    payload = json.dumps(data).replace("</", "<\\/")
    return TRACKER_HTML.replace("__DATA__", payload)


# ==============================================================================
# 4. HERO & SIDEBAR
# ==============================================================================
st.markdown(
    """
    <div class="hero-banner">
        <div>
            <h1 class="hero-title">🚑 Benha Emergency Response & Dispatch Command Center</h1>
            <p class="hero-sub">ELE331 Data Structures & Algorithms • Benha University • Directed Weighted Graph, Dijkstra, Max-Heap, Hash Table, BFS/DFS & Prim's MST</p>
        </div>
        <div class="live-pill">● LIVE TACTICAL OPS — BENHA SECTOR</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("🎛️ Tactical Controls")
    st.caption("Sector: **Benha, Qalyubia, Egypt**")

    if st.button("🔄 Reset City Simulation", use_container_width=True):
        initialize_system(force_reset=True)
        st.rerun()

    st.divider()
    st.subheader("🗺️ Map Display Settings")
    map_theme = st.radio("Map Style", ["Dark Tactical", "Clean Daylight"], horizontal=True)
    c_opt1, c_opt2 = st.columns(2)
    is_3d_view = c_opt1.checkbox("3D Tilt", value=False)
    show_dist_labels = c_opt2.checkbox("Show km", value=True)
    show_street_names = st.checkbox("Street names", value=True)

    st.divider()
    st.subheader("🧭 Legend")
    st.markdown(
        """
        - 🟢 **Green Lane:** Open Directed Road
        - 🔴 **Red Lane:** Closed Directed Road
        - 🔵 **Glowing Cyan:** Dijkstra Shortest Path
        - 🟣 **Purple Line:** Radio MST Backbone
        - 🔵 **Blue Pin:** Available Ambulance
        - 🟠 **Amber Pin:** Busy Ambulance
        - 🔴 **Red Radar Pin:** Pending Emergency
        - 🟠 **Orange Pin:** Assigned Emergency
        - 🟢 **Green Pin:** Resolved Emergency (DONE)
        - 🟩 **Green Route:** Ambulance returning to base
        - `X 2.4 km` = closed road
        """
    )

    st.divider()
    st.info(
        "**Demo Tip:** Close **Nile Corniche & Bridge → Kafr El-Gazzar** in Tab 2, "
        "then check Tab 3 to watch **Connected Components** & **Unreachable Areas** flag the isolated West Bank!"
    )


# ==============================================================================
# 5. KPI BAR
# ==============================================================================
all_ambulances = get_all_ambulances()
all_incidents = get_all_incidents()

avail_ambs = sum(1 for a in all_ambulances if a.status == "Available")
busy_ambs = sum(1 for a in all_ambulances if a.status == "Busy")
pending_incs = sum(1 for i in all_incidents if i.status == "Pending")
assigned_incs = sum(1 for i in all_incidents if i.status == "Assigned")
resolved_incs = sum(1 for i in all_incidents if i.status == "Resolved")

total_edges = sum(len(v.edges) for v in graph.vertices)
closed_edges = sum(1 for v in graph.vertices for e in v.edges if not e.is_open)
mst_cost_val = st.session_state.active_mst[1] if st.session_state.active_mst else "Disconnected"

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">📍 Benha Landmarks</div>
        <div class="kpi-value">{len(graph.vertices)}</div>
        <div class="kpi-sub" style="color:#38bdf8;">Active Graph Vertices</div></div>""",
        unsafe_allow_html=True,
    )
with k2:
    road_color = "#ef4444" if closed_edges > 0 else "#10b981"
    road_note = f"{closed_edges} Closed Road(s)" if closed_edges > 0 else "100% Roads Operational"
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">🛣️ Directed Roads</div>
        <div class="kpi-value">{total_edges - closed_edges} <span style="font-size:1rem;color:#64748b;">/ {total_edges}</span></div>
        <div class="kpi-sub" style="color:{road_color};">{road_note}</div></div>""",
        unsafe_allow_html=True,
    )
with k3:
    amb_color = "#10b981" if avail_ambs > 0 else "#f59e0b"
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">🚑 Ambulance Fleet</div>
        <div class="kpi-value">{avail_ambs} <span style="font-size:1rem;color:#64748b;">/ {len(all_ambulances)}</span></div>
        <div class="kpi-sub" style="color:{amb_color};">{avail_ambs} Available • {busy_ambs} Busy</div></div>""",
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">🚨 Emergency Queue</div>
        <div class="kpi-value">{pending_incs} <span style="font-size:1rem;color:#64748b;">Pending</span></div>
        <div class="kpi-sub" style="color:#f59e0b;">{assigned_incs} Active • {resolved_incs} Resolved</div></div>""",
        unsafe_allow_html=True,
    )
with k5:
    st.markdown(
        f"""<div class="kpi-card"><div class="kpi-label">📡 Radio MST Cost</div>
        <div class="kpi-value">{mst_cost_val}</div>
        <div class="kpi-sub" style="color:#a855f7;">Prim's Minimum Spanning Tree</div></div>""",
        unsafe_allow_html=True,
    )

st.write("")


# ==============================================================================
# 6. TABS
# ==============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🚨 Live Map & Dispatch",
        "🛣️ Road Network & Sorting",
        "🧭 Connectivity (BFS/DFS)",
        "📡 Radio Network (MST & Symbol Table)",
        "📈 Complexity Benchmarks",
    ]
)

# ---------------------------------- TAB 1 -------------------------------------
with tab1:
    col_map, col_ops = st.columns([1.35, 1.15], gap="large")

    with col_map:
        st.subheader("🗺️ Benha City Tactical Map")
        active_path = st.session_state.last_dispatch["best_path"] if st.session_state.last_dispatch else None
        live_tracking = st.checkbox("🎬 Live ambulance tracking (animated)", value=True)
        if live_tracking:
            components.html(
                build_tracker_html(map_theme, show_street_names, show_dist_labels),
                height=780,
            )
        else:
            show_map(
                build_benha_pydeck_map(
                    highlight_path=active_path,
                    map_theme=map_theme,
                    is_3d=is_3d_view,
                    show_distances=show_dist_labels,
                    street_labels=show_street_names,
                ),
                height=540,
            )
        chips = [
            ("🔴", "Pending", pending_incs), ("🟠", "Assigned", assigned_incs),
            ("🟢", "Resolved", resolved_incs), ("🚫", "Closed roads", closed_edges),
            ("🔵", "Active routes", len(st.session_state.active_routes)),
        ]
        st.markdown(
            "<div style='display:flex;gap:8px;flex-wrap:wrap;margin-top:.5rem;'>"
            + "".join(
                f"<span style='background:#0f172a;border:1px solid #1e293b;border-radius:999px;"
                f"padding:4px 12px;font-size:.8rem;color:#cbd5e1;'>{i} {n}: <b>{c}</b></span>"
                for i, n, c in chips
            )
            + "</div>",
            unsafe_allow_html=True,
        )

        if st.session_state.last_dispatch:
            res = st.session_state.last_dispatch
            inc_obj = res["incident"]
            amb_obj = res["nearest_ambulance"]
            route_pills = " <span style='color:#64748b;'>➔</span> ".join(
                [f"<span class='route-step'>{s}</span>" for s in res["best_path"]]
            )
            st.markdown(
                f"""
                <div class="dispatch-card">
                    <div style="font-weight:800; font-size:.98rem; color:#22d3ee; margin-bottom:4px;">
                        ✅ ACTIVE DISPATCH: {amb_obj.ambulance_id} ➔ {inc_obj.incident_id} (Severity {inc_obj.severity}/5)
                    </div>
                    <div style="font-size:.88rem; margin-bottom:6px;">
                        Destination: <b>{inc_obj.location}</b> &nbsp;|&nbsp; Shortest Distance: <b>{res['shortest_distance']} km</b>
                    </div>
                    <div>{route_pills}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_ops:
        st.subheader("⚡ Emergency Dispatch Control")
        _flash = st.session_state.pop("flash", None)
        if _flash:
            getattr(st, _flash[0])(_flash[1])

        if st.button("🚨 DISPATCH NEXT HIGHEST-PRIORITY INCIDENT", type="primary", use_container_width=True):
            result = dispatcher.dispatch_next_incident()
            if result is None:
                st.warning("No pending incidents can be dispatched right now (queue empty, all ambulances busy, or destination unreachable).")
            else:
                st.session_state.last_dispatch = result
                _amb_id = result["nearest_ambulance"].ambulance_id
                st.session_state.return_routes.pop(_amb_id, None)
                st.session_state.active_routes[_amb_id] = result["best_path"]
                st.session_state.route_meta[_amb_id] = {
                    "t0": time.time(),
                    "incident": result["incident"].incident_id,
                    "sev": result["incident"].severity,
                }
                st.rerun()

        with st.expander("➕ Report New Emergency Incident", expanded=True):
            with st.form("report_incident_form", clear_on_submit=True):
                c1, c2 = st.columns([1, 1.6])
                new_inc_id = c1.text_input("Incident ID", value=f"INC-{len(st.session_state.incident_ids) + 1:02d}")
                vertex_names = [v.vertex_id for v in graph.vertices]
                inc_loc = c2.selectbox("Location", vertex_names)
                severity = st.slider("Severity Level (1 = Minor, 5 = Critical)", 1, 5, 4)
                if st.form_submit_button("Submit Emergency Call", use_container_width=True):
                    try:
                        inc = Incident(new_inc_id.strip(), inc_loc, severity)
                        dispatcher.report_incident(inc)
                        st.session_state.incident_ids.append(inc.incident_id)
                        st.success(f"Incident {inc.incident_id} added to Max-Heap Priority Queue!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

        with st.expander("🚑 Ambulance Fleet & Mission Completion", expanded=True):
            busy_list = [a.ambulance_id for a in all_ambulances if a.status == "Busy"]
            if busy_list:
                c_b1, c_b2 = st.columns([1.6, 1])
                amb_to_complete = c_b1.selectbox("Busy Ambulance", busy_list)
                if c_b2.button("✅ Complete Mission", use_container_width=True):
                    try:
                        amb_obj = dispatcher.ambulances.get(amb_to_complete)
                        inc_id = amb_obj.current_incident.incident_id
                        base = amb_obj.base_location

                        path = dispatcher.complete_incident(amb_to_complete)

                        st.session_state.active_routes.pop(amb_to_complete, None)
                        st.session_state.route_meta.pop(amb_to_complete, None)
                        st.session_state.last_dispatch = None

                        if path is None:
                            st.session_state.flash = (
                                "warning",
                                f"{amb_to_complete} cannot reach its base ({base}) because of closed roads. "
                                f"It stays at {amb_obj.location} and is Available.",
                            )
                        else:
                            if len(path) > 1:
                                st.session_state.return_routes[amb_to_complete] = {
                                    "path": path,
                                    "t0": time.time(),
                                    "incident": inc_id,
                                }
                            st.session_state.flash = (
                                "success",
                                f"{amb_to_complete} finished {inc_id} and is returning to base ({base}).",
                            )
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
            else:
                st.caption("All ambulances are currently Available.")

            with st.form("register_amb_form", clear_on_submit=True):
                ca1, ca2 = st.columns([1, 1.6])
                new_amb_id = ca1.text_input("Ambulance ID", value=f"AMB-{101 + len(all_ambulances)}")
                amb_loc = ca2.selectbox("Base Station", [v.vertex_id for v in graph.vertices])
                if st.form_submit_button("Register Ambulance", use_container_width=True):
                    try:
                        dispatcher.register_ambulance(Ambulance(new_amb_id.strip(), amb_loc))
                        st.success(f"Ambulance {new_amb_id} registered!")
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))

    st.divider()
    q_col, f_col, arch_col = st.columns(3)

    with q_col:
        st.markdown("#### 🔥 Max-Heap Priority Queue")
        pq_items = get_priority_queue_snapshot()
        if pq_items:
            pq_df = pd.DataFrame(
                [{"Rank": i + 1, "ID": x.incident_id, "Severity": x.severity, "Location": x.location}
                 for i, x in enumerate(pq_items)]
            )
            st.dataframe(
                pq_df, use_container_width=True, hide_index=True,
                column_config={"Severity": st.column_config.ProgressColumn("Severity", min_value=0, max_value=5, format="%d / 5")},
            )
        else:
            st.info("Priority Queue is empty.")

    with f_col:
        st.markdown("#### 🚑 Ambulance Fleet (`HashTable`)")
        amb_df = pd.DataFrame(
            [
                {
                    "ID": a.ambulance_id,
                    "Status": f"🟢 {a.status}" if a.status == "Available" else f"🟠 {a.status}",
                    "Location": a.location,
                    "Mission": a.current_incident.incident_id if a.current_incident else "—",
                }
                for a in all_ambulances
            ]
        )
        st.dataframe(amb_df, use_container_width=True, hide_index=True)

    with arch_col:
        st.markdown("#### 📋 Incidents Log (`HashTable`)")
        inc_df = pd.DataFrame(
            [{"ID": i.incident_id, "Sev": f"⭐ {i.severity}", "Location": i.location, "Status": i.status}
             for i in all_incidents]
        )
        st.dataframe(inc_df, use_container_width=True, hide_index=True)

        pending_ids = [i.incident_id for i in all_incidents if i.status == "Pending"]
        if pending_ids:
            cc1, cc2 = st.columns([2, 1])
            cancel_id = cc1.selectbox("Cancel Pending Incident", pending_ids, label_visibility="collapsed")
            if cc2.button("Cancel", use_container_width=True):
                inc_obj = dispatcher.incidents.get(cancel_id)
                if inc_obj:
                    inc_obj.update_status("Cancelled")
                    st.rerun()


# ---------------------------------- TAB 2 -------------------------------------
with tab2:
    r_left, r_right = st.columns([1.05, 1.35], gap="large")

    with r_left:
        st.subheader("🚧 Traffic Control (Close / Open Roads)")
        road_options = []
        for v in graph.vertices:
            for e in v.edges:
                state = "OPEN" if e.is_open else "CLOSED"
                road_options.append(f"{v.vertex_id} -> {e.destination} ({e.weight} km) [{state}]")

        selected_road = st.selectbox("Select Directed Road", road_options)
        b_close, b_open = st.columns(2)
        if b_close.button("🚫 Close Selected Road", use_container_width=True):
            parts = selected_road.split(" -> ")
            st.warning(graph.close_road(parts[0], parts[1].split(" (")[0]))
            st.rerun()
        if b_open.button("✅ Reopen Selected Road", use_container_width=True):
            parts = selected_road.split(" -> ")
            st.success(graph.open_road(parts[0], parts[1].split(" (")[0]))
            st.rerun()

        st.divider()
        st.subheader("🏗️ Expand City Network")
        with st.form("add_road_form", clear_on_submit=True):
            v_list = [v.vertex_id for v in graph.vertices]
            c_s, c_d = st.columns(2)
            r_src = c_s.selectbox("From", v_list)
            r_dst = c_d.selectbox("To", v_list, index=1 if len(v_list) > 1 else 0)
            c_w, c_bi = st.columns(2)
            r_weight = c_w.number_input("Distance (km)", min_value=0.1, max_value=100.0, value=2.5, step=0.5)
            bidirectional = c_bi.checkbox("Two-Way Road", value=True)
            if st.form_submit_button("Add Road", use_container_width=True):
                res1 = graph.add_edge(r_src, r_dst, float(r_weight))
                if bidirectional:
                    res2 = graph.add_edge(r_dst, r_src, float(r_weight))
                    st.info(f"Forward: {res1} | Reverse: {res2}")
                else:
                    st.info(res1)
                st.rerun()

        with st.form("add_vertex_form", clear_on_submit=True):
            nv_name = st.text_input("New Landmark Name (e.g., Benha Stadium)")
            nv1, nv2 = st.columns(2)
            nv_lat = nv1.number_input("Latitude", value=30.4675, format="%.4f")
            nv_lon = nv2.number_input("Longitude", value=31.1885, format="%.4f")
            if st.form_submit_button("Add Landmark Vertex", use_container_width=True):
                if nv_name.strip():
                    msg = graph.add_vertex(nv_name.strip())
                    st.session_state.coords[nv_name.strip()] = (nv_lat, nv_lon)
                    st.success(msg)
                    st.rerun()

    with r_right:
        st.subheader("🕸️ Directed Weighted Graph Topology")
        active_path = st.session_state.last_dispatch["best_path"] if st.session_state.last_dispatch else None
        st.graphviz_chart(build_graphviz_diagram(highlight_path=active_path), use_container_width=True)

        st.subheader("📊 Sorted Roads Table (From-Scratch Sorting)")
        sort_algo = st.radio(
            "Select Sorting Algorithm (`road_network/sorting.py`):",
            ["Selection Sort — O(N²)", "Insertion Sort — O(N²)"],
            horizontal=True,
        )
        raw_edges = [
            (e.weight, v.vertex_id, e.destination, "🟢 Open" if e.is_open else "🔴 Closed")
            for v in graph.vertices
            for e in v.edges
        ]
        sorted_edges = selection_sort(raw_edges) if "Selection" in sort_algo else insertion_sort(raw_edges)
        sorted_df = pd.DataFrame(
            [{"Source": s, "Destination": d, "Distance (km)": w, "Status": t} for w, s, d, t in sorted_edges]
        )
        st.dataframe(sorted_df, use_container_width=True, hide_index=True)


# ---------------------------------- TAB 3 -------------------------------------
with tab3:
    st.subheader("🧭 Graph Traversal & Emergency Coverage Analysis")
    v_names = [v.vertex_id for v in graph.vertices]
    start_node = st.selectbox("Select Starting Landmark for Traversal", v_names)

    t_col1, t_col2 = st.columns(2)
    with t_col1:
        st.markdown("#### 🌊 Breadth-First Search (`bfs`)")
        bfs_order = bfs(graph, start_node)
        st.code(" → ".join(bfs_order) if bfs_order else "No reachable nodes")
        st.caption(f"Reachable landmarks from **{start_node}**: **{len(bfs_order)} / {len(v_names)}**")

    with t_col2:
        st.markdown("#### 🌲 Depth-First Search (`dfs`)")
        dfs_order = dfs(graph, start_node)
        st.code(" → ".join(dfs_order) if dfs_order else "No reachable nodes")
        st.caption(f"Reachable landmarks from **{start_node}**: **{len(dfs_order)} / {len(v_names)}**")

    st.divider()
    c_comp, c_unreach = st.columns(2, gap="large")

    with c_comp:
        st.subheader("🧩 Connected Components")
        comps = connected_components(graph)
        if len(comps) == 1:
            st.success(f"✅ Network is Fully Connected (1 unified component with {len(comps[0])} landmarks).")
        else:
            st.error(f"⚠️ Network is Fractured into {len(comps)} Disconnected Components!")
        for idx, comp in enumerate(comps, start=1):
            st.markdown(f"**Component {idx}** ({len(comp)} nodes): `{', '.join(comp)}`")

    with c_unreach:
        st.subheader("🚨 Ambulance Reachability Audit")
        amb_bases = list({a.location for a in get_all_ambulances()})
        st.caption(f"Checking directed reachability from active ambulance bases: `{', '.join(amb_bases)}`")
        unreachable = find_unreachable_areas(graph, amb_bases)
        if not unreachable:
            st.success("✅ 100% of Benha landmarks are reachable by at least one ambulance!")
        else:
            st.error(f"🚨 CRITICAL COVERAGE GAP: {len(unreachable)} Unreachable Area(s) Detected!")
            for area in unreachable:
                st.warning(f"• **{area}** cannot be reached by any ambulance due to road closures or one-way restrictions.")


# ---------------------------------- TAB 4 -------------------------------------
with tab4:
    m_left, m_right = st.columns([1.25, 1.0], gap="large")

    with m_left:
        st.subheader("📡 Emergency Radio Backbone (Prim's MST)")
        mst_start = st.selectbox("Select Root Dispatch Tower", radio.stations)
        mst_result = radio.design_network(mst_start)
        st.session_state.active_mst = mst_result

        if mst_result is None:
            st.error("Radio stations are disconnected — cannot form a Spanning Tree.")
        else:
            mst_edges, total_mst_cost = mst_result
            st.success(f"**Minimum Spanning Tree Cost:** `{total_mst_cost}` units across `{len(mst_edges)}` backbone links.")
            show_map(
                build_benha_pydeck_map(
                    mst_edges=mst_edges,
                    map_theme=map_theme,
                    is_3d=is_3d_view,
                    show_distances=False,
                    street_labels=show_street_names,
                ),
                height=500,
            )
            mst_df = pd.DataFrame([{"Station A": u, "Station B": v, "Link Cost": c} for u, v, c in mst_edges])
            st.dataframe(mst_df, use_container_width=True, hide_index=True)

    with m_right:
        st.subheader("🗂️ Station Directory (`SymbolTable`)")
        search_key = st.selectbox("Inspect Station Metadata", sym_table.keys())
        if search_key:
            st.info(f"**{search_key}:** {sym_table.get(search_key)}")

        with st.form("sym_table_form", clear_on_submit=True):
            st.markdown("**Add or Update Station Record**")
            st_key = st.text_input("Station Key")
            st_val = st.text_input("Metadata Value (Frequency / Notes)")
            if st.form_submit_button("Save to Symbol Table", use_container_width=True):
                try:
                    msg = sym_table.put(st_key, st_val)
                    st.success(f"SymbolTable: {msg}")
                    st.rerun()
                except (TypeError, ValueError) as e:
                    st.error(str(e))

        st.markdown("#### All Registered Stations")
        st_rows = [{"Station": k, "Details": sym_table.get(k)} for k in sym_table.keys()]
        st.dataframe(pd.DataFrame(st_rows), use_container_width=True, hide_index=True)


# ---------------------------------- TAB 5 -------------------------------------
with tab5:
    st.subheader("📈 Empirical Runtime & Doubling Ratio Analysis")
    st.caption(
        "Measures actual execution time of your team's Graph construction and Dijkstra shortest-path queries "
        "as network size doubles (N → 2N → 4N → 8N)."
    )

    if st.button("▶️ Run Live Benchmark Experiment", type="primary"):
        from road_network.shortest_path import dijkstra

        sizes = [25, 50, 100, 200]
        records = []
        prev_time = None

        for n in sizes:
            bench_g = Graph()
            for i in range(n):
                bench_g.add_vertex(f"V{i}")
            for i in range(n - 1):
                bench_g.add_edge(f"V{i}", f"V{i+1}", (i % 7) + 1)
                if i + 2 < n:
                    bench_g.add_edge(f"V{i}", f"V{i+2}", (i % 5) + 2)

            t0 = time.perf_counter()
            for _ in range(20):
                dijkstra(bench_g, "V0", f"V{n-1}")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            ratio = round(elapsed_ms / prev_time, 2) if prev_time else None
            prev_time = elapsed_ms
            records.append(
                {
                    "Vertices (N)": n,
                    "Edges (E)": sum(len(v.edges) for v in bench_g.vertices),
                    "20x Dijkstra Time (ms)": round(elapsed_ms, 3),
                    "Doubling Ratio": ratio if ratio is not None else "Baseline",
                }
            )

        bench_df = pd.DataFrame(records)
        st.dataframe(bench_df, use_container_width=True, hide_index=True)
        st.line_chart(bench_df.set_index("Vertices (N)")["20x Dijkstra Time (ms)"])