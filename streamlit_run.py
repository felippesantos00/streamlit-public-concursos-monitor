import streamlit as st
import feedparser
import re
from collections import defaultdict
from datetime import datetime

RSS_URL = "https://www.gov.br/mec/RSS"

MAPA_ASSUNTOS_REGEX = {
    "Educação": re.compile(
        r"educa(c|ç)(a|ã)o|ensino|universidade|licenciatura(s)?",
        re.IGNORECASE
    ),
    "Editais / Inscrições": re.compile(
        r"edital(is)?|inscri(c|ç)(a|ã)o(s)?|sele(c|ç)(a|ã)o",
        re.IGNORECASE
    ),
    "Programas do Governo": re.compile(
        r"pé[- ]?de[- ]?meia|prouni|fies|sisu",
        re.IGNORECASE
    ),
    "Institucional (MEC)": re.compile(
        r"\bmec\b|minist(é|e)rio da educa(c|ç)(a|ã)o",
        re.IGNORECASE
    ),
}


def extrair_assuntos(entry):
    subjects = []

    if hasattr(entry, "tags"):
        for tag in entry.tags:
            termo = getattr(tag, "term", "").strip()
            if termo:
                subjects.append(termo)

    return subjects


def classificar_macro_temas(subjects):
    categorias = set()
    texto = " ".join(subjects)

    for categoria, regex in MAPA_ASSUNTOS_REGEX.items():
        if regex.search(texto):
            categorias.add(categoria)

    return list(categorias)


def formatar_data(data_str):
    try:
        return datetime.fromisoformat(data_str.replace("Z", "")).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return data_str


def carregar_rss():
    feed = feedparser.parse(RSS_URL)
    noticias = []

    for entry in feed.entries:
        subjects = extrair_assuntos(entry)
        categorias = classificar_macro_temas(subjects)
        if not categorias:
            continue
        else:
            noticias.append({
                "title": entry.title,
                "link": entry.link,
                "summary": entry.get("summary", ""),
                "data": formatar_data(entry.get("date", "")),
                "subjects": subjects,
                "categorias": categorias
            })

    return noticias


def filtrar_por_regex(noticias, pattern):
    if not pattern:
        return noticias

    regex = re.compile(pattern, re.IGNORECASE)

    return [
        n for n in noticias
        if regex.search(
            f"{n['title']} {' '.join(n['subjects'])} {n['summary']}"
        )
    ]


st.set_page_config(
    page_title="RSS MEC | Monitor Educacional",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Monitor de Notícias – MEC")
st.caption("Filtro inteligente por assuntos, editais e programas educacionais")

st.sidebar.header("🔎 Filtros")

regex_busca = st.sidebar.text_input(
    "Buscar por regex",
    value="inscri(c|ç)(a|ã)o(s)?",
    help="Ex: edital|inscrição|enem|usp"
)

macro_tema = st.sidebar.multiselect(
    "Macro-temas",
    options=list(MAPA_ASSUNTOS_REGEX.keys())
)

if st.sidebar.button("🔄 Atualizar RSS"):
    st.cache_data.clear()


@st.cache_data(ttl=1800)
def get_data():
    return carregar_rss()


noticias = get_data()

noticias_filtradas = filtrar_por_regex(noticias, regex_busca)

if macro_tema:
    noticias_filtradas = [
        n for n in noticias_filtradas
        if any(cat in n["categorias"] for cat in macro_tema)
    ]

st.subheader(f"📰 Notícias encontradas: {len(noticias_filtradas)}")

for n in noticias_filtradas:
    with st.container(border=True):
        st.markdown(f"### {n['title']}")
        st.markdown(f"🗓️ **Data:** {n['data']}")
        st.markdown(f"🏷️ **Assuntos:** {', '.join(n['subjects']) or '—'}")
        st.markdown(f"📌 **Categorias:** {', '.join(n['categorias']) or '—'}")
        st.markdown(n["summary"])
        st.markdown(f"🔗 [Acessar notícia]({n['link']})")

st.markdown("---")
st.markdown(
    """
    # 🙋 Sobre o Autor
    ## 📫 Contato

    - Email: felipperodrigues00@gmail.com
    - LinkedIn: https://www.linkedin.com/in/felippe-santos-54058111a/
    - Medium: https://medium.com/@felipperodrigues00
    """
)