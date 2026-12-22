# LIT001M001 — Grupe artikala (Apollo G5)

Status: Nacrt za pregled (izvor: `p_wx_lit001m001*`, `Apollo G4 ERP Users Guide v2.txt`).

## 1. Namena forme
Forma `LIT001M001` služi za otvaranje, pregled i održavanje hijerarhije grupa (familija) artikala. Grupe definisane ovde kasnije se dodeljuju artiklima u formi `LIT002M001`.

## 2. G5 Webix inicijalizacija (`p_wx_lit001m001pf1.when_new_form_instance`)
Prilikom otvaranja forme master paket `p_wx_lit001m001pf1.when_new_form_instance()` izvršava sledeće korake:
1. Postavlja koren stabla grupa u bloku `wx_lit001m001p3`: `FGRP = '000'` i popunjava opis `DSC` preko `p_wx_lit001m001p3.fgrp_post_change('000')`.
2. Zaključava blok `wx_lit001m001p1` za direktno dodavanje i brisanje (`insert = false`, `delete = false`).
3. Registruje `row_changed` okidač na `wx_lit001m001p1` i pokreće učitavanje podataka (`execute_query('wx_lit001m001p1')`).

## 3. Blokovi i ključne funkcije
- **`p_wx_lit001m001p1` (nadređene grupe / pregled):** `load_data`, `update_data`, `row_changed`, `post_change`, `lit001_dsc_ccm012`. Direktno dodavanje i brisanje je onemogućeno pri otvaranju forme.
- **`p_wx_lit001m001p2` (podređene grupe — unos novih grupa):** `load_data`, `insert_data`, `update_data`, `delete_data`, `post_change`. Ovde se dodaju nove podređene grupe artikala (šifra grupe i opis).
- **`p_wx_lit001m001p3` (navigacija i stablo grupa):** `fgrp_post_change`, `button_open_tree` (otvaranje stabla grupa), `button_reload_lit001` (osvežavanje stabla).

## 4. Česta pitanja i provere
- **Kako otvoriti nove grupe za artikle?** Otvoriti `LIT001M001`, izabrati nadređenu grupu (ili koren `000` preko stabla `button_open_tree`), pa u bloku podređenih grupa (`wx_lit001m001p2`) uneti šifru i opis svake nove grupe i sačuvati.
- **Zašto ne mogu da dodam red u gornjem bloku (`p1`)?** `when_new_form_instance` namerno zabranjuje `insert` i `delete` na `wx_lit001m001p1`; nove grupe se unose kao podređene u `wx_lit001m001p2`.
