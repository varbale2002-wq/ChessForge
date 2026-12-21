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
            notes=[
                "Mərkəzə piyada qoyuruq: fil və vəzirin yolu açılır.",
                "Qara mərkəzdə eyni cavabı verir.",
                "At e5 piyadasına hücum edir və kiçik fiqurların inkişafına start verir.",
                "Qara e5-i müdafiə edir və öz atını inkişaf etdirir.",
                "Fil f7 xanasına baxır: qaranın ən zəif nöqtəsidir, onu yalnız şah qoruyur.",
                "İki at müdafiəsi: qara f7-ni müdafiə etmək əvəzinə əks-hücuma keçir və e4 piyadasına təzyiq göstərir.",
                "Ağ f7-yə ikinci hücumçunu gətirir (fil və at). Nxf7 təhlükəsi var: at həm vəzirə, həm qalaya hücum edə bilər.",
                "Qaranın əsas cavabı: d5 ilə fil Bc4-ün diaqonalını bağlayır və mərkəzdə əks zərbə vurur.",
                "Ağ piyadanı alır. Qara Nxd5 oynasa, Nxf7! ilə məşhur Fried Liver hücumu başlayır, ona görə qara başqa yol seçir.",
                "Qara atı a5-ə çıxarıb Bc4 filinə hücum edir. Piyadanı qurban verir, amma f7-dəki təzyiqdən qurtulur.",
            ],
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
            notes=[
                "Mərkəzə piyada qoyuruq: fil və vəzirin yolu açılır.",
                "Qara mərkəzdə eyni cavabı verir.",
                "At e5 piyadasına hücum edir və inkişafa başlayır.",
                "Qara e5-i müdafiə edir və öz atını inkişaf etdirir.",
                "Fil f7 xanasına baxır, bu ağın əsas hücum diaqonalıdır.",
                "Qara filini aktiv diaqonala çıxarır, o da f2-yə baxır.",
                "Evans qambiti: b-piyadası filə hücum edir. Piyada qurban verilir ki, ağ c3 və d4 ilə güclü mərkəz qursun.",
                "Qara piyadanı qəbul edir, fil b4-ə çıxır.",
                "c3 filə hücum edir və d4 hazırlayır. Ağ mərkəzi qurmaq üçün vaxt qazanır.",
                "Fil a5-ə çəkilir. Ağın növbəti planı: rokada və ya d4 ilə mərkəzi tutmaq.",
            ],
            idea=(
                "Piyadanı qurban ver ki, c3 və d4 ilə güclü mərkəz qurub "
                "inkişafda irəli keçəsən."
            ),
        )
    )
    return opening


def french_defense() -> Opening:
    opening = Opening(
        name="Fransız müdafiəsi",
        color="black",
        eco="C00",
        idea=(
            "Qara e6 və d5 ilə möhkəm piyada quruluşu yaradır, mərkəzi dərhal tutmur. "
            "Sonra c5 ilə ağın piyada zəncirini baza tərəfdən vurur. "
            "Əsas problem: c8 fili öz piyadalarının arxasında qala bilər."
        ),
    )
    opening.add_variation(
        Variation(
            name="Advance variantı",
            moves=["e4", "e6", "d4", "d5", "e5", "c5", "c3", "Nc6", "Nf3", "Qb6"],
            idea=(
                "Ağ e5 ilə məkan qazanır. Qara isə d4 piyadasına təzyiq göstərir: "
                "zəncirin bazasını vurmaq Fransız müdafiəsinin əsas ideyasıdır."
            ),
            notes=[
                "Ağ mərkəzi tutur.",
                "Fransız müdafiəsi: e6 d5-i hazırlayır və piyada quruluşunu möhkəm saxlayır.",
                "Ağ mərkəzdə iki piyada qurur.",
                "Qara e4 piyadasına hücum edir, mərkəz uğrunda mübarizə başlayır.",
                "Advance: ağ piyadanı irəli itələyir və məkan qazanır. Amma e5 hədəfə çevrilə bilər.",
                "Qara ağ piyada zəncirinin bazasına (d4) hücum edir. Fransızın əsas ideyası budur.",
                "Ağ d4 piyadasını müdafiə edir.",
                "Qara d4-ə ikinci hücumçunu gətirir.",
                "Ağ d4-ü ikinci dəfə qoruyur və atını inkişaf etdirir.",
                "Vəzir c5 piyadasını dəstəkləyir və b2-yə baxır. Ağın d4 mərkəzi təzyiq altındadır.",
            ],
        )
    )
    opening.add_variation(
        Variation(
            name="Advance: 6.a3 c4 xətti",
            moves=[
                "e4", "e6", "d4", "d5", "e5", "c5", "c3", "Nc6", "Nf3", "Qb6",
                "a3", "c4", "Nbd2", "Bd7", "Be2", "Na5", "O-O", "Ne7",
            ],
            idea=(
                "Advance variantının davamı. Qara c4 ilə vəzir cinahında məkan qazanır, "
                "ağ isə e3 və b3 ilə c4 piyadasını sındırmağa çalışır. "
                "Qaranın əsas planı: ...Nf5 ilə d4-ə təzyiq və ...f6 ilə e5 zəncirini vurmaq."
            ),
            notes=[
                "Ağ mərkəzi tutur.",
                "Fransız müdafiəsi: e6 d5-i hazırlayır və piyada quruluşunu möhkəm saxlayır.",
                "Ağ mərkəzdə iki piyada qurur.",
                "Qara e4 piyadasına hücum edir, mərkəz uğrunda mübarizə başlayır.",
                "Advance: ağ piyadanı irəli itələyir və məkan qazanır. Amma e5 hədəfə çevrilə bilər.",
                "Qara ağ piyada zəncirinin bazasına (d4) hücum edir. Fransızın əsas ideyası budur.",
                "Ağ d4 piyadasını müdafiə edir.",
                "Qara d4-ə ikinci hücumçunu gətirir.",
                "Ağ d4-ü ikinci dəfə qoruyur və atını inkişaf etdirir.",
                "Vəzir c5 piyadasını dəstəkləyir və b2-yə baxır. Ağın d4 mərkəzi təzyiq altındadır.",
                "Ağ b4 hazırlayır və b-faylında qara vəzirini sıxışdırmaq istəyir.",
                "Qara c4 ilə vəzir cinahında məkan qazanır və ağın b2-b3 hücumunu çətinləşdirir. Qarşılığında d4 üzərindəki təzyiq azalır.",
                "At c4 piyadasına hücum edir və e4 xanasına nəzarət edir.",
                "Qara c8 filini nəhayət inkişaf etdirir. Bu, Fransızın əsas problemidir: fil piyadaların arxasında qalmışdı.",
                "Ağ fili inkişaf etdirir və rokadaya hazırlaşır.",
                "At a5-dən c4 piyadasını müdafiə edir və b3 xanasına nəzarət edir.",
                "Ağ rokada edir və şahı təhlükəsiz yerə qoyur.",
                "Qara ikinci atını inkişaf etdirir. Plan: ...Nf5 ilə d4-ü vurmaq.",
            ],
        )
    )
    opening.add_variation(
        Variation(
            name="Winawer variantı",
            moves=[
                "e4", "e6", "d4", "d5", "Nc3", "Bb4", "e5", "c5", "a3", "Bxc3+", "bxc3", "Ne7",
            ],
            idea=(
                "Kəskin xətt: qara filini atla dəyişib ağın piyadalarını ikiqat edir. "
                "Ağ fil cütü və güclü mərkəz alır, qara isə c3 və d4 zəifliklərinə hücum edir."
            ),
            notes=[
                "Ağ mərkəzi tutur.",
                "Fransız müdafiəsi: e6 d5-i hazırlayır.",
                "Ağ mərkəzdə iki piyada qurur.",
                "Qara e4-ə hücum edir.",
                "Ağ e4 piyadasını atla müdafiə edir.",
                "Winawer: fil atı bağlayır (pin). At şahı qoruyur, ona görə hərəkət edə bilmir.",
                "Ağ mərkəzi irəli itələyir.",
                "Qara zəncirin bazasına (d4) hücum edir.",
                "Ağ fildən sual soruşur: ya geri çəkil, ya da atı al.",
                "Qara fili atla dəyişir, ağın piyadalarını ikiqat edir.",
                "Ağ b-piyadası ilə alır. c-faylında ikiqat piyada yaranır, amma ağın fil cütü və güclü mərkəzi var.",
                "Qara atı inkişaf etdirir. Plan: ...Nbc6 və ...Qa5 ilə c3 və d4 zəifliklərinə hücum.",
            ],
        )
    )
    return opening


def all_samples() -> list[Opening]:
    return [italian_game(), french_defense()]
