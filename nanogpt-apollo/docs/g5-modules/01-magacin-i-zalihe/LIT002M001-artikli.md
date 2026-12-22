# LIT002M001 — Artikli, pojedinačna stanja i izuzeci konta (Apollo G5)

Status: Nacrt za pregled (izvor: `p_wx_lit002m001*`, `Apollo G4 ERP Users Guide v2.txt:564-589`).

## 1. Namena forme
Forma `LIT002M001` je osnovni šifarnik artikala (i osnovnih sredstava kada se otvori sa `code1 = 'F'`). Omogućava definisanje jedinice mere, grupe artikala, kontrole lota/serijskog broja, poreske grupe, kao i **ručno otvaranje stanja zaliha i definisanje posebnog konta zaliha** koji odstupa od podrazumevanih pravila iz `LIN001M001`.

## 2. G5 Webix inicijalizacija (`p_wx_lit002m001pf1.when_new_form_instance`)
1. **Provera autorizacije po formi (`CSS023`):** Poziva `fs_lib2.user_limit_2(...)`. Ako je `xcss023_mode = 'NO'`, forma postaje samo za čitanje — isključuje `insert`, `update` i `delete` na blokovima `wx_lit002m001p1` i `wx_lit002m001p2`.
2. **Podrazumevana valuta i okidači:** Učitava lokalnu valutu preko `fs_lib2.fccm005()`, registruje `row_changed`, `copy_row`, `on_check_delete` i `import` na `wx_lit002m001p1`.
3. **Filtriranje po `global_code1`:**
   - Ako je `global_code1 = 'F'`, postavlja `ittype = 'F'` (osnovna sredstva).
   - Inače postavlja `ittype != 'F'` (regularni artikli: roba, materijal, gotovi proizvodi) i aktivira `on_check_delete`/`row_changed` na blokovima `p2` i `p3`.

## 3. Blokovi i ključne funkcije
- **`p_wx_lit002m001p1` (osnovni podaci artikla):** `load_data`, `insert_data`, `update_data`, `delete_data`, `copy_row`, `fgrp_post_change` (grupa iz `LIT001M001`), `unit_post_change`, `taxgrp_post_change`, `lacc2/3/4_post_change`, `open_lit001_tree`, `set_properties` (`propv01`–`propv16`).
- **`p_wx_lit002m001p2` (serijski brojevi / dodatni podaci):** `ser_post_change`, `on_check_delete_master`.
- **`p_wx_lit002m001p3` (stanja artikla po magacinima / O.J.):** `centr_post_change`, `prtn_post_change`, `qtotal_post_change`, `prtotal_post_change`. Ovde se ručno otvara novo stanje (količina 0) za artikal, O.J., datum važnosti i partnera.
- **`p_wx_lit002m001p4` (konta zaliha artikla — izuzetak od `LIN001M001`):** `lacc_post_change`, `insert_data`, `update_data`.
- **`p_wx_lit002m001p5` (stanja po lokacijama):** `centr_post_change`, `loc_post_change`, `prtn_post_change`.
- **`p_wx_lit002m001p6` (dijalog potvrde):** `button_ok`, `button_cancel`.
- **`p_wx_lit002m001pf1` (master procedure):** `open_balance`, `open_balance_fas`.

## 4. Česta pitanja i provere
- **Korisnik može samo da gleda artikle, ne može da menja?** Proveriti autorizaciju po formi u `CSS023` (`xcss023_mode = 'NO'` zaključava `p1` i `p2` u `when_new_form_instance`).
- **Jedan artikal treba da se knjiži na poseban konto zaliha (različit od tipa artikla u `LIN001M001`)?** Definisati konto na samom artiklu u `LIT002M001` (`p3` / `p4`), umesto promene opšteg pravila.
