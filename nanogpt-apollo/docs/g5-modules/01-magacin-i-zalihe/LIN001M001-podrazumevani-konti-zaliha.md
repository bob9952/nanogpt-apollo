# LIN001M001 — Podrazumevani konti zaliha (Apollo G5)

Status: Nacrt za pregled (izvor: `p_wx_lin001m001*`, `Apollo G4 ERP Users Guide v2.txt:443-469`).

## 1. Namena forme
Forma `LIN001M001` definiše opšta pravila po kojima sistem automatski određuje konto zaliha za kombinaciju **magacina (organizacione jedinice)** i **tipa artikla** (materijal, roba, gotov proizvod...). Drugi tab pokreće proceduru za grupno otvaranje stanja zaliha sa početnom količinom 0.

## 2. G5 Webix inicijalizacija (`p_wx_lin001m001pf1.when_new_form_instance`)
1. Učitava postojeće definicije podrazumevanih konta: `execute_query('wx_lin001m001p1')`.
2. Na drugom tabu (`wx_lin001m001p2`) podrazumevano uključuje opciju otvaranja svih stanja (`CB_BALANCE = 1`) i isključuje pojedinačne filtere (`CB_CENTR = 0`, `CB_ITEM = 0`, `CB_ITTYPE = 0`, `CB_ITTYPE1 = 0`).
3. Zaključava polja opsega (`ITEM_FROM/TO`, `CENTR_FROM/TO`, `ITTYPE_FROM/TO`, `ITTYPE1_FROM/TO`) atributom `'D'` (disabled) dok je čekirano `CB_BALANCE = 1`.

## 3. Blokovi i ključne funkcije
- **`p_wx_lin001m001p1` (pravila podrazumevanih konta):** `load_data`, `insert_data`, `update_data`, `delete_data`, `centr_post_change` (magacin/O.J.), `combo_ittype` (tip artikla), `lacctyp_post_change` (tip kontnog okvira i konto zaliha).
- **`p_wx_lin001m001p2` (procedura grupnog otvaranja stanja):** `button_start` -> `start_open_balance` -> `open_balance` / `open_balance_fas`; checkbox okidači `cb_balance_when_cb_changed`, `cb_centr_when_checkbox_changed`, `cb_item_when_checkbox_changed`, `cb_ittype_when_cb_changed`.

## 4. Česta pitanja i provere
- **Greška pri knjiženju: sistem nije našao konto zaliha za artikal?** Kada je polje za konto u pravilu knjiženja prazno (`FDC001M001`), sistem prvo traži postojeće stanje artikla (artikal + O.J. + datum važnosti + partner). Ako stanje ne postoji, automatski ga kreira koristeći pravilo iz `LIN001M001` za kombinaciju magacina i tipa artikla. Ako ni tu nema reda, javlja grešku.
- **Kako otvoriti stanja samo za jedan magacin ili opseg artikala?** Na drugom tabu (`wx_lin001m001p2`) odčekirati `CB_BALANCE`, uključiti željeni filter (`CB_CENTR` ili `CB_ITEM`), uneti opseg `FROM`/`TO` i kliknuti `Start` (`button_start`).
