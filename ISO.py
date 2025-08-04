import streamlit as st
import statsapi
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="MLB Batter ISO Tracker", layout="centered")

# -------------------
# 🔍 Get Player ID
# -------------------
def get_player_id(player_name):
    results = statsapi.lookup_player(player_name)
    if results:
        return results[0]['id'], results[0]['fullName']
    return None, None

# -------------------
# 📊 Get ISO Data
# -------------------
def get_game_logs(player_id, num_games):
    data = statsapi.player_stat_data(player_id, group="hitting", type="gameLog")
    logs = data.get("stats", [])
    
    if not logs:
        return pd.DataFrame()
    
    df = pd.DataFrame(logs)
    df = df.head(num_games)

    df['AB'] = df['ab'].astype(int)
    df['H'] = df['hits'].astype(int)
    df['2B'] = df['doubles'].astype(int)
    df['3B'] = df['triples'].astype(int)
    df['HR'] = df['homeRuns'].astype(int)
    df['1B'] = df['H'] - (df['2B'] + df['3B'] + df['HR'])
    df['TB'] = df['1B'] + 2*df['2B'] + 3*df['3B'] + 4*df['HR']

    df['SLG'] = df['TB'] / df['AB']
    df['AVG'] = df['H'] / df['AB']
    df['ISO'] = df['SLG'] - df['AVG']
    
    df['gameDate'] = pd.to_datetime(df['gameDate']).dt.date
    df = df[['gameDate', 'AB', 'H', '1B', '2B', '3B', 'HR', 'TB', 'SLG', 'AVG', 'ISO']]
    
    return df

# -------------------
# 🚀 Streamlit UI
# -------------------
st.title("⚾ MLB Batter ISO Tracker")
st.markdown("Calculate a batter's **Isolated Power (ISO)** over their last 3, 5, and 10 games.")

player_name = st.text_input("Enter player name (e.g., Aaron Judge)")

if st.button("Get ISO"):
    player_id, full_name = get_player_id(player_name)

    if player_id:
        st.subheader(f"📌 Stats for: {full_name}")

        df_10 = get_game_logs(player_id, 10)

        if df_10.empty:
            st.error("No game log data found.")
        else:
            iso_3 = round(df_10.head(3)['ISO'].mean(), 3)
            iso_5 = round(df_10.head(5)['ISO'].mean(), 3)
            iso_10 = round(df_10['ISO'].mean(), 3)

            st.metric("ISO (Last 3 Games)", iso_3)
            st.metric("ISO (Last 5 Games)", iso_5)
            st.metric("ISO (Last 10 Games)", iso_10)

            st.markdown("### 📅 Game Log (Last 10 Games)")
            st.dataframe(df_10, use_container_width=True)

            st.markdown("### 📈 ISO per Game")
            fig, ax = plt.subplots()
            ax.bar(df_10['gameDate'].astype(str), df_10['ISO'], width=0.5)
            ax.set_ylabel("ISO")
            ax.set_xlabel("Game Date")
            ax.set_title(f"{full_name} - ISO by Game")
            plt.xticks(rotation=45, ha='right')
            st.pyplot(fig)

    else:
        st.error("Player not found. Try entering a full name (e.g., Mookie Betts).")
