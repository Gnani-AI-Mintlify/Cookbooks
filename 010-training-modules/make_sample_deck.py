"""Create sample_deck.pptx: a three-slide demo training deck with Hindi speaker notes.

    python3 make_sample_deck.py
"""

from pathlib import Path

from pptx import Presentation

SLIDES = [
    ("ग्राहक की पहचान: KYC की मूल बातें", [
        "नमस्ते। इस मॉड्यूल में हम ग्राहक की पहचान की प्रक्रिया को समझेंगे।",
        "यह प्रशिक्षण लगभग पाँच मिनट का है। [pause] चलिए शुरू करते हैं।",
    ]),
    ("दस्तावेज़ जाँचते समय", [
        "हर नए खाते के लिए ग्राहक के मूल दस्तावेज़ देखना ज़रूरी है।",
        "! कभी भी किसी ग्राहक का OTP या पासवर्ड न माँगें।",
        "अगर कोई दस्तावेज़ संदिग्ध लगे, तो अपने ब्रांच मैनेजर को तुरंत बताएँ।",
    ]),
    ("याद रखने वाली बातें", [
        "! ग्राहक की जानकारी केवल सिस्टम में दर्ज करें, कागज़ पर नहीं।",
        "[pause] धन्यवाद। अब आप इस मॉड्यूल की क्विज़ दे सकते हैं।",
    ]),
]

deck = Presentation()
for title, notes in SLIDES:
    slide = deck.slides.add_slide(deck.slide_layouts[5])  # title-only layout
    slide.shapes.title.text = title
    slide.notes_slide.notes_text_frame.text = "\n".join(notes)
deck.save(str(Path(__file__).resolve().parent / "sample_deck.pptx"))
print("Saved sample_deck.pptx")
