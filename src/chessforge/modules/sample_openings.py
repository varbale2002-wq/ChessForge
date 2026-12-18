"""Example openings used for demos and tests."""

from chessforge.domain.models import Opening, Variation


def italian_game() -> Opening:
    opening = Opening(
        name="İtalyan oyunu",
        color="white",
        eco="C50",
        idea=(
            "Fiqurları sürətlə inkişaf etdir, fil ilə f7 zəif nöqtəsinə təzyiq et, "
            "sonra c3 və d4 ilə mərkəzi ələ keç."
        ),
    )
    opening.add_variation(
        Variation(
            name="Giuoco Pianissimo",
            moves=["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5", "c3", "Nf6", "d3"],
            idea=(
                "Sakit və strateji xətt. d3 ilə mərkəzi möhkəmlət, rokada et, "
                "sonra atı Nbd2-f1-g3 marşrutu ilə yaxşı xanaya çıxar."
            ),
        )
    )
    opening.add_variation(
        Variation(
            name="İki at müdafiəsi",
            moves=["e4", "e5", "Nf3", "Nc6", "Bc4", "Nf6", "Ng5", "d5", "exd5", "Na5"],
            idea=(
                "Ağ f7-yə dərhal hücum edir. Qara piyadanı qurban verib "
                "inkişafda üstünlük və fil cütü qazanmağa çalışır."
            ),
        )
    )
    opening.add_variation(
        Variation(
            name="Evans qambiti",
            moves=["e4", "e5", "Nf3", "Nc6", "Bc4", "Bc5", "b4", "Bxb4", "c3", "Ba5"],
            idea=(
                "Piyadanı qurban ver ki, c3 və d4 ilə güclü mərkəz qurub "
                "inkişafda irəli keçəsən."
            ),
        )
    )
    return opening
