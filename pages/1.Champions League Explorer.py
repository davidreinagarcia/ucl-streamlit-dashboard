import streamlit as st
import requests
import pandas as pd #make sure you got pandas since we need it for the data manipulation
from datetime import datetime

#Let's write all we do on the # so we know what is what!!

# Page configuration
st.set_page_config(page_title="Champions League Explorer", page_icon="⚽", layout="wide")

# API Configuration
API_KEY = st.secrets["footiekey"]
BASE_URL = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": API_KEY}

# Champions League Competition ID
CL_ID = 2001

st.title("⚽ UEFA Champions League Explorer")
st.markdown("---")

# Sidebar for navigation
st.sidebar.header("🔍 Explore")
section = st.sidebar.radio(
    "Choose a section:",
    ["📊 Standings", "🏆 Teams Overview", "👥 Team Details", "📈 Match Statistics"]
)

# Helper function to fetch data so we dont have to write a separate function at each time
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

# Section 1: Standings
if section == "📊 Standings":
    st.header("📊 Current Standings")
    st.write("View the latest UEFA Champions League standings and team performance.")
    
    with st.spinner("Loading standings..."):
        standings_data = fetch_data(f"competitions/{CL_ID}/standings")
    
    if standings_data:
        standings = standings_data.get("standings", [])
        
        if standings:
            # Get the main standings table
            main_standings = standings[0].get("table", [])
            
            if main_standings:
                # Create DataFrame
                df_data = []
                for team in main_standings:
                    df_data.append({
                        "Pos": team.get("position"),
                        "Team": team.get("team", {}).get("name"),
                        "P": team.get("playedGames"),
                        "W": team.get("won"),
                        "D": team.get("draw"),
                        "L": team.get("lost"),
                        "GF": team.get("goalsFor"),
                        "GA": team.get("goalsAgainst"),
                        "GD": team.get("goalDifference"),
                        "Pts": team.get("points")
                    })
                
                df = pd.DataFrame(df_data)
                
                # Display with styling
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Cool "top 3" things that I found
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("🥇 Leader", df.iloc[0]["Team"], f"{df.iloc[0]['Pts']} pts")
                with col2:
                    top_scorer_team = df.loc[df["GF"].idxmax()]
                    st.metric("⚽ Most Goals", top_scorer_team["Team"], f"{top_scorer_team['GF']} goals")
                with col3:
                    best_defense_team = df.loc[df["GA"].idxmin()]
                    st.metric("🛡️ Best Defense", best_defense_team["Team"], f"{best_defense_team['GA']} conceded")
                
                # Display competition emblem
                st.markdown("---")
                competition_emblem = standings_data.get("competition", {}).get("emblem")
                if competition_emblem:
                    col1, col2, col3 = st.columns([1, 1, 1])
                    with col2:
                        st.image(competition_emblem, width=200, caption="UEFA Champions League")
            else:
                st.warning("No standings data available yet.")
        else:
            st.warning("Standings information not available.")

# Section 2: Teams Overview
elif section == "🏆 Teams Overview":
    st.header("🏆 All Champions League Teams")
    st.write("Explore all teams competing in the UEFA Champions League this season.")
    
    with st.spinner("Loading teams..."):
        teams_data = fetch_data(f"competitions/{CL_ID}/teams")
    
    if teams_data:
        teams = teams_data.get("teams", [])
        
        if teams:
            st.subheader(f"Total Teams: {len(teams)}")
            
            # Search functionality
            search_term = st.text_input("🔎 Search for a team:", placeholder="e.g., Real Madrid, Barcelona...")
            
            # Filter teams
            filtered_teams = teams
            if search_term:
                filtered_teams = [team for team in teams if search_term.lower() in team.get("name", "").lower()]
            
            # Display teams in a grid
            cols_per_row = 3
            for i in range(0, len(filtered_teams), cols_per_row):
                cols = st.columns(cols_per_row)
                for j, col in enumerate(cols):
                    if i + j < len(filtered_teams):
                        team = filtered_teams[i + j]
                        with col:
                            with st.container():
                                st.markdown(f"### {team.get('name')}")
                                
                                # Display team crest from API
                                crest_url = team.get('crest')
                                if crest_url:
                                    st.image(crest_url, width=100)
                                
                                st.write(f"**🏗️ Founded:** {team.get('founded', 'N/A')}")
                                st.write(f"**🏟️ Stadium:** {team.get('venue', 'N/A')}")
                                st.write(f"**🌍 Country:** {team.get('area', {}).get('name', 'N/A')}")
                                st.write(f"**🎨 Colors:** {team.get('clubColors', 'N/A')}")
                                
                                
                                st.markdown("---")
        else:
            st.warning("No teams data available.")

# Section 3: Team Details
elif section == "👥 Team Details":
    st.header("👥 Detailed Team Information")
    st.write("Get in-depth information about a specific team, including squad details.")
    
    # First, get all teams
    with st.spinner("Loading teams..."):
        teams_data = fetch_data(f"competitions/{CL_ID}/teams")
    
    if teams_data:
        teams = teams_data.get("teams", [])
        
        if teams:
            # Create a selectbox for team selection
            team_names = sorted([team.get("name") for team in teams])
            selected_team_name = st.selectbox("Select a team:", team_names)
            
            # Find the selected team
            selected_team = next((team for team in teams if team.get("name") == selected_team_name), None)
            
            if selected_team:
                team_id = selected_team.get("id")
                
                # Display team info
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.markdown("### 📋 Team Info")
                    # Display team crest from API
                    crest_url = selected_team.get('crest')
                    if crest_url:
                        st.image(crest_url, width=200)
                    
                with col2:
                    st.markdown(f"### {selected_team.get('name')}")
                    st.write(f"**🏟️ Stadium:** {selected_team.get('venue', 'N/A')}")
                    st.write(f"**📍 Location:** {selected_team.get('address', 'N/A')}")
                    st.write(f"**🌍 Country:** {selected_team.get('area', {}).get('name', 'N/A')}")
                    st.write(f"**📅 Founded:** {selected_team.get('founded', 'N/A')}")
                    st.write(f"**🎨 Club Colors:** {selected_team.get('clubColors', 'N/A')}")
                    
                    if selected_team.get('website'):
                        st.markdown(f"**🔗 [Official Website]({selected_team.get('website')})**")
                
                st.markdown("---")
                
                # Fetch squad information
                st.subheader("👥 Squad")
                with st.spinner("Loading squad details..."):
                    team_details = fetch_data(f"teams/{team_id}")
                
                if team_details:
                    squad = team_details.get("squad", [])
                    
                    if squad:
                        # Filter by position
                        position_filter = st.multiselect(
                            "Filter by position:",
                            ["Goalkeeper", "Defence", "Midfield", "Offence"],
                            default=["Goalkeeper", "Defence", "Midfield", "Offence"]
                        )
                        
                        # Create squad dataframe
                        squad_data = []
                        for player in squad:
                            position = player.get("position")
                            if position in position_filter:
                                squad_data.append({
                                    "Name": player.get("name"),
                                    "Position": position,
                                    "Nationality": player.get("nationality"),
                                    "Age": player.get("dateOfBirth", "N/A")
                                })
                        
                        if squad_data:
                            df_squad = pd.DataFrame(squad_data)
                            st.dataframe(df_squad, use_container_width=True, hide_index=True)
                            
                            # Squad statistics
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                goalkeepers = sum(1 for p in squad if p.get("position") == "Goalkeeper")
                                st.metric("🧤 Goalkeepers", goalkeepers)
                            with col2:
                                defenders = sum(1 for p in squad if p.get("position") == "Defence")
                                st.metric("🛡️ Defenders", defenders)
                            with col3:
                                midfielders = sum(1 for p in squad if p.get("position") == "Midfield")
                                st.metric("⚙️ Midfielders", midfielders)
                            with col4:
                                attackers = sum(1 for p in squad if p.get("position") == "Offence")
                                st.metric("⚡ Attackers", attackers)
                        else:
                            st.info("No players match the selected filters.")
                    else:
                        st.warning("Squad information not available.")

# Section 4: Match Statistics
elif section == "📈 Match Statistics":
    st.header("📈 Match Results & Fixtures")
    st.write("View recent matches and upcoming fixtures in the Champions League.")
    
    # Date filter
    match_status = st.radio(
        "Show matches:",
        ["Recent Matches", "Upcoming Fixtures", "All Matches"],
        horizontal=True
    )
    
    with st.spinner("Loading matches..."):
        matches_data = fetch_data(f"competitions/{CL_ID}/matches")
    
    if matches_data:
        matches = matches_data.get("matches", [])
        
        if matches:
            # Filter by status
            if match_status == "Recent Matches":
                matches = [m for m in matches if m.get("status") == "FINISHED"]
            elif match_status == "Upcoming Fixtures":
                matches = [m for m in matches if m.get("status") in ["SCHEDULED", "TIMED"]]
            
            st.subheader(f"Total Matches: {len(matches)}")
            
            # Display matches
            for match in matches[:20]:  # Show first 20 matches
                home_team = match.get("homeTeam", {}).get("name", "Unknown")
                away_team = match.get("awayTeam", {}).get("name", "Unknown")
                match_date = match.get("utcDate", "")
                status = match.get("status")
                
                col1, col2, col3 = st.columns([2, 1, 2])
                
                with col1:
                    st.markdown(f"**{home_team}** 🏠")
                
                with col2:
                    if status == "FINISHED":
                        score = match.get("score", {})
                        home_score = score.get("fullTime", {}).get("home", 0)
                        away_score = score.get("fullTime", {}).get("away", 0)
                        st.markdown(f"### {home_score} - {away_score}")
                    else:
                        if match_date:
                            try:
                                date_obj = datetime.fromisoformat(match_date.replace('Z', '+00:00'))
                                st.markdown(f"**{date_obj.strftime('%b %d, %H:%M')}**")
                            except:
                                st.markdown("**TBD**")
                        else:
                            st.markdown("**TBD**")
                
                with col3:
                    st.markdown(f"**{away_team}** ✈️")
                
            
        else:
            st.warning("No matches data available.")

# Footer
st.markdown("---")
st.caption("⚽ Data provided by football-data.org | UEFA Champions League 2024/25")
