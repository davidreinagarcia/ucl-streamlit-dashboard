
import google.generativeai as genai
import os
import streamlit as st
import requests
import json
# The purpose of this page is for the user to select 2 teams, and then have the AI analyse the matchup between the two teams and the predict the winner
genai.configure(api_key=st.secrets["Geminikey"])

st.title("⚽ Match Predictor")
st.markdown("Get a real-time analysis of what team will have the edge in a match and why")
st.markdown("---")
# Information for the football API
API_KEY = st.secrets["footiekey"]
BASE_URL = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": API_KEY}
CL_ID = 2001
# Configuring Gemini 
model = genai.GenerativeModel(
    "gemini-2.5-flash",
    system_instruction="You are a sharp football analyst. Compare the two teams and predict who has the edge today. Always give a clear winner + confidence percentage."
)
try:
    response = requests.get(f"{BASE_URL}/competitions/{CL_ID}/teams/", headers=HEADERS)
    if response.status_code == 429:
        st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
    v = response.json()# v is the information for all the teams
    ##st.write (v)
    response1 = requests.get(f"{BASE_URL}/competitions/{CL_ID}/standings/", headers=HEADERS)
    if response1.status_code == 429:
        st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
    c = response1.json()
    ##st.write (c)
    names = [] #names is a list of the team names retrieved from the football API, will use them in selectbox
    for team in v["teams"]:
        names.append (team["name"])
    box1 = st.selectbox("Select team 1", names)
    box2 = st.selectbox("Select team 2", names)
except Exception as e:
    st.error(f"Error: {str(e)}")
    st.stop()
# setting two variables to the id's of the teams provided by the user
team1id = None
team2id = None
# retreiving ID's from API from name
for team in v["teams"]:
    if team["name"] == box1:
        team1id = team["id"]
    if team["name"] == box2:
        team2id = team["id"]
#retrieving team match information stats from ID's (I probably could've made/used a helper function but I just did it this way in the moment and it works
team1stats = requests.get(f"{BASE_URL}/teams/{team1id}/matches/", headers=HEADERS)
team2stats = requests.get(f"{BASE_URL}/teams/{team2id}/matches/", headers=HEADERS)
#hm and aw are the json dictionaries
hm = team1stats.json()
aw = team2stats.json()

if box1 == box2:
    st.warning("Must have 2 different teams selected")
else:
    with st.spinner("Generating your response...please be patient!"):
        prompt = f"""
        I have data for two teams:
        - Team 1: {box1} (ID: {team1id})
        - Team 2: {box2} (ID: {team2id})
        as well as the Champions League standings:
        -{c}

        The latest match data for {box1}: {hm}
        The latest match data for {box2}: {aw}

        Based on this data, who would win if these two teams played today? 
        Provide a clear prediction with a confidence percentage and explain why. 
        Be sure to use the specific data provided in your reasoning.
        """
        #Google gemini reads the match information of the two teams and comes up with a prediction, using the specific numbers in the API.
        #Google gemini sometimes doesn't read data passed to it from the football API but instead the internet. To determine whether or not its reading from the api is to ask it the id of specific things
    
        response = model.generate_content(prompt)
    st.success(f"### {box1}  vs  {box2}")
    st.markdown(response.text)

