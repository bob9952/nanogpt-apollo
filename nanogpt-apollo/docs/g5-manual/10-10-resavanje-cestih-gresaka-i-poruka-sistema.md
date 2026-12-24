# 10. Rešavanje čestih grešaka i poruka sistema

## 10. Rešavanje čestih grešaka i poruka sistema — Pregled
*Putanja: 10. Rešavanje čestih grešaka i poruka sistema | Obuhvat: `ALL,G5`*
Ovo poglavlje predstavlja praktični priručnik (Troubleshooting Cookbook) za najčešće sistemske poruke, upozorenja i blokade u Apollo G5. Svaka stavka povezuje tačnu šifru i tekst poruke iz tabele s3.slc004 (forma SLC004M001) sa PL/pgSQL funkcijom u bazi koja je okida, stvarnim uzrokom i korak-po-korak rešenjem u aplikaciji.

### Struktura šifara poruka u Apollo G5

Prefiks (TP)
 Značenje
 Primer
 
 
 APL:*
 Poslovna validacija ili blokada aplikacije (greška / upozorenje)
 APL:00005, APL:CDC001, APL:CDC026, APL:FCM004
 
 
 ALR:*
 Dijalog upozorenja, potvrde ili kontrole polja
 ALR:CDC006M001-3, ALR:CCM001M001-27, ALR:CDC006M200-4
 
 
 AUD:*
 Reviziona / statusna potvrda uspešne obrade
 AUD:00009 (Nalog je proknjižen)
 
 
 SCM002:* / DMS:* / CRM016:*
 Specifične poruke modula korisnika, DMS-a i CRM-a
 SCM002:001, DMS:0002, DMS:0005, CRM016:0108

### Podceline poglavlja

Podcelina
 Oblast
 Najčešće šifre
 
 
 10.1 Dokumenti, nabavka, prodaja i magacin
 Brojači, zaglavlje, zabranjeni periodi, partneri, artikli, zalihe i pick slip
 APL:CDC001, APL:CDC010, APL:CDC026, ALR:CDC006M001-3, APL:LIT002M001_2
 
 
 10.2 Finansije, nalozi, izvodi i cenovnici
 Ravnoteža naloga, rasknjižavanje, import izvoda, datumi cena i valutni izveštaji
 APL:00005, APL:FCM004, APL:FCM043, ALR:CDC006M200-4, APL:FCM080, APL:FCM087
 
 
 10.3 Osnovna sredstva, partneri, delovodnik i plate
 Redosled amortizacije, rashodovana OS, PIB/MB, delovodnik i parametri plata
 APL:FAS011, APL:FAS012, APL:FAS016, APL:LIT3, ALR:CCM001M001-27, APL:UKA001
 
 
 10.4 Korisnici, verzije, filteri, DMS i CRM
 Lozinke, zaštita BASE verzije, složeni filteri, zaključani DMS fajlovi i CRM pogodbe
 SCM002:001, APL:S001, DMS:0002, DMS:0005, DMS:0049, CRM016:0108

---

## 10.1 Greške u Dokument menadžeru, nabavci, prodaji i magacinu (CDC / LIT / LIN)
*Putanja: 10. Rešavanje čestih grešaka i poruka sistema -> 10.1 Greške u Dokument menadžeru, nabavci, prodaji i magacinu (CDC / LIT / LIN) | Obuhvat: `ALL,G5`*
Sledeća tabela obuhvata najčešće blokade prilikom kreiranja, snimanja, izmene i potvrde robnih i komercijalnih dokumenata (CDC006M004, CDC007D002, CDC006M005) i održavanja artikala i zaliha (LIT002M001, LIN001M001).

Šifra poruke
 Tačan tekst poruke (SLC004)
 PL/pgSQL funkcija
 Uzrok i korak-po-korak rešenje
 
 
 APL:CDC001
 Nije otvoren brojač za navedenu vrstu dokumenta.
 fs_lib2.inc_counter, p_wx_cdc006m200p1.document_number, p_wx_sal014m001p1.document_number
 Za tekuću fiskalnu godinu, O.J. i tip dokumenta (ili finansijskog naloga) nije definisan brojač. Otvorite CSS018M001 -> tab Dokument - Brojač (ili Finansijski nalog - Brojač), dodajte brojač za godinu i O.J., snimite (F10) i ponovite snimanje dokumenta.
 
 
 APL:CDC010
 Prethodno morate popuniti heder dokumenta
 p_wx_cdc006m004p1.autopos, autopos_new, autopos_nre
 Korisnik pokušava da doda stavke ili pokrene preuzimanje stavki pre snimanja zaglavlja u CDC006M004. Popunite obavezna polja zaglavlja (datum, partner, magacin) i pritisnite F10 pre prelaska na stavke.
 
 
 APL:CDC026
 Datum dokumenta se nalazi u periodu koji je zabranjen za knjiženje. Obratiti se šefu računovodstva.
 p_wx_cdc006m004p1.doc_when_validate_item, posting_trigger, p_wx_cdc006m200p1.check_posting_dtdoc
 Datum dokumenta/GK je pre datuma zabrane (DT1/DT2 u CCM005M001) ili je obračunski period zatvoren u CSS014M001. Ispravite datum dokumenta na otvoreni period ili zatražite od šefa računovodstva privremeno otvaranje perioda.
 
 
 APL:CDC060 / APL:CDC061
 Nije moguce menjati datum GK jer vec postoje dokumenti sa datumom GK / Nije moguce uneti datum GK pre datuma zabrane
 p_wx_cdc006m004p1.dtdoc_when_validate_item, dteff_when_validate_item
 Promena datuma GK na dokumentu krši hronologiju ili datum zabrane. Unesite validan datum u tekućem otvorenom periodu ili stornirajte dokument ako je već zatvoren.
 
 
 ALR:CDC006M001-3
 Partner kojeg ste odabrali ima status ZATVOREN i usled toga nije dozvoljeno njegovo biranje!
 p_wx_cdc006m004p1.check_prtn, prtn2_when_validate_item, p_wx_cdc006m200p3.prtn_when_validate_item
 Izabrani partner u CCM001M001 ima status ZATVOREN. Otvorite CCM001M001, proverite da li postoji nova aktivna šifra partnera ili (uz ovlašćenje) vratite status na AKTIVAN.
 
 
 APL:CDC018 / APL:CDC028
 Ne postoji partner! / Upozorenje! Izabrani partner je privremeno obustavljen !!!
 p_wx_cdc006m004p1.check_prtn, p_wx_cdc006m200p3.prtn_when_validate_item
 Uneta šifra partnera ne postoji (koristite F9 za LOV) ili je partner privremeno blokiran (npr. zbog dugovanja). Proverite status partnera u CCM001M001 i kredit kontrolu (LPK001D002).
 
 
 ALR:CDC006M005-1
 Dokument je knjižen nije moguće izvršiti promene.
 p_wx_cdc006m005p11.button_ok
 Pokušaj izmene (količine, cene, ugovora, PDV-a) preko CDC006M005 nad već proknjiženim dokumentom. Potrebno je najpre rasknjižiti nalog (ako je dozvoljeno u FCM008M004) ili uraditi storno dokumenta.
 
 
 ALR:CDC005
 Dokument nema sledeći dokument. Želite li da ga ipak zatvorite?
 p_wx_cdc006d001p2.button_close_open
 Ručno zatvaranje aktivnog dokumenta (npr. porudžbenice P03) u CDC006D001 pre realizacije. Potvrdite samo ako ostatak stavki zaista neće biti realizovan.
 
 
 APL:CDC046
 Iznos za navedenu jedinicu mere mora biti celobrojna vrednost. Biće primenjeno automatsko zaokruživanje.
 p_wx_cdc006m004p2.round_quanttr_cdc0072, p_wx_cdc007d002p2.round_quantseltr_cdc007
 Jedinica mere (npr. KOM) u CSS016M001 ne dozvoljava decimale. Unesite ceo broj ili proverite podešavanje jedinice mere / alternativne JM (LIT003M001).
 
 
 APL:CDC074
 U formi za potvrdu pick slipa se radi sa drugim magacinom
 p_wx_cdc006m004p1.centr_src_when_validate_item, p_wx_cdc006m004p2.centr_pos_when_validate_item
 Izabrani magacin na stavci/zaglavlju ne odgovara magacinu definisanom za tu formu pick slipa. Izaberite odgovarajuću stavku menija za vaš magacin ili ispravan CENTR_SRC.
 
 
 APL:LIT002M001_1
 Šifra koju ste dodeli već postoji. Dodelite novu šifru.
 p_wx_lit002m001p1.insert_data, olditem_when_validate
 Duplikat šifre artikla u LIT002M001. Proverite postojeći artikal prostim filterom ili unesite jedinstvenu šifru (ili tačku za automatsko numerisanje).
 
 
 APL:LIT002M001_2 / APL:LIT002M001_3
 Nije moguće izbrisati dati zapis, jer je stanje različito od 0 / postoje unete robne transakcije
 p_wx_lit002m001p3.delete_data
 Artikal ima promet ili zalihe i baza štiti integritet kartice. Ne brišite artikal — umesto toga u LIT002M001 isključite indikator Aktivan (STATE).
 
 
 ALR:008 / ALR:010 / ALR:011
 Pokretanje procedure otvaranja stanja? / Nije otvoreno ni jedno novo stanje / Broj novih otvorenih stanja je:
 p_wx_lin001m001p2.button_start, open_balance, open_balance_fas
 Kontrolne poruke masovnog otvaranja nultih stanja u LIN001M001. Ako je rezultat 0 (ALR:010), proverite da li za izabrani magacin i tip artikla već postoje stanja ili da li je uneto pravilo u gornjem bloku LIN001M001.

---

## 10.2 Greške u finansijama, glavnoj knjizi, izvodima i cenovnicima (FCM / CDC006M200 / FDC)
*Putanja: 10. Rešavanje čestih grešaka i poruka sistema -> 10.2 Greške u finansijama, glavnoj knjizi, izvodima i cenovnicima (FCM / CDC006M200 / FDC) | Obuhvat: `ALL,G5`*
Najčešći problemi u radu računovodstva odnose se na neravnotežu naloga za knjiženje (APL:00005), nedostatak konta zaliha, zabrane rasknjižavanja, automatski uvoz izvoda banke i validacije perioda cenovnika.

Šifra poruke
 Tačan tekst poruke (SLC004)
 PL/pgSQL funkcija
 Uzrok i korak-po-korak rešenje
 
 
 APL:00005
 Dokument nije u finansijskoj ravnoteži
 p_wx_fcm008m004p2.validate_balance, p_wx_sal014m001p1.validate_sal016_sal018
 Zbir Duguje nije jednak zbiru Potražuje na dokumentu (status Incorrect). Koraci: (1) U FCM008M004 kliknite Otvaranje (Opening) da vratite dokument u status Active; (2) Proverite tab Fin.Stavke — najčešći uzroci su: nedostaje podrazumevani konto zaliha za (O.J., tip artikla) u LIN001M001, pogrešna formula u FDC001M001 (tab FDC002), ili razlika od 0,01 din usled valutnog zaokruživanja; (3) Dopunite/ispravite stavku, snimite (F10), zatvorite (Correct) i proknjižite nalog.
 
 
 APL:00011
 Nije dozvoljeno brisanje konta. Postoji podredjeni konto!
 p_wx_fcm003m001p1.delete_data
 Sintetički konto u FCM003M001 ima otvorena analitička podkonta. Najpre uklonite (ili deaktivirajte) podređena konta ako nemaju knjiženja.
 
 
 APL:FCM004
 Izvod se može vratiti u neknjižen samo u slučaju kada je nalog otvoren ili aktivan
 p_wx_cdc006m200p2.unpost
 Finansijski nalog bankovnog izvoda (IZV) je već zatvoren ili proknjižen u FCM008M004. Najpre u FCM008M004 rasknjižite/otvorite nalog izvoda (u status Active), a zatim u CDC006M200 pokrenite vraćanje izvoda (UNPOST).
 
 
 ALR:CDC006M200-1
 Dokument je knjižen, nije moguće brisanje stavki dokumenta!
 p_wx_cdc006m200p4.button_clear, button_import, button_import1
 Izvod je već proknjižen i stavke su zaključane. Za izmenu ili ponovni import najpre vratite izvod u neknjiženo stanje (vidi APL:FCM004).
 
 
 ALR:CDC006M200-4
 Ne sme postojati nijedna uneta stavka pre automatskog importa!
 p_wx_cdc006m200p4.button_import, button_import1
 U donjem bloku stavki izvoda (CDC006M200) već postoje ručno uneti ili ranije uvezeni redovi. Kliknite akciju Brisanje svih stavki (button_clear) dok je izvod neknjižen, pa tek onda pokrenite automatski import.
 
 
 ALR:CDC006M200-5
 Greška prilikom prenosa fajla sa detaljima izvoda
 p_wx_cdc006m200p4.button_import1, button_import_ckb
 Izabrani bankovni fajl nije u očekivanom formatu za tu banku (npr. pogrešan tip fajla XML/TXT ili neispravno kodiranje znakova). Proverite format izvoda pre ponovnog učitavanja.
 
 
 APL:FCM043 / APL:FCM044 / APL:FCM045
 Sistem je u modu zabranjenog knjiženja/rasknjižavanja, a nemate dodatno ovlašćenje...
 p_wx_fcm008m004p1.key_comb_alt_v, p_wx_fcm008m004p2.f_action
 Globalni parametar STAT3 u CCM005M001 zaključava rasknjižavanje proknjiženih naloga. Samo korisnici sa specijalnim ovlašćenjem (CSS043M001 / CSS023M001) dobijaju potvrdu APL:FCM044 i mogu vratiti knjiženje; ostali rade storno naloga.
 
 
 APL:FCM064
 Datum naloga i dokumenata se može menjati samo na aktivnim nalozima.
 p_wx_fcm008m004p1.button_ok, p_wx_fcm008m004p11.button_ok
 Nalog je u statusu Correct, Verified ili Posted. Vratite nalog u status Active (dugme Otvaranje) da biste izmenili datum.
 
 
 APL:FCM080 / APL:FCM081
 Unos nije dozvoljen, pošto je datum početka važenja cene pre ili jednak današnjem danu / kraj pre početka
 p_wx_fcm009m001p1.check_fcm009_period
 U cenovniku (FCM009M001) datum početka važenja (DTEFF) mora biti budući datum (ili po pravilima kompanije), a DTEND >= DTEFF. Korigujte datume važenja cene i snimite (F10).
 
 
 APL:FCM087
 Kod sumarnog tabelarnog prikaza sa valutnim iznosima, obavezno je grupisati ili filtrirati po valuti!
 p_wx_fcm010r001p1.start_rep
 U parametrima izveštaja glavne knjige (FCM010R001) izabran je valutni prikaz bez valute, pa bi se sabirali iznosi u različitim valutama. Dodajte Valutu u jednu od grupa (G_1–G_6) ili unesite konkretnu valutu u filter.
 
 
 AUD:00009 / ALR:OP5
 KNJIŽENJE: Nalog je proknjižen / Uspešno je završeno formiranje početnog stanja.
 p_wx_fcm008m004p2.posting_current_fjrn, p_wx_fcm000u001p1.start_action
 Informativne potvrde uspešnog knjiženja naloga u glavnu knjigu odnosno uspešnog prenosa početnog stanja (FCM000U001).

---

## 10.3 Greške kod osnovnih sredstava, partnera, delovodnika i plata (FAS / CCM / UKA / SAL)
*Putanja: 10. Rešavanje čestih grešaka i poruka sistema -> 10.3 Greške kod osnovnih sredstava, partnera, delovodnika i plata (FAS / CCM / UKA / SAL) | Obuhvat: `ALL,G5`*
Pregled blokada u modulu osnovnih sredstava (FAS001M001), šifarniku partnera (CCM001M001), delovodniku (UKA003M002) i obračunu zarada (SAL).

Šifra poruke
 Tačan tekst poruke (SLC004)
 PL/pgSQL funkcija
 Uzrok i korak-po-korak rešenje
 
 
 APL:FAS011
 Datum događaja ne može biti manji od poslednjeg događaja
 p_wx_fas001m001p2.change_item_value
 U FAS001M001 unet je datum obračuna (STARTDT) stariji od već proknjiženog obračuna amortizacije/događaja. Unesite datum posle poslednjeg događaja ili (ako je korekcija neophodna) prvo obrišite poslednji obračun (vidi 7.6f).
 
 
 APL:FAS012
 Može se otvoriti samo poslednji događaj
 p_wx_fas001m001p1.open_fas001
 Apollo čuva hronološki lanac obračuna amortizacije. Nije moguće otvarati starije mesece bez prethodnog otvaranja/brisanja svih novijih obračuna redom unazad.
 
 
 APL:FAS016
 Moguće je obrisati samo poslednji datum za izabrani događaj.
 p_wx_fas001m001p1.delete_fas001
 Brisanje obračuna amortizacije u FAS001M001 dozvoljeno je isključivo za najnoviji datum. Prvo rasknjižite/obrišite finansijski nalog amortizacije, pa obrišite poslednji obračun.
 
 
 APL:LIT3
 Nije dozvoljena promena O.J. za osnovno sredstvo koje je rashodovano
 p_wx_lit002m001p1.centr_when_validate
 Osnovno sredstvo u LIT002M001 ima status rashodovanog (AD) i ne može se premeštati na drugu O.J. Ako je rashod bio pogrešan, prvo stornirajte/ponovo aktivirajte OS.
 
 
 ALR:CCM001M001-27
 Pravna lica moraju imati unesen PIB i matični broj
 p_wx_ccm001m001p1.check_input
 Pri snimanju pravnog lica u CCM001M001 nedostaje PIB ili Matični broj. Unesite oba podatka (ili ih automatski povucite putem NBS servisa CSS029D003).
 
 
 ALR:CCM001M001-16
 Telefon neće biti sačuvan jer mora imati između 6 i 15 cifara!
 p_wx_ccm001m001p3.prepare_tel, set_ccm004_row
 Broj telefona na tabu Telefon, Mejl u CCM001M001 sadrži nedozvoljene znake ili premalo/previše cifara. Unesite broj u standardnom formatu (npr. +381... ili 011..., 6–15 cifara).
 
 
 ALR:005
 Ovakav tip partnera već postoji ! Ne mogu biti dva partnera ovog tipa !
 p_wx_ccm001m001p1.cust_supp_when_validate_item
 Pokušaj otvaranja drugog partnera sa jedinstvenim sistemskim tipom (npr. sopstvena kompanija). Izaberite odgovarajući standardni odnos (Kupac, Dobavljač, Kupac i dobavljač).
 
 
 APL:UKA001
 Nije dozvoljeno brisanje date stavke zato što je vezana sa odgovarajućom fakturom
 p_wx_uka003m002p1.on_check_delete_master
 Zapis u delovodniku (UKA003M002) povezan je sa ERP ulaznom fakturom. Najpre uklonite vezu na fakturi (ako nije knjižena) ili ostavite zapis sa napomenom umesto brisanja.
 
 
 ALR:SAL_001
 Da li ste sigurni da želite da obrišete parametre obračuna?
 p_wx_sal001m002p1.delete_sal003, delete_sal003_empty
 Potvrda brisanja pripremljenih parametara obračuna u SAL001M002. Ako je obračun u SAL014M001 već izvršen i proknjižen, brisanje nije dozvoljeno pre storniranja obračuna.

---

## 10.4 Greške kod korisnika, verzija, filtera, DMS-a i CRM-a (SCM / SLC / DMS / CRM)
*Putanja: 10. Rešavanje čestih grešaka i poruka sistema -> 10.4 Greške kod korisnika, verzija, filtera, DMS-a i CRM-a (SCM / SLC / DMS / CRM) | Obuhvat: `ALL,G5`*
Pregled najčešćih sistemskih poruka pri administraciji korisnika (SCM002U001), izmeni metapodataka (SLC001/SLC002), radu sa složenim filterima (CRP009), DMS arhivom (DMS001M002) i CRM pogodbama (CRM016M001).

Šifra poruke
 Tačan tekst poruke (SLC004)
 PL/pgSQL funkcija
 Uzrok i korak-po-korak rešenje
 
 
 SCM002:001
 Šifra mora sadržati najmanje šest karaktera!
 p_wx_scm002u001p1.make_df_account
 Lozinka novog korisničkog naloga u SCM002U001 je kraća od 6 znakova. Unesite lozinku od najmanje 6 karaktera i ponovite kreiranje.
 
 
 APL:S001
 Nije dozvoljeno podešavanje BASE verzije
 p_wx_slc001m001p1 / slc002m001p1..p3 .check_before_delete_record
 Osnovna (BASE) sistemska verzija je zaštićena od izmene i brisanja. Sve korisničke izmene polja (SLC001M001) i menija (SLC002M001) pravite isključivo u korisničkoj verziji (npr. FIX ili verzija kompanije).
 
 
 APL:S035
 Nije pronađen fajl %1
 p_wx_slc001m001p1, p_wx_slc004m001p1
 Traženi eksterni fajl (šablon, izveštaj ili prilog) ne postoji na očekivanoj serverskoj putanji. Proverite putanju fajla i prava pristupa direktorijumu na serveru.
 
 
 APL:CRP006_2 / APL:CRP006_4
 Niste označili ni jednu stavku / Potrebno je izabrati filter
 p_wx_crp009m001p1.button_add_relation, button_save_relation, button_delete_relation
 U prozoru složenih filtera (CRP009M002) nije selektovan naziv filtera ili red pravila pre klika na izmenu/brisanje. Prvo kliknite željeni filter u listi, pa dodajte ili uredite pravilo.
 
 
 DMS:0002 / DMS:0006
 Dokument je nepromenljiv dok se ne objavi nova verzija fajla / Dokument je nepromenljiv
 p_wx_dms001m002p2.post_change_chck, post_change_dsc, post_change_immt, p_wx_dms001m002p4.delete_data
 Na dokumentu u DMS001M002 uključena je opcija Nepromenljiv ili je dokument odjavljen. Za izmenu sadržaja fajla morate otpremiti novu verziju fajla (tab Verzije -> Objava).
 
 
 DMS:0005
 Dokument je zakljucan
 p_wx_dms001m002p2.post_change_*, p_wx_dms001m002p4.delete_data
 Drugi korisnik je odjavio/zaključao fajl radi izmene ili je uključena zaštita Zaključan. Sačekajte objavu nove verzije ili zatražite od vlasnika/administratora otključavanje dokumenta.
 
 
 DMS:0047 / DMS:0049
 Da li ste sigurni da zelite da odjavite fajl? / Fajl se moze objaviti samo otpremom (upload-om) nove verzije fajla
 p_wx_dms001m002p2.post_change_chck
 Standardni tok verzionisanja u DMS001M002: prvo odjavite fajl (check-out, DMS:0047), izmenite lokalno, a zatim na tabu Verzije otpremite novu verziju (upload) da biste završili objavu (DMS:0049).
 
 
 CRM016:0011 / CRM016:0108
 Da li želite da potvrdite porudžbinu i kreirate dokument? / Dokument na osnovu ove porudžbine je već kreiran!
 p_wx_crm016m001p1.button_create_doc_pr02, button_create_doc_s04
 Konverzija CRM pogodbe/porudžbine (CRM016M001) u ERP dokument (S04 / PR02). Poruka CRM016:0108 sprečava duplo kreiranje ERP dokumenta iz iste pogodbe — otvorite već kreirani dokument u Dokument menadžeru (CDC006D001).
