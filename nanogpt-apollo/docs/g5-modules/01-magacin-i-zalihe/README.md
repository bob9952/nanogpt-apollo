# Modul 1: Magacin i zalihe (Apollo G5 Webix)

Ovaj modul objedinjuje dokumentaciju za 5 osnovnih formi rada sa artiklima, zalihama i magacinskim dokumentima, sastavljenu iz G4 uputstava i verifikovanog G5 PostgreSQL (`SW3`) izvornog koda (`p_wx_*`).

| Forma (G4/meni) | G5 master šema | Blok šeme | Namena | Fajl |
|---|---|---|---|---|
| `LIT001M001` | `p_wx_lit001m001pf1` | `p1`–`p3` | Grupe i hijerarhija artikala | `LIT001M001-grupe-artikala.md` |
| `LIT002M001` | `p_wx_lit002m001pf1`, `pf2` | `p1`–`p6` | Šifarnik artikala, ručna stanja i izuzeci konta | `LIT002M001-artikli.md` |
| `LIN001M001` | `p_wx_lin001m001pf1` | `p1`–`p2` | Podrazumevani konti zaliha i grupno otvaranje stanja | `LIN001M001-podrazumevani-konti-zaliha.md` |
| `LIN003D001` | `p_wx_lin003d001pf1` | `p1`–`p3` | Pregled stanja artikala i robna kartica | `LIN003D001-stanje-artikala.md` |
| `CDC006M004` | `p_wx_cdc006m004pf1` | `p1`–`p3`, `p1pc`, `p2pc` | Magacinski dokumenti (prijem, otprema, prenos) | `CDC006M004-magacinski-dokumenti.md` |

## Kako pregledati i dopuniti
Svaki fajl ima sekciju `G5 Webix inicijalizacija (when_new_form_instance)` izvučenu direktno iz `D:\ddl_exports\sw3_07122026`. Nakon pregleda, po potrebi dopunite specifičnosti vaše instalacije — `scripts/rebuild_sw3.sh` automatski uključuje sve `.md` fajlove iz `docs/g5-modules/` (osim `README.md`) u korpus.
