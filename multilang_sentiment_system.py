import re
import json
from langdetect import detect
from textblob import TextBlob
from collections import defaultdict

# ---------------------------------------------------------------------
# 🌍 Utility: Detect dominant language in multilingual text
# ---------------------------------------------------------------------
def detect_dominant_language(text):
    try:
        detected = detect(text)
        return detected
    except:
        return "unknown"

# ---------------------------------------------------------------------
# 💬 Function: Calculate sentiment polarity using TextBlob
# ---------------------------------------------------------------------
def calculate_sentiment(text, lang_code):
    try:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity  # -1 (negative) to +1 (positive)
        return polarity
    except Exception as e:
        print(f"[Warning] Sentiment calculation failed for {lang_code}: {e}")
        return 0.0

# ---------------------------------------------------------------------
# 📖 Function: Calculate word membership based on language rules
# ---------------------------------------------------------------------
def calculate_word_membership(word, language):
    score = 0.0
    word_clean = word.strip().lower()

    # English pattern
    if language == 'en':
        if re.search(r'[a-z]', word_clean):
            score += 1.0

    # Spanish pattern
    elif language == 'es':
        if re.search(r'[áéíóúñ]', word_clean):
            score += 1.0

    # French pattern
    elif language == 'fr':
        if re.search(r'[àâçéèêëîïôûùüÿœ]', word_clean):
            score += 1.0

    # German pattern
    elif language == 'de':
        if re.search(r'[äöüß]', word_clean):
            score += 1.0

       # Telugu pattern — NEW ADDITION 🇮🇳
    elif language == 'te':
        # Telugu script detection
        if re.search(r'[అ-హ]', word_clean):
            score += 1.0

        # Common Telugu Unicode endings
        if re.search(r'(ం|లు|గా|గా|నా|వు|ని|దు|తో|లో|కి)$', word_clean):
            score += 0.5

        # Romanized Telugu detection (Latin script)
        romanized_telugu_patterns = [
            r'vundi$', r'gundi$', r'ba(v|a)gundi$', r'bavundi$', r'bagundi$',
            r'ledu$', r'undhi$', r'undi$', r'poyi$', r'ra$', r'ga$', r'ni$', r'nu$',
            r'chala$', r'baaga$', r'super$', r'naa$', r'meeku$', r'vaddu$', r'tin(na|du)$'
        ]
        for pat in romanized_telugu_patterns:
            if re.search(pat, word_clean):
                score += 1.0
                break

    return score

# ---------------------------------------------------------------------
# 🧠 Main multilingual sentiment fusion system
# ---------------------------------------------------------------------
def multilingual_sentiment_analysis(text_inputs):
    all_results = []
    combined_sentiments = defaultdict(list)
    language_confidence = defaultdict(float)

    for i, text in enumerate(text_inputs, start=1):
        if not text.strip():
            continue

        detected_lang = detect_dominant_language(text)
        polarity = calculate_sentiment(text, detected_lang)

        words = text.split()
        membership_scores = {
            lang: sum(calculate_word_membership(w, lang) for w in words)
            for lang in ['en', 'es', 'fr', 'de', 'te']
        }

        # Normalize membership scores into confidence percentages
        total_score = sum(membership_scores.values()) or 1.0
        for lang in membership_scores:
            membership_scores[lang] /= total_score
            language_confidence[lang] += membership_scores[lang]

        combined_sentiments[detected_lang].append(polarity)

        result = {
            "text_id": i,
            "input_text": text,
            "detected_language": detected_lang,
            "membership_scores": membership_scores,
            "sentiment_polarity": polarity
        }

        all_results.append(result)

    # Final fusion — aggregate everything
    avg_sentiment = {
        lang: sum(vals) / len(vals) if vals else 0.0
        for lang, vals in combined_sentiments.items()
    }

    dominant_lang = max(language_confidence, key=language_confidence.get)
    overall_sentiment = (
        sum(avg_sentiment.values()) / len(avg_sentiment)
        if avg_sentiment else 0.0
    )

    summary = {
        "dominant_language": dominant_lang,
        "average_sentiment": overall_sentiment,
        "language_confidence": dict(language_confidence),
        "detailed_results": all_results
    }

    return summary

# ---------------------------------------------------------------------
# 🧪 Run interactive CLI
# ---------------------------------------------------------------------
def run_interactive_demo():
    print("🌍 Multilingual Sentiment Fusion System (Enhanced with Telugu Support)\n")
    print("👉 Enter multiple text samples (press ENTER twice to analyze):")

    texts = []
    while True:
        txt = input(f"Text #{len(texts)+1}: ").strip()
        if not txt:
            break
        texts.append(txt)

    if not texts:
        print("No input provided. Exiting.")
        return

    results = multilingual_sentiment_analysis(texts)

    print("\n🧾 --- Analysis Summary ---")
    print(f"🌐 Dominant language: {results['dominant_language'].upper()}")
    print(f"😊 Overall sentiment score: {results['average_sentiment']:.3f}")

    print("\n📊 Language Confidence Levels:")
    for lang, conf in results["language_confidence"].items():
        print(f"  {lang.upper()} → {conf:.2f}")

    print("\n🔍 Detailed Results:")
    for r in results["detailed_results"]:
        print(f"  [{r['text_id']}] ({r['detected_language'].upper()}) → "
              f"Polarity={r['sentiment_polarity']:.3f}, "
              f"Confidence={json.dumps(r['membership_scores'])}")

# ---------------------------------------------------------------------
# 🚀 Run
# ---------------------------------------------------------------------
if __name__ == "__main__":
    run_interactive_demo()
