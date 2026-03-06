import re
from typing import Any, Dict, List, Optional, Tuple

from core.logger import get_logger

logger = get_logger(__name__)


class NLPEngine:
    """Lightweight NLP engine for intent + entity extraction."""

    INTENT_KEYWORDS: Dict[str, List[str]] = {
        "weather": [
            "weather", "rain", "rainfall", "temperature", "humidity", "forecast",
            "wind", "climate", "mausam", "barish", "tapman", "hawa",
            "aaj ka mausam", "kal ka mausam", "forecast", "din ka forecast",
        ],
        "disease": [
            "disease", "pest", "fungus", "infection", "leaf spot", "blight",
            "rust", "mildew", "rog", "keet", "beemari", "daag", "sukha pan",
        ],
        "market": [
            "market", "price", "mandi", "rate", "sell", "cost", "demand",
            "bazaar", "bhav", "mandi bhav", "bechna", "daam",
        ],
        "soil": [
            "soil", "npk", "fertilizer", "manure", "ph", "potash", "nitrogen",
            "phosphorus", "potassium", "mitti", "khad", "urvarak", "organic matter",
        ],
        "crop": [
            "crop", "plant", "sowing", "seed", "variety", "season",
            "fasal", "beej", "bona", "kaunsi fasal", "which crop",
        ],
        "yield": [
            "yield", "production", "harvest", "output", "ton", "quintal",
            "paidavar", "upaj", "katayi", "estimate yield",
        ],
        "task": [
            "task", "schedule", "plan", "reminder", "calendar", "next step",
            "kab", "yojana", "samay", "kya karein", "kya karna hai",
        ],
    }

    CROP_KEYWORDS = [
        "rice", "wheat", "maize", "corn", "cotton", "sugarcane",
        "soybean", "mustard", "bajra", "millet", "paddy",
        "dhan", "gehun", "makka", "kapas", "ganna", "sarson", "chana", "arhar",
    ]

    URGENT_KEYWORDS = [
        "urgent", "emergency", "immediately", "asap", "critical", "severe",
        "turant", "jaldi", "bahut zaroori",
    ]

    LOCATION_PATTERNS = [
        r"\b(?:in|at|near|from)\s+([a-z][a-z\-]{1,40}(?:\s+[a-z][a-z\-]{1,40})?)\b",
        r"\b([a-z][a-z\-]{1,40}(?:\s+[a-z][a-z\-]{1,40})?)\s+(?:district|state|mandi)\b",
        r"\b([a-z][a-z\-]{1,40}(?:\s+[a-z][a-z\-]{1,40})?)\s+(?:me|mein)\b",
        r"\b([a-z][a-z\-]{1,40}(?:\s+[a-z][a-z\-]{1,40})?)\s+(?:ka|ki|ke)\b",
        r"([\u0900-\u097F]{2,40})\s+(?:\u092e\u0947\u0902|\u092e\u0947)",
        r"([\u0900-\u097F]{2,40})\s+\u091c\u093f\u0932\u0947",
        r"([\u0900-\u097F]{2,40})\s+(?:\u0915\u093e|\u0915\u0940|\u0915\u0947)",
    ]

    LOCATION_STOPWORDS = {
        "aaj", "kal", "agle", "agla", "din", "ka", "ki", "ke", "mein", "me",
        "mausam", "forecast", "weather", "rate", "bhav", "mandi", "crop",
        "fasal", "kaunsi", "ugani", "chahiye", "batao", "kya", "chal", "raha",
        "hai", "for", "next", "days", "day", "temperature", "rain", "barish",
        "yield", "estimate", "liye",
    }

    TIME_PATTERNS = [
        "today", "tomorrow", "tonight", "this week", "next week", "next 7 days",
        "aaj", "kal", "is hafte", "agle hafte", "7 din", "5 din", "10 din",
    ]

    def analyze(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        text = (query or "").strip()
        normalized = self._normalize(text)
        language = self._detect_language(text)

        intent, matched = self._classify_intent(normalized)
        entities = self._extract_entities(text, normalized, context)
        confidence = self._confidence(intent, matched, entities)
        urgency = self._detect_urgency(normalized)

        if urgency != "normal":
            entities["urgency"] = urgency

        return {
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
            "language": language,
            "matched_terms": matched,
        }

    def _normalize(self, text: str) -> str:
        return re.sub(r"\s+", " ", text.lower()).strip()

    def _detect_language(self, text: str) -> str:
        if not text:
            return "en"
        devanagari_chars = sum(1 for ch in text if "\u0900" <= ch <= "\u097f")
        ratio = devanagari_chars / max(len(text), 1)
        if ratio > 0.2:
            return "hi"
        return "en"

    def _classify_intent(self, text: str) -> Tuple[str, List[str]]:
        tokens = set(self._tokenize(text))
        scores: Dict[str, int] = {}
        matched_terms: Dict[str, List[str]] = {}
        for intent, keywords in self.INTENT_KEYWORDS.items():
            hits: List[str] = []
            for keyword in keywords:
                term = keyword.lower().strip()
                if not term:
                    continue
                if " " in term:
                    if re.search(rf"\b{re.escape(term)}\b", text):
                        hits.append(term)
                elif term in tokens:
                    hits.append(term)
            if hits:
                scores[intent] = len(hits)
                matched_terms[intent] = hits

        if not scores:
            return "general", []

        best_intent = max(scores, key=scores.get)
        return best_intent, matched_terms.get(best_intent, [])

    def _extract_entities(self, raw_text: str, normalized_text: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        entities: Dict[str, Any] = {}
        tokens = set(self._tokenize(normalized_text))
        crops = []
        for crop in self.CROP_KEYWORDS:
            term = crop.lower().strip()
            if not term:
                continue
            if " " in term:
                if re.search(rf"\b{re.escape(term)}\b", normalized_text):
                    crops.append(term)
            elif term in tokens:
                crops.append(term)
        if crops:
            entities["crops"] = sorted(set(crops))

        location = self._extract_location(raw_text)
        if location:
            entities["location"] = location

        numbers = re.findall(r"\b\d+(?:\.\d+)?\b", normalized_text)
        if numbers:
            entities["numbers"] = numbers

        times = [label for label in self.TIME_PATTERNS if label in normalized_text]
        if times:
            entities["time"] = times

        if context:
            if "location" not in entities and context.get("location"):
                entities["location"] = context.get("location")
            if "crops" not in entities and context.get("crop_type"):
                entities["crops"] = [str(context.get("crop_type")).lower()]

        return entities

    def _extract_location(self, text: str) -> Optional[str]:
        for pattern in self.LOCATION_PATTERNS:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                candidate = self._clean_location_candidate(match.group(1))
                if candidate:
                    return candidate.title()
        return None

    def _clean_location_candidate(self, candidate: str) -> Optional[str]:
        raw = (candidate or "").strip().lower()
        if not raw:
            return None
        tokens = re.findall(r"[a-z\u0900-\u097f]{2,}", raw)
        keep = [token for token in tokens if token not in self.LOCATION_STOPWORDS]
        if not keep:
            return None
        if len(keep) > 2:
            keep = keep[-2:]
        return " ".join(keep)

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"[a-z0-9\u0900-\u097f]+", (text or "").lower())

    def _detect_urgency(self, text: str) -> str:
        if any(word in text for word in self.URGENT_KEYWORDS):
            return "high"
        return "normal"

    def _confidence(self, intent: str, matched_terms: List[str], entities: Dict[str, Any]) -> float:
        if intent == "general":
            return 0.55
        score = 0.55
        score += min(0.3, 0.08 * len(matched_terms))
        score += min(0.12, 0.04 * len(entities))
        return round(min(score, 0.98), 2)


nlp_engine = NLPEngine()
