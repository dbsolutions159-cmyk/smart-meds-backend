def detect_medicine(text):
    if not text:
        return None

    text = text.lower()

    # 🧠 Medicine keyword mapping (expandable)
    medicine_db = {
        "paracetamol": ["paracetamol", "pcm", "fever tablet"],
        "dolo 650": ["dolo", "dolo 650"],
        "ors": ["ors", "electrolyte", "rehydration"],
        "crocin": ["crocin"],
        "disprin": ["disprin"],
        "ibuprofen": ["ibuprofen", "brufen"],
        "cough syrup": ["cough", "cough syrup"],
        "antacid": ["acidity", "gas", "antacid"]
    }

    detected = []

    # 🔍 Matching logic
    for medicine, keywords in medicine_db.items():
        for word in keywords:
            if word in text:
                detected.append(medicine.title())
                break

    # 🧹 Remove duplicates
    detected = list(set(detected))

    return detected if detected else None