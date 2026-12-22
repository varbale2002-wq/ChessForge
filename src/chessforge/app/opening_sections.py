"""HTML text for the endgame topics and model games of an opening."""

from html import escape

from chessforge.domain.models import EndgameTopic, ModelGame
from chessforge.domain.rules import format_moves

RESULT_TEXT = {
    "1-0": "Ağ qalib gəldi (1–0)",
    "0-1": "Qara qalib gəldi (0–1)",
    "1/2-1/2": "Heç-heçə (½–½)",
    "*": "Nəticə məlum deyil",
}


def game_to_html(game: ModelGame) -> str:
    parts = [
        f"<h2>{escape(game.title)}</h2>",
        f"<p><b>{escape(game.white)}</b> – <b>{escape(game.black)}</b></p>",
    ]
    meta = [item for item in (game.event, game.date) if item]
    if meta:
        parts.append("<p>" + " · ".join(escape(item) for item in meta) + "</p>")
    parts.append(f"<p><b>Nəticə:</b> {RESULT_TEXT[game.result]}</p>")
    if game.summary:
        parts.append("<h3>Qısa xülasə</h3>")
        parts.append(f"<p>{escape(game.summary)}</p>")
    parts.append(f"<p><code>{escape(format_moves(game.moves))}</code></p>")
    return "\n".join(parts)


def endgame_to_html(topic: EndgameTopic) -> str:
    parts = [f"<h2>{escape(topic.title)}</h2>"]
    paragraphs = [p.strip() for p in topic.text.split("\n\n") if p.strip()]
    if paragraphs:
        for paragraph in paragraphs:
            parts.append("<p>" + escape(paragraph).replace("\n", "<br>") + "</p>")
    else:
        parts.append("<p><i>Bu mövzu üçün mətn hələ yazılmayıb.</i></p>")
    if topic.fen:
        parts.append("<p><i>Mövqe ortadakı taxtada göstərilib.</i></p>")
    return "\n".join(parts)


def empty_section_html(kind: str) -> str:
    return f"<p><i>Bu açılışda hələ {escape(kind)} əlavə olunmayıb.</i></p>"
