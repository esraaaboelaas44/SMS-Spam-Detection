"""
app.py  -  Streamlit demo for the SMS Spam Detector

Run with:   streamlit run app.py

The app only CLASSIFIES the text you type. It does not send, store or upload anything.
Every prediction comes from the trained model saved by the notebook (models/ folder).
"""

import streamlit as st

from classifier import SpamClassifier

st.set_page_config(page_title="SMS Spam Detector", page_icon="📨", layout="centered")

# ---------------------------------------------------------------- styling
st.markdown(
    """
    <style>
      .block-container {max-width: 760px; padding-top: 2rem;}
      .hero {text-align:center; margin-bottom: 0.5rem;}
      .hero h1 {margin-bottom: 0;}
      .hero p {opacity: 0.75; margin-top: 0.2rem;}
      .result-card {border-radius: 14px; padding: 1.1rem 1.4rem; margin: 1rem 0 0.5rem 0; border-left: 8px solid;}
      .result-spam {background: rgba(228, 87, 46, 0.14); border-color: #E4572E;}
      .result-ham  {background: rgba(42, 157, 143, 0.14); border-color: #2A9D8F;}
      .result-card h2 {margin: 0; font-size: 2rem;}
      .result-card p {margin: 0.2rem 0 0 0; opacity: 0.85;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="hero"><h1>📨 SMS Spam Detector</h1>'
    "<p>Paste a text message and the trained model will tell you if it looks like <b>spam</b> or <b>ham</b> (a normal message).</p></div>",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- load the trained model
@st.cache_resource
def load_classifier():
    return SpamClassifier("models")


try:
    classifier = load_classifier()
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

info = classifier.info

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("About the model")
    st.write(f"**Model:** {info['model_name']}")
    st.write("**Vectorizer:** TF-IDF")
    metrics = info.get("test_metrics_spam_class", {})
    if metrics:
        st.write("**Test-set results (spam class)**")
        c1, c2, c3 = st.columns(3)
        c1.metric("Precision", f"{metrics['Precision']:.2f}")
        c2.metric("Recall", f"{metrics['Recall']:.2f}")
        c3.metric("F1", f"{metrics['F1']:.2f}")
    st.caption(
        f"Trained on {info['n_train']:,} messages, tested on {info['n_test']:,} unseen messages "
        "(SMS Spam Collection)."
    )
    st.divider()
    st.caption("🔒 Your text is only classified on this computer. Nothing is sent, saved or uploaded.")

# ---------------------------------------------------------------- example messages
EXAMPLES = {
    "🎁 Prize scam": "WINNER!! You have been selected to receive a £900 prize reward. Call 09061701461 now to claim. Valid 12 hours only.",
    "🍕 Friend": "Hey, are we still on for dinner tonight? I can pick you up around 7.",
    "📞 Offer": "Free entry to our weekly competition! Text WIN to 80086 now. T&Cs apply.",
    "📚 Class": "Can you send me the notes from today's lecture? Thanks a lot!",
}


def use_example(text):
    st.session_state["message"] = text


st.caption("Try an example:")
columns = st.columns(len(EXAMPLES))
for column, (name, text) in zip(columns, EXAMPLES.items()):
    column.button(name, on_click=use_example, args=(text,))

# ---------------------------------------------------------------- input
message = st.text_area(
    "Message to check",
    key="message",
    height=150,
    placeholder="Type or paste an SMS message here...",
)

if st.button("🔍 Check Message", type="primary"):
    if not message.strip():
        st.warning("Please type or paste a message first.")
    else:
        st.session_state["result"] = classifier.predict(message)   # uses the TRAINED model

# ---------------------------------------------------------------- output
result = st.session_state.get("result")
if result and result["text"] == message:          # hide an old result if the text was edited
    is_spam = result["label"] == "SPAM"
    css_class = "result-spam" if is_spam else "result-ham"
    icon = "🚨" if is_spam else "✅"
    explanation = (
        "This message looks like unwanted spam. Be careful with links and phone numbers."
        if is_spam
        else "This looks like a normal message."
    )
    st.markdown(
        f'<div class="result-card {css_class}"><h2>{icon} {result["label"]}</h2><p>{explanation}</p></div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    left.metric("Confidence in this prediction", f"{result['confidence'] * 100:.1f}%")
    right.metric("Spam probability", f"{result['spam_probability'] * 100:.1f}%")
    st.progress(min(max(result["spam_probability"], 0.0), 1.0), text="Spam probability")

    if result["empty_after_cleaning"]:
        st.info("No words were left after cleaning, so this prediction is not very meaningful.")

    with st.expander("🧹 Show the cleaned message (what the model actually sees)"):
        st.write("**Original:**")
        st.code(result["text"], language=None)
        st.write("**After preprocessing** (placeholders, lowercase, punctuation removed, tokens):")
        st.code(result["clean_text"] or "(empty)", language=None)
        st.caption(
            "`phonetoken`, `moneytoken`, `urltoken`, `numtoken` and `emailtoken` replace phone numbers, "
            "money, links, numbers and e-mail addresses, so the model keeps the signal but not the exact value."
        )

    with st.expander("🔎 Bonus: edit-distance check for disguised words"):
        if result["lookalikes"]:
            for token, keyword, distance in result["lookalikes"]:
                st.write(f"• `{token}` is {distance} edit(s) away from the spam word **{keyword}**")
        else:
            st.write("No disguised look-alikes of common spam words were found.")
        st.caption("Informational only (Lecture 3: minimum edit distance). It does not change the prediction.")
