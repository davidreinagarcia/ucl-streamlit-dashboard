import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Champions League Web App",
    page_icon="⚽",
    layout="wide"
)

# Title of App
st.title("⚽ UEFA Champions League Web App")
st.markdown("### Web Development Lab03")

# Assignment Data 
st.header("CS 1301")
st.subheader("Team 98, Web Development - Section C")
st.subheader("NAMAN VYAS, DAVID REINA GARCIA")

st.markdown("---")

# Introduction
st.write("""
Welcome to our **UEFA Champions League Explorer**! 🏆 

This web application provides data of the UEFA Champions League, 
powered by real-time data from the football-data.org API. Navigate between the pages using the 
sidebar to the left to explore different features.
""")

# API Notice because of the 10 calls per minute constraint 
st.warning("""
⚠️ **Important Note:** This app uses the football-data.org API with a free tier account
that sadly has a limit of **10 API calls per minute**. While this constraint is unfortunate,
we have chosen this API because of its unique real-time update capabilities, so the 10 searches
limit is a constraint we are willing to take. If you experience any loading issues or errors, 
please wait a minute before refreshing or trying again. The app may take a few seconds to load data 
on the first visit as it fetches information from the API.
""")

st.markdown("### 📋 Pages Description:")

# Page descriptions - I added the Coming soon part but ofc you can modify it
#as you wish later
st.markdown("""
1. **⚽ Champions League Explorer**: Your complete guide to the Champions League! Browse through 
   current standings, explore all participating teams, dive into detailed squad information, and 
   view match results and fixtures. 📊🏆

2. **⚔️ Team Comparison**: Compare any two Champions League teams head-to-head! 📈🎯

3. **🤖 [Coming Soon] LLM Analysis**: Advanced AI-powered insights using Google Gemini to analyze 
   and generate specialized commentary about team performance, tactical analysis, and match predictions 
   based on real-time Champions League data. (Part II) 

4. **💬 [Coming Soon] Champions League Chatbot**: Interactive AI chatbot with deep knowledge of the 
   Champions League. Ask questions about teams, players, statistics, and get intelligent responses 
   powered by Google Gemini with conversational memory. (Part II)
""")






# Footer - I thought it would be cool to add one :D
st.markdown("---")
st.caption("⚽ Data provided by football-data.org API | UEFA Champions League 2024/25 Season")
st.caption("⏱️ API Rate Limit: 10 calls per minute (free tier)")

