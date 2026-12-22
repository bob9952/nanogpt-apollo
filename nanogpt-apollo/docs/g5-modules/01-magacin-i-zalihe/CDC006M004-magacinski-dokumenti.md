# CDC006M004 — Magacinski dokumenti: prijem, otprema i prenos robe (Apollo G5)

Status: Nacrt za pregled (izvor: `p_wx_cdc006m004*`, `cdc012`/`fdc001`, `SLC001`, `Apollo G4 ERP Users Guide v2.txt:2143-2145`).

## 1. Namena forme
`CDC006M004` je univerzalna forma za unos i knjiženje robno-materijalnih i komercijalnih dokumenata (prijemnice, otpremnice, međumagacinski prenosi `I01`/`I02`/`TB`, fakture, storno dokumenti). Konkretan izgled ekrana, vidljiva polja i pravila knjiženja zavise od argumenta menija (`code1` -> `cdc012.docgrp` -> `(doc, docmode)` i `fdc001`).

## 2. G5 Webix inicijalizacija (`p_wx_cdc006m004pf1.when_new_form_instance`)
1. Čita argumente menija `global_code1` (grupa dokumenta, npr. `TB`, `S06S2`, `P05P01`, `IF4S2`) i `global_code2` (npr. podrazumevani magacin/O.J. `01` ili `105`).
2. Iz tabele `cdc012` za `docgrp = global_code1` određuje tip i režim dokumenta `(doc, docmode)` (npr. `TB`/`TB`, `S06`/`S2`, `P05`/`P01`).
3. Hoda uz `scm004` hijerarhiju verzija (`POSTACG -> TEKO -> FIX1 -> FIX -> BASE`) da učita naziv menija (`slc002`/`slc011`) i komponente ekrana (`wx_lib3.json_slc001`: prvo `(doc, docmode)`, zatim šablon `('610','1')`, zatim `(code1, code2)`, na kraju `('!','!')`).
4. Proverava korisničke autorizacije (`CSS023` / `check_form_authority` / `set_form_authority`).

## 3. Blokovi i ključne funkcije
- **`p_wx_cdc006m004p1` (zaglavlje dokumenta) + `p1pc` (opisi polja):**
  - Prenos između magacina koristi polja **`CENTR_SRC`** (*Iz magacina / otpremni magacin*) i **`CENTR_DEST`** (*U magacin / prijemni magacin*), validirana preko `centr_src_when_validate_item` i `centr_dest_when_validate_item`.
  - Ključne procedure: `posting` / `post_doc` (knjiženje), `copy_doc_storno` (izrada storno dokumenta), `check_fin_journal_proc`, `check_condition_header_commit`, `restrict_document_changing`, `before_rep_start` (priprema štampe).
- **`p_wx_cdc006m004p2` (stavke dokumenta) + `p2pc` (iznosi/opisi):**
  - `item_when_validate_item`, `quant_when_validate_item`, `amuncurr_when_validate_item`, `lacc_when_validate_item`, `check_realized_quant_cdc007`, `default_values`.
- **`p_wx_cdc006m004p3` (akciona dugmad):**
  - `button_post` / `post_when_button_pressed` (knjiženje), `button_unpost` (otknjižavanje), `button_fin` (finansijske stavke), `button_relation` (dokumenti veze), `button_item_sel` (izbor artikala), `button_bom`, `button_dms`.

## 4. Česta pitanja i provere
- **Kako uraditi prenos robe između magacina?** Otvoriti odgovarajuću opciju prenosa iz menija (`I01`/`I02` ili `PRENOS IZMEDJU MAGACINA - TB` za željeni magacin), u zaglavlju (`p1`) uneti otpremni magacin (`CENTR_SRC`) i prijemni magacin (`CENTR_DEST`), dodati artikle i količine u stavkama (`p2`), zatim proknjižiti (`button_post`). Stanje proveriti u `LIN003D001`.
- **Dokument ne može da se proknjiži?** Proveriti finansijski balans (duguje = potražuje u `button_fin` / `FCM008M003`) i da li postoji konto zaliha za artikal na tom magacinu (`LIN001M001` / `LIT002M001`).
