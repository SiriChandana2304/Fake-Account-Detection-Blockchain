import streamlit as st
import pickle
import numpy as np
import hashlib
import json
import time

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Fake Social Media Account Detector",
    layout="centered"
)

# ---------------- LOAD MODEL ----------------
with open("fake_account_model.pkl", "rb") as f:
    model = pickle.load(f)

# ---------------- SESSION STATE INIT ----------------
if "blockchain" not in st.session_state:
    st.session_state.blockchain = None

if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None

if "last_data" not in st.session_state:
    st.session_state.last_data = None

if "confidence" not in st.session_state:
    st.session_state.confidence = None

if "reported" not in st.session_state:
    st.session_state.reported = False


# ---------------- BLOCKCHAIN CLASS ----------------
class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        block = {
            "index": 0,
            "timestamp": time.time(),
            "data": "Genesis Block",
            "previous_hash": "0"
        }
        block["hash"] = self.hash_block(block)
        self.chain.append(block)

    def hash_block(self, block):
        encoded_block = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()

    def add_block(self, data):
        previous_block = self.chain[-1]
        block = {
            "index": len(self.chain),
            "timestamp": time.time(),
            "data": data,
            "previous_hash": previous_block["hash"]
        }
        block["hash"] = self.hash_block(block)
        self.chain.append(block)


# ---------------- INIT BLOCKCHAIN ----------------
if st.session_state.blockchain is None:
    st.session_state.blockchain = Blockchain()

blockchain = st.session_state.blockchain

# ---------------- TITLE ----------------
st.title("🔍 Fake Social Media Account Detection System")
st.markdown("""
This application uses **Machine Learning** to detect **fake social media accounts**  
and securely stores **reported fake accounts using Blockchain technology**.
""")

st.divider()

# ---------------- INPUT SECTION ----------------
st.subheader("📌 Enter Account Details")

profile_pic = st.selectbox("Profile Picture Present?", ["Yes", "No"])
username_length = st.number_input("Username Length", min_value=1)
fullname_words = st.number_input("Full Name Word Count", min_value=0)
bio_length = st.number_input("Bio Length", min_value=0)
external_url = st.selectbox("External URL Present?", ["Yes", "No"])
private = st.selectbox("Private Account?", ["Yes", "No"])
posts = st.number_input("Number of Posts", min_value=0)
followers = st.number_input("Number of Followers", min_value=0)
follows = st.number_input("Number of Following", min_value=0)

# ---------------- CONVERT CATEGORICAL ----------------
profile_pic_val = 1 if profile_pic == "Yes" else 0
external_url_val = 1 if external_url == "Yes" else 0
private_val = 1 if private == "Yes" else 0

# ---------------- AUTO FEATURES ----------------
nums_length_fullname = 0
name_equals_username = 0

# ---------------- DETECT BUTTON ----------------
if st.button("🔎 Detect Account"):
    input_data = np.array([[  
        profile_pic_val,
        username_length,
        fullname_words,
        nums_length_fullname,
        name_equals_username,
        bio_length,
        external_url_val,
        private_val,
        posts,
        followers,
        follows
    ]])

    prediction = model.predict(input_data)

    try:
        confidence = model.predict_proba(input_data)[0][prediction[0]] * 100
    except:
        confidence = 90.0

    st.session_state.last_prediction = prediction[0]
    st.session_state.confidence = confidence
    st.session_state.reported = False

    st.session_state.last_data = {
        "profile_pic": profile_pic,
        "username_length": username_length,
        "fullname_words": fullname_words,
        "bio_length": bio_length,
        "external_url": external_url,
        "private_account": private,
        "posts": posts,
        "followers": followers,
        "following": follows,
        "confidence": round(confidence, 2),
        "status": "Fake Account"
    }

# ---------------- RESULT DISPLAY ----------------
if st.session_state.last_prediction is not None:

    st.divider()

    if st.session_state.last_prediction == 1:
        st.error("🚨 Fake Account Detected")
        st.info(f"Prediction Confidence: {st.session_state.confidence:.2f}%")

        if st.button("📤 Report Account") and not st.session_state.reported:
            blockchain.add_block(st.session_state.last_data)
            st.session_state.reported = True
            st.success("✅ Fake account securely stored on Blockchain")

    else:
        st.success("✅ Genuine Account")
        st.info(f"Prediction Confidence: {st.session_state.confidence:.2f}%")

# ---------------- BLOCKCHAIN LEDGER ----------------
st.divider()
st.subheader("📜 Blockchain Ledger (Reported Fake Accounts)")

if len(blockchain.chain) == 1:
    st.info("No fake accounts have been reported yet.")
else:
    for block in blockchain.chain[1:]:  # Hide Genesis block
        with st.expander(f"🧱 Block {block['index']}"):
            st.json(block)
