import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px #make sure you download the plotly module since we need it for our custom graphs


# Page configuration
st.set_page_config(page_title="Team Comparison", page_icon="⚔️", layout="wide")

# API Configuration
API_KEY = st.secrets["footiekey"]
BASE_URL = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": API_KEY}
CL_ID = 2001

st.title("⚔️ Champions League Team Comparison")
st.markdown("### Compare two teams head-to-head to see who has the edge!")
st.markdown("---")

# Helper function to fetch data, same as in the previous page, super useful imo
def fetch_data(endpoint):
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS)
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 429:
            st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
            return None
        else:
            st.error(f"Error fetching data: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

# Fetch teams and standings data
with st.spinner("Loading Champions League data..."):
    teams_data = fetch_data(f"competitions/{CL_ID}/teams")
    standings_data = fetch_data(f"competitions/{CL_ID}/standings")
    matches_data = fetch_data(f"competitions/{CL_ID}/matches")

if not teams_data:
    st.error("Unable to load teams data. Please check your API key and ensure it's correctly set.")
    st.stop()

teams = teams_data.get("teams", [])
team_names = sorted([team.get("name") for team in teams])

# Team selection
st.subheader("🎯 Select Teams to Compare")
col1, col2 = st.columns(2)

with col1:
    team1_name = st.selectbox("Select Team 1:", team_names, key="team1")
with col2:
    team2_name = st.selectbox("Select Team 2:", team_names, key="team2", index=min(1, len(team_names)-1))

# Find selected teams
team1 = next((team for team in teams if team.get("name") == team1_name), None)
team2 = next((team for team in teams if team.get("name") == team2_name), None)

if team1 and team2 and team1_name != team2_name:
    st.markdown("---")
    
    # Get team IDs
    team1_id = team1.get("id")
    team2_id = team2.get("id")
    
    # Display team headers with crests from API
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"## 🔵 {team1_name}")
        crest1 = team1.get('crest')
        if crest1:
            st.image(crest1, width=150)
    with col2:
        st.markdown(f"## 🔴 {team2_name}")
        crest2 = team2.get('crest')
        if crest2:
            st.image(crest2, width=150)
    
    st.markdown("---")
    
    # Get standings information for both teams
    team1_standing = None
    team2_standing = None
    
    if standings_data:
        standings = standings_data.get("standings", [])
        if standings:
            table = standings[0].get("table", [])
            for entry in table:
                if entry.get("team", {}).get("id") == team1_id:
                    team1_standing = entry
                if entry.get("team", {}).get("id") == team2_id:
                    team2_standing = entry
    
    # Section 1: Current Standing Comparison
    st.subheader("📊 Current Season Performance")
    
    if team1_standing and team2_standing:
        col1, col2, col3 = st.columns([5, 1, 5])
        
        with col1:
            st.markdown(f"### {team1_name}")
            st.metric("Position", f"#{team1_standing.get('position')}")
            st.metric("Points", team1_standing.get("points"))
            st.metric("Matches Played", team1_standing.get("playedGames"))
            st.metric("Won", team1_standing.get("won"), delta=None)
            st.metric("Draw", team1_standing.get("draw"), delta=None)
            st.metric("Lost", team1_standing.get("lost"), delta=None)
        
        with col2:
            st.markdown("### VS")
            st.markdown("<br>" * 5, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"### {team2_name}")
            st.metric("Position", f"#{team2_standing.get('position')}")
            st.metric("Points", team2_standing.get("points"))
            st.metric("Matches Played", team2_standing.get("playedGames"))
            st.metric("Won", team2_standing.get("won"), delta=None)
            st.metric("Draw", team2_standing.get("draw"), delta=None)
            st.metric("Lost", team2_standing.get("lost"), delta=None)
        
        st.markdown("---")
        
        # Create comparison charts
        st.subheader("📈 Visual Comparison")
        
        # Chart 1: Points, Wins, Draws, Losses
        tab1, tab2, tab3 = st.tabs(["📊 Performance Stats", "⚽ Goal Statistics", "🎯 Form Analysis"])
        
        with tab1:
            # Bar chart comparing key stats
            stats_comparison = pd.DataFrame({
                'Category': ['Points', 'Wins', 'Draws', 'Losses'],
                team1_name: [
                    team1_standing.get("points"),
                    team1_standing.get("won"),
                    team1_standing.get("draw"),
                    team1_standing.get("lost")
                ],
                team2_name: [
                    team2_standing.get("points"),
                    team2_standing.get("won"),
                    team2_standing.get("draw"),
                    team2_standing.get("lost")
                ]
            })
            
            fig1 = go.Figure()
            fig1.add_trace(go.Bar(
                name=team1_name,
                x=stats_comparison['Category'],
                y=stats_comparison[team1_name],
                marker_color='#3498db',
                text=stats_comparison[team1_name],
                textposition='outside'
            ))
            fig1.add_trace(go.Bar(
                name=team2_name,
                x=stats_comparison['Category'],
                y=stats_comparison[team2_name],
                marker_color='#e74c3c',
                text=stats_comparison[team2_name],
                textposition='outside'
            ))
            fig1.update_layout(
                title="Performance Comparison",
                xaxis_title="Category",
                yaxis_title="Count",
                barmode='group',
                height=400
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with tab2:
            # Goals comparison
            goals_comparison = pd.DataFrame({
                'Category': ['Goals For', 'Goals Against', 'Goal Difference'],
                team1_name: [
                    team1_standing.get("goalsFor"),
                    team1_standing.get("goalsAgainst"),
                    team1_standing.get("goalDifference")
                ],
                team2_name: [
                    team2_standing.get("goalsFor"),
                    team2_standing.get("goalsAgainst"),
                    team2_standing.get("goalDifference")
                ]
            })

            #Here's where the plotly things come into play
            
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                name=team1_name,
                x=goals_comparison['Category'],
                y=goals_comparison[team1_name],
                marker_color='#3498db',
                text=goals_comparison[team1_name],
                textposition='outside'
            ))
            fig2.add_trace(go.Bar(
                name=team2_name,
                x=goals_comparison['Category'],
                y=goals_comparison[team2_name],
                marker_color='#e74c3c',
                text=goals_comparison[team2_name],
                textposition='outside'
            ))
            fig2.update_layout(
                title="Goal Statistics Comparison",
                xaxis_title="Category",
                yaxis_title="Goals",
                barmode='group',
                height=400
            )
            st.plotly_chart(fig2, use_container_width=True)
            
            # Additional goal metrics
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"#### {team1_name}")
                goals_per_game_1 = team1_standing.get("goalsFor") / max(team1_standing.get("playedGames"), 1)
                st.metric("⚽ Goals per Game", f"{goals_per_game_1:.2f}")
                conceded_per_game_1 = team1_standing.get("goalsAgainst") / max(team1_standing.get("playedGames"), 1)
                st.metric("🥅 Conceded per Game", f"{conceded_per_game_1:.2f}")
            
            with col2:
                st.markdown(f"#### {team2_name}")
                goals_per_game_2 = team2_standing.get("goalsFor") / max(team2_standing.get("playedGames"), 1)
                st.metric("⚽ Goals per Game", f"{goals_per_game_2:.2f}")
                conceded_per_game_2 = team2_standing.get("goalsAgainst") / max(team2_standing.get("playedGames"), 1)
                st.metric("🥅 Conceded per Game", f"{conceded_per_game_2:.2f}")
        
        with tab3:
            # Form analysis (recent matches)
            if matches_data:
                matches = matches_data.get("matches", [])
                finished_matches = [m for m in matches if m.get("status") == "FINISHED"]
                
                # Get last 5 matches for each team
                team1_matches = []
                team2_matches = []
                
                for match in reversed(finished_matches):
                    home_team_id = match.get("homeTeam", {}).get("id")
                    away_team_id = match.get("awayTeam", {}).get("id")
                    
                    if home_team_id == team1_id or away_team_id == team1_id:
                        if len(team1_matches) < 5:
                            team1_matches.append(match)
                    
                    if home_team_id == team2_id or away_team_id == team2_id:
                        if len(team2_matches) < 5:
                            team2_matches.append(match)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"#### {team1_name} - Last 5 Matches")
                    form_string_1 = ""
                    for match in team1_matches:
                        home_id = match.get("homeTeam", {}).get("id")
                        home_score = match.get("score", {}).get("fullTime", {}).get("home", 0)
                        away_score = match.get("score", {}).get("fullTime", {}).get("away", 0)
                        
                        if home_id == team1_id:
                            result = "W" if home_score > away_score else ("D" if home_score == away_score else "L")
                        else:
                            result = "W" if away_score > home_score else ("D" if away_score == home_score else "L")
                        
                        form_string_1 += result + " "
                        
                        # Display match details
                        opponent = match.get("awayTeam", {}).get("name") if home_id == team1_id else match.get("homeTeam", {}).get("name")
                        emoji = "✅" if result == "W" else ("⚖️" if result == "D" else "❌")
                        st.write(f"{emoji} vs {opponent}: {home_score}-{away_score}")
                    
                    st.markdown(f"**Form: {form_string_1.strip()}**")
                
                with col2:
                    st.markdown(f"#### {team2_name} - Last 5 Matches")
                    form_string_2 = ""
                    for match in team2_matches:
                        home_id = match.get("homeTeam", {}).get("id")
                        home_score = match.get("score", {}).get("fullTime", {}).get("home", 0)
                        away_score = match.get("score", {}).get("fullTime", {}).get("away", 0)
                        
                        if home_id == team2_id:
                            result = "W" if home_score > away_score else ("D" if home_score == away_score else "L")
                        else:
                            result = "W" if away_score > home_score else ("D" if away_score == home_score else "L")
                        
                        form_string_2 += result + " "
                        
                        # Display match details
                        opponent = match.get("awayTeam", {}).get("name") if home_id == team2_id else match.get("homeTeam", {}).get("name")
                        emoji = "✅" if result == "W" else ("⚖️" if result == "D" else "❌")
                        st.write(f"{emoji} vs {opponent}: {home_score}-{away_score}")
                    
                    st.markdown(f"**Form: {form_string_2.strip()}**")
        
        st.markdown("---")
        
    
    # Head-to-head history
    st.subheader("📜 Head-to-Head History")
    
    if matches_data:
        h2h_matches = []
        for match in matches_data.get("matches", []):
            home_id = match.get("homeTeam", {}).get("id")
            away_id = match.get("awayTeam", {}).get("id")
            
            if (home_id == team1_id and away_id == team2_id) or (home_id == team2_id and away_id == team1_id):
                h2h_matches.append(match)
        
        if h2h_matches:
            st.write(f"Found {len(h2h_matches)} match(es) between these teams this season:")
            
            for match in h2h_matches:
                status = match.get("status")
                home_team = match.get("homeTeam", {}).get("name")
                away_team = match.get("awayTeam", {}).get("name")
                
                if status == "FINISHED":
                    home_score = match.get("score", {}).get("fullTime", {}).get("home", 0)
                    away_score = match.get("score", {}).get("fullTime", {}).get("away", 0)
                    
                    col1, col2, col3 = st.columns([2, 1, 2])
                    with col1:
                        st.markdown(f"**{home_team}**")
                    with col2:
                        st.markdown(f"### {home_score} - {away_score}")
                    with col3:
                        st.markdown(f"**{away_team}**")
                else:
                    st.info(f"Upcoming: {home_team} vs {away_team}")
        else:
            st.info("These teams haven't played against each other this season yet.")

elif team1_name == team2_name:
    st.warning("⚠️ Please select two different teams to compare!")

# Footer
st.markdown("---")
st.caption("⚽ Data provided by football-data.org | UEFA Champions League 2024/25")

