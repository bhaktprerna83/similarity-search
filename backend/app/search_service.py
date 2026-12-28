import json
import re
import hashlib
from pathlib import Path
from typing import Dict, List

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SearchService:
    def __init__(self, data_path: Path, threshold: float = 0.55):
        self.threshold = threshold
        raw_data = data_path.read_bytes()
        self.index_version = hashlib.sha256(raw_data).hexdigest()[:12]
        self.tickets = self._load_tickets(data_path)
        documents = [
            f"{ticket['subject']} {ticket['subject']} {ticket['description']}"
            for ticket in self.tickets
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(documents)

    def save_artifact(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        joblib.dump({
            "vectorizer": self.vectorizer,
            "matrix": self.matrix,
            "tickets": self.tickets,
            "index_version": self.index_version,
        }, temporary)
        temporary.replace(path)

    @classmethod
    def load_artifact(cls, path: Path, threshold: float = 0.55) -> "SearchService":
        artifact = joblib.load(path)
        service = cls.__new__(cls)
        service.threshold = threshold
        service.index_version = artifact["index_version"]
        service.tickets = artifact["tickets"]
        service.vectorizer = artifact["vectorizer"]
        service.matrix = artifact["matrix"]
        return service

    @staticmethod
    def _load_tickets(data_path: Path) -> List[Dict]:
        with data_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        tickets = payload.get("tickets") if isinstance(payload, dict) else payload
        if not isinstance(tickets, list):
            raise ValueError("Ticket data must contain a 'tickets' array")
        required = {
            "ticket_id", "category", "subject", "description",
            "resolution_notes", "tags", "created_at", "status",
        }
        for ticket in tickets:
            missing = required.difference(ticket)
            if missing:
                raise ValueError(f"{ticket.get('ticket_id', 'unknown')} missing fields: {sorted(missing)}")
        return tickets

    def search(self, subject: str, description: str, k: int = 3, category: str | None = None) -> Dict:
        candidates = list(range(len(self.tickets)))
        if category:
            candidates = [
                index for index in candidates
                if self.tickets[index]["category"].lower() == category.lower()
            ]

        if not candidates:
            return self._no_match(0.0)

        query = f"{subject} {subject} {description}"
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(
            query_vector, self.matrix[candidates]
        ).flatten()

        ranked = sorted(
            zip(candidates, scores),
            key=lambda item: item[1],
            reverse=True,
        )[:k]
        top_score = float(ranked[0][1]) if ranked else 0.0
        if top_score < self.threshold:
            return self._no_match(top_score)

        query_terms = set(re.findall(r"[a-z0-9]+", query.lower()))
        matches = []
        for index, score in ranked:
            ticket = self.tickets[index]
            text = f"{ticket['subject']} {ticket['description']}".lower()
            shared = sorted(term for term in query_terms if term in text and len(term) > 2)[:3]
            matches.append({
                "ticket_id": ticket["ticket_id"],
                "category": ticket["category"],
                "subject": ticket["subject"],
                "resolution_notes": ticket["resolution_notes"],
                "tags": ticket["tags"],
                "created_at": ticket["created_at"],
                "score": round(float(score), 4),
                "reasons": [f"shared term: {term}" for term in shared] or ["lexical similarity"],
            })

        return {
            "status": "MATCHES",
            "top_score": round(top_score, 4),
            "threshold": self.threshold,
            "matches": matches,
            "guidance": None,
        }

    def _no_match(self, top_score: float) -> Dict:
        return {
            "status": "NO_STRONG_MATCH",
            "top_score": round(top_score, 4),
            "threshold": self.threshold,
            "matches": [],
            "guidance": "No strong historical precedent found. Escalate to the appropriate engineering team and log as a new issue.",
        }
