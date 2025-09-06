# app.py
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"  # change to deployed backend later

st.set_page_config(page_title="🌱 Smart Farming Assistant", layout="wide")

st.title("🌱 Smart Farming Assistant")
st.markdown("Get crop recommendations, fertilizer suggestions, and chat with the assistant.")

# Sidebar navigation
choice = st.sidebar.radio("Go to", ["Crop Recommendation", "Fertilizer Suggestion", "Chatbot"])

# ---------- Crop Recommendation ----------
if choice == "Crop Recommendation":
    st.subheader("Crop Recommendation")
    N = st.number_input("Nitrogen (N)", 0, 200, 90)
    P = st.number_input("Phosphorus (P)", 0, 200, 42)
    K = st.number_input("Potassium (K)", 0, 200, 43)
    temp = st.number_input("Temperature (°C)", 0.0, 50.0, 22.0)
    humidity = st.number_input("Humidity (%)", 0.0, 100.0, 80.0)
    ph = st.number_input("pH Value", 0.0, 14.0, 6.5)
    rainfall = st.number_input("Rainfall (mm)", 0.0, 500.0, 200.0)

    if st.button("Recommend Crop"):
        data = {
            "N": N, "P": P, "K": K,
            "temperature": temp,
            "humidity": humidity,
            "ph": ph,
            "rainfall": rainfall
        }
        res = requests.post(f"{API_URL}/predict/crop", json=data)
        if res.status_code == 200:
            st.success(f"Recommended Crop: **{res.json()['recommended_crop']}**")
        else:
            st.error("Something went wrong!")

# ---------- Fertilizer Suggestion ----------
elif choice == "Fertilizer Suggestion":
    st.subheader("Fertilizer Suggestion")
    temp = st.number_input("Temperature (°C)", 0.0, 50.0, 26.0)
    humidity = st.number_input("Humidity (%)", 0.0, 100.0, 52.0)
    moisture = st.number_input("Moisture (%)", 0.0, 100.0, 38.0)

    soil_type = st.selectbox("Soil Type", ["Sandy", "Loamy", "Black"])
    crop_type = st.selectbox("Crop Type", ["Rice", "Maize"])

    # one-hot encoding
    soil_map = {"Sandy": [1,0,0], "Loamy": [0,1,0], "Black": [0,0,1]}
    crop_map = {"Rice": [1,0], "Maize": [0,1]}

    if st.button("Suggest Fertilizer"):
        data = {
            "Temparature": temp,
            "Humidity": humidity,
            "Moisture": moisture,
            "Soil_Type_Sandy": soil_map[soil_type][0],
            "Soil_Type_Loamy": soil_map[soil_type][1],
            "Soil_Type_Black": soil_map[soil_type][2],
            "Crop_Type_Rice": crop_map[crop_type][0],
            "Crop_Type_Maize": crop_map[crop_type][1]
        }
        res = requests.post(f"{API_URL}/predict/fertilizer", json=data)
        if res.status_code == 200:
            st.success(f"Recommended Fertilizer: **{res.json()['recommended_fertilizer']}**")
        else:
            st.error("Something went wrong!")

# ---------- Chatbot ----------
elif choice == "Chatbot":
    st.subheader("Chat with Farming Assistant")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    user_input = st.text_input("You:", "")

    if st.button("Send") and user_input.strip() != "":
        data = {"query": user_input}
        res = requests.post(f"{API_URL}/chat", json=data)
        if res.status_code == 200:
            bot_reply = res.json()["response"]
            st.session_state.chat_history.append(("You", user_input))
            st.session_state.chat_history.append(("Bot", bot_reply))
        else:
            st.error("Error contacting chatbot API")

    # Display chat
    for sender, msg in st.session_state.chat_history:
        if sender == "You":
            st.markdown(f"**🧑 You:** {msg}")
        else:
            st.markdown(f"**🤖 Bot:** {msg}")
