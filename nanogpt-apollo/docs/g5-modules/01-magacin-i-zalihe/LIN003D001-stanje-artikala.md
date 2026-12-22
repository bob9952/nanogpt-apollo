# LIN003D001 — Prikaz stanja artikala i robna kartica (Apollo G5)

Status: Nacrt za pregled (izvor: `p_wx_lin003d001*`, `cela dokumentacija.txt:2384-2422`).

## 1. Namena forme
Forma `LIN003D001` služi za pregled tekućih zaliha po artiklu i detaljne robne kartice (svih ulaza i izlaza po dokumentima).

## 2. G5 Webix inicijalizacija (`p_wx_lin003d001pf1.when_new_form_instance`)
1. Pokreće upit na glavnom bloku stanja: `execute_query('wx_lin003d001p1')`.
2. Registruje `on_check_delete` na `wx_lin003d001p1`.
3. Inicijalizuje parametre prikaza i zbirova (`check = 1`, `qtotal = 0`, `loc_qtotal = 0`, `total = 0`).

## 3. Blokovi i ključne funkcije
- **`p_wx_lin003d001p1` (stanje artikala):** Prikazuje zalihe po kombinaciji **artikal + organizaciona jedinica (O.J.) + datum važnosti + partner** (šifra/opis artikla, stanje, jedinica mere, konto zaliha, nabavna/prodajna cena, ukupan ulaz/izlaz). Ključne funkcije: `load_data`, `item_post_change`, `centr_post_change`, `prtn_post_change`, `fgrp_post_change`, `find_lacc`, `find_stock_dsc`, `qin1_minus_qout1_post_change`.
- **`p_wx_lin003d001p2` (robna kartica):** Za izabrani red iz bloka `p1` prikazuje hronološki promet po dokumentima (datum, broj dokumenta, ulaz `qin`, izlaz `qout`, saldo `qtotal`, partner, jedinična cena `stockpr`, duguje/potražuje). Ključne funkcije: `load_data`, `docno_post_change`, `qin_post_change`, `qout_post_change`, `qtotal_post_change`, `stockpr_post_change`, `debit_post_change`, `credit_post_change`.
- **`p_wx_lin003d001p3` (filter / kontrola prikaza):** `check1_when_checkbox_changed`, `post_change`.

## 4. Česta pitanja i provere
- **Gde proveriti zašto se količina ne slaže sa očekivanim stanjem?** Otvoriti `LIN003D001`, pronaći artikal i magacin u bloku `p1`, pa preći na drugi tab (`p2` — robna kartica) gde se vidi svaki dokument koji je napravio ulaz (`qin`) ili izlaz (`qout`) i tekući saldo (`qtotal`).
- **Artikal se pojavljuje u više redova za isti magacin?** Stanje se vodi po četvorci `(artikal, O.J., datum važnosti, partner)`, pa različiti rokovi trajanja ili komisioni partneri prave odvojene redove stanja.
