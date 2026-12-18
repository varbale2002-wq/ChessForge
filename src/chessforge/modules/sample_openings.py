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
            notes=[
                "Mərkəzə piyada qoyuruq: fil və vəzirin yolu açılır, d5 və f5 xanalarına nəzarət edirik.",
                "Qara da mərkəzdə eyni cavabı verir.",
                "At e5 piyadasına hücum edir və kiçik fiqurların inkişafına start verir.",
                "Qara e5-i müdafiə edir və öz atını inkişaf etdirir.",
                "Əsas gediş: fil f7 xanasına baxır. Bu, qaranın ən zəif nöqtəsidir, çünki onu yalnız şah qoruyur.",
                "Qara simmetrik cavab verir: onun fili də ağın zəif nöqtəsi f2-yə baxır.",
                "Hazırlıq gedişi: c3 ilə sonra d4 vurub mərkəzi ələ keçirməyi planlaşdırırıq.",
                "Qara atını inkişaf etdirir və e4 piyadasına təzyiq göstərir.",
                "Sakit yol: e4 piyadasını möhkəmləndirir. Plan: rokada, Nbd2 və yaxşı vaxtda d4.",
            ],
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
