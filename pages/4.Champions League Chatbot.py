import google.generativeai as genai
import os
import streamlit as st
import requests
import json

genai.configure(api_key=st.secrets["Geminikey"])
API_KEY = st.secrets["footiekey"]
BASE_URL = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": API_KEY}
CL_ID = 2001
try:
    response = requests.get(f"{BASE_URL}/competitions/{CL_ID}/teams/", headers=HEADERS) 
    if response.status_code == 429:
        st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
    teaminfo = response.json()
    response1 = requests.get(f"{BASE_URL}/competitions/{CL_ID}/standings/", headers=HEADERS)
    if response1.status_code == 429:
        st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
    standingsinfo = response1.json()
    standings_info_str= json.dumps(standingsinfo)
    response2 = requests.get(f"{BASE_URL}/competitions/{CL_ID}/matches/", headers=HEADERS)
    if response2.status_code == 429:
        st.error("⚠️ API rate limit reached (10 calls/minute). Please wait a moment and try again.")
    matchesinfo = response2.json()
    matches_info_str = json.dumps(matchesinfo)
except keyError:
    st.error ("Error accessing API data")
except Exception as e:
    st.error(f"Error: {str(e)}")
    st.stop()
##st.write(teaminfo)
team_data_str = json.dumps(teaminfo)
if "gemini_model" not in st.session_state:
    st.session_state["gemini_model"] = "gemini-2.5-flash" #initializing gemini in session state 

if "messages" not in st.session_state:
    st.session_state.messages = []  # initialize message history in session state

st.title("UEFA Champions League Expert Chatbot")
st.markdown("Ask our chatbot a question about football, or just discuss football with it.")

# Displays the chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
chatPrompt = st.chat_input("Ask a question...")#Prompts for user input

if chatPrompt:# if user input, rest of the code executes
    #Display and save the User message
    st.session_state.messages.append({"role": "user", "content": chatPrompt})
    with st.chat_message("user"):
        st.markdown(chatPrompt)

    with st.chat_message("assistant"):
        # instructions for gemini
        model = genai.GenerativeModel(
            model_name=st.session_state["gemini_model"],
            system_instruction=f"""You are a helpful chatbot that specializes in answering questions and discussing football, specifically the UEFA Champions League.Use the specific football data passed on to you in {team_data_str}, {standings_info_str} and {matches_info_str}. If you are not able to access the specific data that was attempted to be passed, please indicate as such."
        """)

        # user message is added to gemini chat history
        gemini_history = []
        for msg in st.session_state.messages:
            role = "model" if msg["role"] == "assistant" else "user"
            gemini_history.append({"role": role, "parts": [msg["content"]]})

        try:
            chat = model.start_chat(history=gemini_history[:-1]) # Load history excluding the latest prompt
            response = chat.send_message(chatPrompt) # Send latest prompt to gemini
            
            assistant_message = response.text
            
            # Display gemini response
            st.markdown(assistant_message)
            
            st.session_state.messages.append({"role": "assistant", "content": assistant_message})# gemini message is added to history
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.info(f" Something went wrong with our football chatbot, please try again later")
