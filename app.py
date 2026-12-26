
import streamlit as st
import html
import textwrap
import pandas as pd

from main import get_player_data


# ==========================================
# 1. НАСТРОЙКИ СТРАНИЦЫ
# ==========================================

st.set_page_config(
    page_title="FACEIT Analytics",
    page_icon="🎯",
    layout="wide"
)


# ==========================================
# 2. ДИЗАЙН И СТИЛИ
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #111318;
    color: #FFFFFF;
}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

h1, h2, h3 {
    color: #FFFFFF !important;
}

p, label {
    color: #B5B8C0;
}

.stTextInput input {
    background-color: #20232A;
    color: white;
    border: 1px solid #41434A;
    border-radius: 8px;
}

.stButton button {
    background-color: #FF5500;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    height: 45px;
}

.stButton button:hover {
    background-color: #E64D00;
    color: white;
    border: none;
}

.player-card {
    background-color: #20232A;
    border: 1px solid #34363D;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 20px;
}

.player-name {
    font-size: 23px;
    font-weight: bold;
    color: white;
    margin-bottom: 5px;
}

.player-elo {
    font-size: 42px;
    font-weight: bold;
    color: #FF5500;
    margin-top: 12px;
}

.player-level {
    color: #A1A1AA;
    font-size: 13px;
    margin-top: 5px;
}

.section-title {
    font-size: 23px;
    font-weight: bold;
    margin-top: 30px;
    margin-bottom: 15px;
}

hr {
    border-color: #34363D;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ==========================================

def format_value(value, suffix=""):
    if value is None:
        return "Нет данных"

    return f"{value:g}{suffix}"


# ==========================================
# 4. КАРТОЧКА ИГРОКА
# ==========================================

def show_player_card(player):

    nickname = html.escape(str(player["nickname"]))

    elo = format_value(player["elo"])
    level = format_value(player["level"])

    card_html = f"""
<div class="player-card">
    <div class="player-name">{nickname}</div>
    <div class="player-elo">{elo}</div>
    <div class="player-level">
        FACEIT ELO · LEVEL {level}
    </div>
</div>
"""

    st.markdown(
        textwrap.dedent(card_html),
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("K/D", format_value(player["kd"]))
        st.metric("ADR", format_value(player["adr"]))
        st.metric("Матчи", format_value(player["matches"]))
        st.metric("Победы", format_value(player["wins"]))
        st.metric(
            "Макс. серия побед",
            format_value(player["longest_streak"])
        )

    with col2:
        st.metric(
            "Win Rate",
            format_value(player["win_rate"], "%")
        )

        st.metric(
            "Headshots",
            format_value(player["headshots"], "%")
        )

        st.metric(
            "Entry Success",
            format_value(player["entry_rate"])
        )


# ==========================================
# 5. ШАПКА ПРИЛОЖЕНИЯ
# ==========================================

st.markdown("""
<h1 style="color:#FF5500 !important;">
    🎯 FACEIT ANALYTICS
</h1>

<p>
    CS2 PLAYER STATISTICS & PERFORMANCE COMPARISON
</p>

<hr>
""", unsafe_allow_html=True)


# ==========================================
# 6. ПОИСК ИГРОКОВ
# ==========================================

st.markdown(
    '<div class="section-title">PLAYER SEARCH</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:
    nickname1 = st.text_input(
        "PLAYER 01",
        placeholder="Введите никнейм первого игрока"
    )

with col2:
    nickname2 = st.text_input(
        "PLAYER 02",
        placeholder="Введите никнейм второго игрока"
    )


search_button = st.button(
    "COMPARE PLAYERS",
    width="stretch"
)


# ==========================================
# 7. ПОЛУЧЕНИЕ ДАННЫХ
# ==========================================

if search_button:

    if not nickname1.strip() or not nickname2.strip():

        st.warning("Введите никнеймы обоих игроков.")

    else:

        with st.spinner("Connecting to FACEIT API..."):

            player1 = get_player_data(nickname1.strip())
            player2 = get_player_data(nickname2.strip())

        if player1 is None or player2 is None:

            st.error(
                "Не удалось получить данные одного или обоих игроков. "
                "Проверьте никнеймы и попробуйте снова."
            )

        else:

            st.success("PLAYER DATA LOADED SUCCESSFULLY")


            # ==================================
            # 8. ПРОФИЛИ ИГРОКОВ
            # ==================================

            st.markdown(
                '<div class="section-title">PLAYER PROFILES</div>',
                unsafe_allow_html=True
            )

            col1, col2 = st.columns(2)

            with col1:
                show_player_card(player1)

            with col2:
                show_player_card(player2)


            
            # ==================================
            # 9. СРАВНЕНИЕ ИГРОКОВ
            # ==================================

            st.markdown(
                '<div class="section-title">HEAD-TO-HEAD COMPARISON</div>',
                unsafe_allow_html=True
            )

            metrics = [
                ("ELO", "elo"),
                ("K/D", "kd"),
                ("ADR", "adr"),
                ("Win Rate", "win_rate"),
                ("Headshots", "headshots"),
                ("Entry Success", "entry_rate")
            ]

            comparison = []

            for label, key in metrics:

                value1 = player1[key]
                value2 = player2[key]

                if value1 is None or value2 is None:
                    winner = "Недостаточно данных"

                elif value1 == value2:
                    winner = "Ничья"

                elif value1 > value2:
                    winner = player1["nickname"]

                else:
                    winner = player2["nickname"]

                comparison.append({
                    "Показатель": label,
                    player1["nickname"]: format_value(value1),
                    player2["nickname"]: format_value(value2),
                    "Преимущество": winner
                })

            # Создаём таблицу
            df = pd.DataFrame(comparison)

            # Подсветка лучшего результата
            def highlight_winner(row):

                styles = pd.Series("", index=row.index)

                winner = row["Преимущество"]

                if winner == player1["nickname"]:
                    styles[player1["nickname"]] = (
                        "background-color: #1D4935; "
                        "color: #B9F6CA; "
                        "font-weight: bold;"
                    )

                elif winner == player2["nickname"]:
                    styles[player2["nickname"]] = (
                        "background-color: #1D4935; "
                        "color: #B9F6CA; "
                        "font-weight: bold;"
                    )

                return styles

            styled_df = df.style.apply(
                highlight_winner,
                axis=1
            )

            st.dataframe(
                styled_df,
                width="stretch",
                hide_index=True
            )

            st.caption(
                "🟢 Зелёным выделен игрок с лучшим значением "
                "по соответствующему показателю."
            )



# ==========================================
# 10. ПОДВАЛ
# ==========================================

st.markdown("""
<hr>

<p style="
    text-align:center;
    color:#777B85;
    font-size:12px;
">
    FACEIT ANALYTICS · EDUCATIONAL PROJECT · CS2
</p>
""", unsafe_allow_html=True)
