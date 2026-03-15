from __future__ import annotations

from app.core.config import Settings, get_settings
from app.services.retrieval_service import RetrievedChunk
from app.utils.text_utils import select_relevant_sentences


class AnswerService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def build_answer(self, query: str, matches: list[RetrievedChunk]) -> tuple[str, float]:
        if not matches:
            return (
                "В базе знаний не найдено подходящего ответа. Уточните формулировку запроса или проверьте наличие регламента.",
                0.0,
            )

        confidence = round(
            min(1.0, sum(match.final_score for match in matches[:2]) / max(1, min(2, len(matches)))),
            3,
        )
        relevant_sentences = select_relevant_sentences(
            query,
            [match.content for match in matches],
            limit=self.settings.answer_sentence_limit,
        )

        if confidence < 0.2:
            return (
                "Нашлись только частично похожие материалы. Проверьте формулировку запроса и посмотрите источники ниже.",
                confidence,
            )

        if not relevant_sentences:
            relevant_sentences = [matches[0].snippet]

        answer = "По найденным инструкциям: " + " ".join(relevant_sentences)
        return answer, confidence
