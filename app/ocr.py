import easyocr
import re

reader = easyocr.Reader(['en'])

def read_text(img):
    results = reader.readtext(img)

    for _,text,conf in results:
        text = re.sub(r'[^A-Z0-9]', '', text.upper())

        if len(text) >= 5:
            return text

    return None
