"""Grounded advisory workflow: retrieve evidence, optionally call Granite, cite sources."""

from __future__ import annotations

from .knowledge import load_knowledge_base
from .live_data import fetch_open_meteo_weather
from .models import AdviceResponse, FarmContext, RetrievedDocument, WeatherSnapshot
from .rag import LocalRetriever, tokenize
from .watsonx import GraniteGenerator, WatsonxError


def is_hindi(text: str) -> bool:
    return any("\u0900" <= character <= "\u097f" for character in text)


AGRICULTURE_TERMS = {
    "agri", "agriculture", "crop", "plant", "planting", "grow", "growing", "seed", "sow", "sowing",
    "soil", "fertilizer", "manure", "compost", "pest", "insect", "disease", "blight", "fungus",
    "irrigation", "water", "watering", "rain", "rainfall", "weather", "temperature", "humidity",
    "harvest", "yield", "farm", "field", "mandi", "market", "price", "rate", "sale", "sell",
    "tomato", "wheat", "rice", "maize", "cotton", "onion", "potato", "rabi", "kharif", "zaid",
    "फसल", "टमाटर", "कीट", "मंडी", "भाव", "कीमत", "बारिश", "मौसम", "सिंचाई", "मिट्टी", "खाद",
    "बीज", "खेती", "किसान", "पौधा", "रोग", "पानी", "खरीफ", "रबी", "जायद", "बाजार",
}


def is_agriculture_question(question: str) -> bool:
    """Reject unrelated queries before profile defaults can influence retrieval."""

    return bool(set(tokenize(question)) & AGRICULTURE_TERMS)


class AgricultureAdvisor:
    """An auditable RAG chatbot with a graceful local fallback."""

    def __init__(self) -> None:
        self.retriever = LocalRetriever(load_knowledge_base())
        self.generator = GraniteGenerator()

    @property
    def engine_label(self) -> str:
        return self.generator.label

    def answer(
        self,
        question: str,
        context: FarmContext,
        use_live_weather: bool = False,
    ) -> AdviceResponse:
        # The cap protects the RAG prompt from accidental paste storms; the user still
        # gets a useful answer from the opening part of an ordinary question.
        question = question.strip()[:1_200]
        if not question:
            return AdviceResponse(
                answer="Please enter a farming question so I can look through the advisory library.",
                sources=[],
                engine=self.engine_label,
            )
        if not is_agriculture_question(question):
            if is_hindi(question):
                answer = (
                    "मैं केवल खेती से जुड़े प्रश्नों में मदद कर सकता हूँ। कृपया फसल, मिट्टी, मौसम, "
                    "सिंचाई, कीट या मंडी भाव से जुड़ा प्रश्न पूछें।"
                )
            else:
                answer = (
                    "I can help with farming questions only. Please ask about a crop, soil, weather, "
                    "irrigation, pests, or mandi prices."
                )
            return AdviceResponse(answer=answer, sources=[], engine=self.engine_label)

        sources = self.retriever.search(
            f"{question} {context.crop} {context.soil_type} {context.season} {context.location}"
        )
        weather, notices = self._live_weather(context, use_live_weather)
        prompt = self._build_prompt(question, context, sources, weather)

        if self.generator.is_configured:
            try:
                return AdviceResponse(
                    answer=self.generator.generate(prompt),
                    sources=sources,
                    engine=self.generator.label,
                    weather=weather,
                    notices=notices,
                )
            except WatsonxError as error:
                notices.append("Granite was unavailable, so the app used its transparent local RAG fallback.")
                fallback = self._offline_answer(question, sources, weather)
                return AdviceResponse(
                    answer=fallback,
                    sources=sources,
                    engine="Offline RAG fallback",
                    weather=weather,
                    notices=notices,
                    raw_error=str(error),
                )

        return AdviceResponse(
            answer=self._offline_answer(question, sources, weather),
            sources=sources,
            engine="Offline RAG demo",
            weather=weather,
            notices=notices,
        )

    @staticmethod
    def _live_weather(
        context: FarmContext, use_live_weather: bool
    ) -> tuple[WeatherSnapshot | None, list[str]]:
        if not use_live_weather:
            return None, []
        if context.latitude is None or context.longitude is None:
            return None, ["Add latitude and longitude in the sidebar to request live weather."]
        try:
            return fetch_open_meteo_weather(context.location, context.latitude, context.longitude), []
        except RuntimeError:
            return None, ["Live weather could not be reached. No weather values were added to this answer."]

    @staticmethod
    def _build_prompt(
        question: str,
        context: FarmContext,
        sources: list[RetrievedDocument],
        weather: WeatherSnapshot | None,
    ) -> str:
        evidence = "\n\n".join(
            (
                f"[S{index}] {item.document.title}\n"
                f"Publisher: {item.document.source}; region: {item.document.region}; updated: {item.document.updated}\n"
                f"Content: {item.document.text[:1_500]}"
            )
            for index, item in enumerate(sources, start=1)
        ) or "No verified advisory was retrieved."
        weather_block = weather.as_prompt_block() if weather else "No live weather was requested."
        return f"""<farm_profile>
location={context.location}; soil={context.soil_type}; season={context.season}; crop={context.crop}
</farm_profile>

<live_tool_output>
{weather_block}
</live_tool_output>

<retrieved_advisory_evidence>
{evidence}
</retrieved_advisory_evidence>

<farmer_question>
{question}
</farmer_question>"""

    @staticmethod
    def _offline_answer(
        question: str,
        sources: list[RetrievedDocument],
        weather: WeatherSnapshot | None,
    ) -> str:
        """Give a clearly-labelled, evidence-led response when no model is configured."""

        hindi = is_hindi(question)
        if not sources:
            if hindi:
                return (
                    "**डेमो मोड — पर्याप्त सत्यापित जानकारी नहीं मिली।**\n\n"
                    "कृपया फसल, स्थान, मौसम और लक्षण साझा करें। कीट या बीमारी के लिए "
                    "निकटतम कृषि विस्तार अधिकारी से पहचान की पुष्टि करें।"
                )
            return (
                "**Demo mode — I could not find enough verified advisory material for that yet.**\n\n"
                "Share the crop, location, season, and visible symptoms. For a pest or disease, confirm "
                "the diagnosis with your local agricultural extension officer before treatment."
            )

        evidence_lines = [
            f"- **{item.document.title}**: {item.document.text.split('. ')[0].rstrip('.')}. [S{index}]"
            for index, item in enumerate(sources[:3], start=1)
        ]
        weather_line = ""
        if weather:
            weather_line = (
                f"\n\n**Live weather check:** {weather.as_prompt_block()}. "
                "Use it as a short-term planning signal, not a disease diagnosis."
            )

        market_terms = {"mandi", "price", "rate", "market", "भाव", "कीमत", "रेट"}
        if set(question.lower().split()) & market_terms or any(term in question for term in market_terms):
            market_notice = (
                "\n\n**Important:** the bundled market material is a demonstration reference, not today's "
                "mandi quote. Connect an authorized market-price feed before making a sale decision."
            )
        else:
            market_notice = ""

        safety_line = (
            "\n\n**Safety:** inspect the field before acting. For any crop-protection product, follow the "
            "registered label and local extension guidance; this demo does not provide chemical doses."
        )
        if hindi:
            return (
                "**डेमो मोड — स्थानीय RAG ज्ञानकोष से सुझाव**\n\n"
                "निम्न सत्यापित सलाह आपके प्रश्न से सबसे अधिक मेल खाती है:\n"
                + "\n".join(evidence_lines)
                + weather_line
                + market_notice
                + safety_line
            )
        return (
            "**Demo mode — grounded local RAG answer**\n\n"
            "These vetted advisories are most relevant to your question:\n"
            + "\n".join(evidence_lines)
            + weather_line
            + market_notice
            + safety_line
        )
