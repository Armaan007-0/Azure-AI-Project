import streamlit as st
import requests

# =========================================
# PAGE SETTINGS
# =========================================
st.set_page_config(
    page_title="Azure Multilingual Feedback Analyzer",
    page_icon="🌍",
    layout="centered"
)

# =========================================
# CUSTOM CSS
# =========================================
st.markdown("""
<style>

.main {
    background-color: #0e1117;
}

.title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
    color: white;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: #bbbbbb;
    margin-bottom: 40px;
}

.result-box {
    padding: 20px;
    border-radius: 12px;
    background-color: #1c1f26;
    margin-top: 20px;
}

</style>
""", unsafe_allow_html=True)

# =========================================
# TITLE
# =========================================
st.markdown(
    '<div class="title">🌍 Azure Feedback Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Translate feedback and analyze sentiment using Azure AI</div>',
    unsafe_allow_html=True
)

# =========================================
# SIDEBAR CONFIG
# =========================================
st.sidebar.header("Azure Configuration")

translator_key = st.sidebar.text_input(
    "",
    type="password"
)

translator_endpoint = st.sidebar.text_input(
    "Azure Translator Endpoint",
    value=""
)

translator_region = st.sidebar.text_input(
    "Azure Translator Region",
    placeholder="koreacentral"
)

language_key = st.sidebar.text_input(
    "",
    type="password"
)

language_endpoint = st.sidebar.text_input(
    "Azure Language Endpoint",
    placeholder=""
)

# =========================================
# LANGUAGE OPTIONS
# =========================================
languages = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr",
    "Spanish": "es",
    "German": "de"
}

selected_language = st.selectbox(
    "Choose Feedback Language",
    list(languages.keys())
)

feedback = st.text_area(
    "Enter Your Feedback",
    height=180,
    placeholder="Type your feedback here..."
)

# =========================================
# TRANSLATION FUNCTION
# =========================================
def translate_text(text, source_language):

    url = translator_endpoint + "/translate"

    params = {
        "api-version": "3.0",
        "from": source_language,
        "to": "en"
    }

    headers = {
        "Ocp-Apim-Subscription-Key": translator_key,
        "Ocp-Apim-Subscription-Region": translator_region,
        "Content-Type": "application/json"
    }

    body = [
        {
            "text": text
        }
    ]

    response = requests.post(
        url,
        params=params,
        headers=headers,
        json=body
    )

    print("TRANSLATOR STATUS:")
    print(response.status_code)
    print(response.text)

    result = response.json()

    translated = result[0]["translations"][0]["text"]

    return translated

# =========================================
# SENTIMENT ANALYSIS FUNCTION
# =========================================
def analyze_sentiment(text):

    url = language_endpoint + "/language/:analyze-text?api-version=2023-04-01"

    headers = {
        "Ocp-Apim-Subscription-Key": language_key,
        "Content-Type": "application/json"
    }

    body = {
        "kind": "SentimentAnalysis",
        "parameters": {
            "modelVersion": "latest"
        },
        "analysisInput": {
            "documents": [
                {
                    "id": "1",
                    "language": "en",
                    "text": text
                }
            ]
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=body
    )

    print("LANGUAGE STATUS:")
    print(response.status_code)
    print(response.text)

    result = response.json()

    document = result["results"]["documents"][0]

    sentiment = document["sentiment"]
    scores = document["confidenceScores"]

    return sentiment, scores

# =========================================
# BUTTON
# =========================================
if st.button("Analyze Feedback"):

    if feedback.strip() == "":
        st.warning("Please enter feedback.")

    elif not translator_key:
        st.error("Enter Translator Key.")

    elif not translator_region:
        st.error("Enter Translator Region.")

    elif not language_key:
        st.error("Enter Language Key.")

    elif not language_endpoint:
        st.error("Enter Language Endpoint.")

    else:

        try:

            source_language = languages[selected_language]

            # =============================
            # TRANSLATE
            # =============================
            translated_text = translate_text(
                feedback,
                source_language
            )

            # =============================
            # SENTIMENT ANALYSIS
            # =============================
            sentiment, scores = analyze_sentiment(
                translated_text
            )

            positive = round(scores["positive"] * 100, 2)
            neutral = round(scores["neutral"] * 100, 2)
            negative = round(scores["negative"] * 100, 2)

            # =============================
            # DISPLAY RESULTS
            # =============================
            st.markdown(
                '<div class="result-box">',
                unsafe_allow_html=True
            )

            st.subheader("Translated English Feedback")
            st.write(translated_text)

            st.subheader("Detected Sentiment")

            if sentiment.lower() == "positive":
                st.success("Positive 😊")

            elif sentiment.lower() == "negative":
                st.error("Negative 😞")

            else:
                st.info("Neutral 😐")

            st.subheader("Confidence Scores")

            st.write(f"Positive: {positive}%")
            st.progress(int(positive))

            st.write(f"Neutral: {neutral}%")
            st.progress(int(neutral))

            st.write(f"Negative: {negative}%")
            st.progress(int(negative))

            st.markdown(
                "</div>",
                unsafe_allow_html=True
            )

        except Exception as e:

            st.error(f"Error: {e}")
