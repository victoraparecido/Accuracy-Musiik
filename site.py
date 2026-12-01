import streamlit as st
import random
import time
import io
import html

try:
    from mutagen import File as MutagenFile
except ImportError:
    MutagenFile = None

# ============================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================

st.set_page_config(
    page_title="Accuracy Musiik",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# CONTROLE DE ESTADO DA SESSÃO
# ============================================================

if "site_started" not in st.session_state:
    st.session_state.site_started = False

if "tracks" not in st.session_state:
    st.session_state.tracks = []

if "current_track_idx" not in st.session_state:
    st.session_state.current_track_idx = 0

if "shuffle" not in st.session_state:
    st.session_state.shuffle = False

# ============================================================
# ESTILOS GLOBAIS (FONTES E BASE VISUAL)
# ============================================================

st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Remove excesso de margem superior padrão do Streamlit */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1380px !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# TELA DE ABERTURA (SPLASH SCREEN)
# ============================================================

if not st.session_state.site_started:
    st.markdown("""
    <style>
        .stApp {
            background:
                radial-gradient(ellipse at 50% 35%, rgba(124, 58, 237, 0.28), transparent 55%),
                radial-gradient(circle at 85% 80%, rgba(168, 85, 247, 0.14), transparent 45%),
                #050407;
            color: #ffffff;
        }

        .splash-wrapper {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 76vh;
            padding: 20px;
        }

        .splash-card {
            width: 100%;
            max-width: 1080px;
            background: linear-gradient(160deg, rgba(24, 18, 36, 0.92), rgba(11, 9, 17, 0.96));
            border: 1px solid rgba(168, 85, 247, 0.35);
            border-radius: 28px;
            padding: 64px 56px;
            text-align: center;
            box-shadow: 0 28px 80px rgba(0, 0, 0, 0.75), 0 0 50px rgba(124, 58, 237, 0.18);
        }

        .splash-badge {
            display: inline-block;
            background: rgba(168, 85, 247, 0.16);
            border: 1px solid rgba(168, 85, 247, 0.45);
            color: #d8b4fe;
            font-size: 0.95rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            padding: 8px 20px;
            border-radius: 999px;
            margin-bottom: 24px;
        }

        .splash-title {
            font-family: 'Permanent Marker', cursive;
            font-size: clamp(3.2rem, 6vw, 5.4rem);
            line-height: 1.05;
            letter-spacing: 0.04em;
            background: linear-gradient(90deg, #ffffff 10%, #d8b4fe 55%, #9333ea 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 22px;
        }

        .splash-subtitle {
            font-size: 1.32rem;
            line-height: 1.7;
            color: #cbd5e1;
            max-width: 820px;
            margin: 0 auto 38px auto;
        }

        .feature-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin-top: 20px;
            text-align: left;
        }

        .feature-box {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 18px;
            padding: 24px;
        }

        .feature-box h4 {
            margin: 0 0 8px 0;
            font-size: 1.15rem;
            color: #f3e8ff;
        }

        .feature-box p {
            margin: 0;
            font-size: 1rem;
            line-height: 1.55;
            color: #94a3b8;
        }

        @media (max-width: 850px) {
            .feature-grid {
                grid-template-columns: 1fr;
            }
            .splash-card {
                padding: 40px 24px;
            }
        }

        /* Botão principal da Splash Screen ampliado */
        div.stButton > button {
            background: linear-gradient(135deg, #7c3aed, #a855f7) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 16px !important;
            padding: 20px 36px !important;
            font-size: 1.25rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.03em !important;
            box-shadow: 0 12px 32px rgba(124, 58, 237, 0.45) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        }

        div.stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 16px 40px rgba(168, 85, 247, 0.65) !important;
        }
    </style>

    <div class="splash-wrapper">
        <div class="splash-card">
            <div class="splash-badge">Plataforma de Áudio &amp; Gestão Sonora</div>
            <div class="splash-title">ACCURACY MUSIIK</div>
            <div class="splash-subtitle">
                Experimente uma estação sonora imersiva de alta precisão. Carregue suas faixas locais,
                inspecione metadados técnicos em tempo real e controle toda a sua biblioteca em um ambiente
                projetado para clareza e foco absoluto.
            </div>
            <div class="feature-grid">
                <div class="feature-box">
                    <h4>🎧 Reprodução Fiel</h4>
                    <p>Suporte nativo para arquivos MP3, WAV, FLAC e OGG diretamente no navegador sem perda de qualidade.</p>
                </div>
                <div class="feature-box">
                    <h4>📊 Leitura de Metadados</h4>
                    <p>Extração automática de artista, álbum, taxa de bits, frequência e duração exata de cada faixa.</p>
                </div>
                <div class="feature-box">
                    <h4>⚡ Controle Dinâmico</h4>
                    <p>Navegação rápida entre músicas, fila interativa e modos de reprodução contínua ou aleatória.</p>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, col_btn, _ = st.columns([1.2, 1.6, 1.2])
    with col_btn:
        if st.button("🚀 Entrar no Estúdio Accuracy Musiik", width="stretch"):
            st.session_state.site_started = True
            st.rerun()

    st.stop()

# ============================================================
# FUNÇÕES AUXILIARES DE ÁUDIO
# ============================================================

def extract_audio_metadata(uploaded_file):
    """Extrai metadados básicos do arquivo de áudio usando mutagen, com fallback seguro."""
    file_bytes = uploaded_file.getvalue()
    info = {
        "title": uploaded_file.name.rsplit(".", 1)[0],
        "artist": "Artista Desconhecido",
        "album": "Single / Sem Álbum",
        "duration": "00:00",
        "bitrate": "N/D",
        "sample_rate": "N/D",
        "format": uploaded_file.name.split(".")[-1].upper(),
        "bytes": file_bytes,
        "mime": uploaded_file.type or "audio/mpeg",
    }

    if MutagenFile is not None:
        try:
            audio = MutagenFile(io.BytesIO(file_bytes), easy=True)
            if audio is not None:
                if audio.tags:
                    info["title"] = audio.tags.get("title", [info["title"]])[0]
                    info["artist"] = audio.tags.get("artist", [info["artist"]])[0]
                    info["album"] = audio.tags.get("album", [info["album"]])[0]
                if hasattr(audio, "info") and audio.info:
                    length = int(getattr(audio.info, "length", 0))
                    mins, secs = divmod(length, 60)
                    info["duration"] = f"{mins:02d}:{secs:02d}"
                    bitrate = getattr(audio.info, "bitrate", 0)
                    if bitrate:
                        info["bitrate"] = f"{int(bitrate / 1000)} kbps"
                    sample_rate = getattr(audio.info, "sample_rate", 0)
                    if sample_rate:
                        info["sample_rate"] = f"{sample_rate} Hz"
        except Exception:
            pass

    return info

# ============================================================
# INTERFACE PRINCIPAL (ESTÚDIO / PLAYER)
# ============================================================

st.markdown("""
<style>
    .stApp {
        background:
            radial-gradient(circle at 15% 15%, rgba(124, 58, 237, 0.16), transparent 40%),
            radial-gradient(circle at 85% 85%, rgba(88, 28, 135, 0.16), transparent 40%),
            #07060b;
        color: #f8fafc;
    }

    .main-banner {
        background: linear-gradient(135deg, rgba(30, 22, 48, 0.9), rgba(14, 11, 22, 0.95));
        border: 1px solid rgba(168, 85, 247, 0.3);
        border-radius: 22px;
        padding: 32px 36px;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
    }

    .banner-brand {
        font-family: 'Permanent Marker', cursive;
        font-size: 2.4rem;
