# 01. Opšte uputstvo i rad u Apollo G5

## 01. Opšte uputstvo i rad u Apollo G5
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 | Obuhvat: `ALL,G5`*
Apollo G5 je web-bazirani ERP sistem zasnovan na Webix interfejsu. Korisnik pristupa aplikaciji kroz standardni internet pregledač, a sadržaj stabla menija, dostupne forme i prava izmene podataka zavise od dodeljenih uloga i ovlašćenja korisničkog naloga.

### Prijava i radno okruženje

1. Prijava u sistem — Otvorite adresu Apollo G5 aplikacije u pregledaču, unesite korisničko ime i lozinku, pa potvrdite prijavu.
2. Levo stablo menija — Po prijavi prikazuje se hijerarhijsko stablo modula. Dvoklikom na stavku menija forma se otvara u novom tabu u centralnom radnom delu.
3. Sakrivanje menija — Klikom na strelicu u zaglavlju menija moguće je privremeno sakriti levi panel kako bi se dobila puna širina ekrana za rad sa tabelama.
4. Donja statusna traka — Prikazuje aktivnu kompaniju i korisnika, status Apollo lokalnog servisa (skener, digitalni potpis), profilnu sliku i indikator nepročitanih internih poruka.

Slika 1. Početni ekran Apollo G5 aplikacije sa stablom menija i radnim tabovima

### Struktura opšteg poglavlja

Podcelina
 Sadržaj
 Ključne forme
 
 
 1.1 Forme, paneli i kolone
 Tipovi panela (Tabela, Forma, Tabela-forma), raspored i snimanje kolona
 Sve G5 forme
 
 
 1.2 Komande, prečice i LOV
 Toolbar akcije, tastaturne prečice (F7, F8, F9, F10) i liste vrednosti
 Sve G5 forme
 
 
 1.3 Prosti i složeni filteri
 Pretraga u kolonama sa % i kreiranje sačuvanih složenih filtera
 CRP009M002
 
 
 1.4 Zadaci, kalendar i poruke
 Interni zadaci, kalendar događaja, poruke i podešavanje notifikacija
 CRP012D001, CRP013M001, CRP018M001, CRP020M001
 
 
 1.5 Izveštaji, Excel i BI
 Pokretanje štampe, izvoz tabela u Excel, Pivot tabele i grafikoni
 SCM100F001, BI (Pivot / Chart)
 
 
 1.6 Excel/CSV import i Podrška
 Masovni uvoz podataka iz Excel/CSV šablona i evidencija tiketa podrške
 IMP001M001, CRP003M001, TCC002M001

---

## 1.1 Elementi forme, tipovi panela i podešavanje kolona
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.1 Elementi forme, tipovi panela i podešavanje kolona | Obuhvat: `ALL,G5`*
Sve forme u Apollo G5 izgrađene su od standardnih panela (blokova) definisanih u metapodacima SLC001. Upoznavanje osnovnih tipova panela omogućava jedinstven način rada u svim modulima sistema.

### Osnovni tipovi panela

- Tabela (Grid) — Prikazuje više zapisa u redovima i kolonama. Svaki panel ima sopstvenu paletu alata za dodavanje, brisanje, filtriranje i osvežavanje podataka.
- Forma (Form) — Prikazuje detalje jednog izabranog zapisa sa poljima za unos, padajućim listama, datumima i dugmadima akcija.
- Tabela-forma (Master-Detail) — Najčešći raspored u ERP modulima: izbor reda u gornjoj tabeli automatski osvežava detaljne podatke ili stavke u donjem panelu ili susednom tabu.

[Slika 1. Primer master-detail forme sa gornjom tabelom i donjim panelom stavki | Slika za dopunu: G5_01_tipovi_panela.png]

### Podešavanje redosleda i vidljivosti kolona

1. Promena redosleda — Prevucite zaglavlje kolone mišem na željenu poziciju levo ili desno.
2. Sakrivanje i prikaz kolona — Desnim klikom na zaglavlje kolone otvorite listu svih kolona i isključite ili uključite željenu kolonu (precrtana ikonica oka označava skrivenu kolonu).
3. Trajno čuvanje podešavanja — Kliknite na ikonicu podešavanja (zupčanik) u zaglavlju panela, izaberite Podešavanje kolona -> Snimi podešavanje. Sačuvani raspored učitavaće se automatski pri svakom narednom otvaranju forme.
4. Vraćanje na podrazumevani izgled — Izaberite Podešavanje kolona -> Obriši podešavanje, a zatim ponovo otvorite formu.

Slika 2. Podešavanje i čuvanje rasporeda kolona u tabeli (G5)

### Omiljene forme i dokumentacija forme

Klikom na ikonicu zvezdice u zaglavlju otvorene forme forma se dodaje u ličnu listu omiljenih stavki (Omiljeno) radi bržeg otvaranja. Pomoć i dokumentacija vezana za aktivnu formu otvara se iz zaglavlja forme ili prečicom Alt+H.

---

## 1.1a Podešavanje kolona u tabeli — korak po korak
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.1a Podešavanje kolona u tabeli — korak po korak | Obuhvat: `ALL,G5`*
### Podešavanje redosleda kolona

Može se desiti da Vam ne odgovara dati raspored kolona, da li zbog preglednosti ili nekog drugog razloga možda će Vam odgovarati drugačiji raspored ponuđenih kolona. Željeni raspored ćete postići tako što ćete kliknuti na kolonu i prevući je ulevo/udesno do željene pozicije. Napomena: ne puštati levi klik tokom pomeranja.

Biće pokazan postupak na formi Pregled svih naloga za knjiženje.

[Slika 1. - Inicijalni raspored kolona]

Primera radi prevući ćemo kolonu Vrednost dok. do kolone Status (iz nekog razloga želimo da budu jedna do druge). Kao što je rečeno iznad kliknite levi klik na kolonu Vrednost dok. i vucite je udesno do kolone Status.

[Slika 2. - Pomeranje kolone]

Kada prevučete kolonu do željenog mesta, pustite levi klik.

[Slika 3. - Pomerena kolona]

Kao što se može videti, sada imamo drugačiji raspored kolona od početnog.

### Sakrivanje kolona

Na istoj formi ćemo pokazati kako možete sakriti kolone koje ne želite trenutno da vidite.

Da sakrijete kolonu kliknite desni klik negde u redu sa nazivima kolona (možete kliknuti desni klik i na kolonu koju želite da sakrijete). Pojaviće se lista sa nacrtanim okom i nazivima kolona. Kada oko nije precrtano kolona je vidljiva, kada je oko precrtano kolona se ne vidi.

Primera radi uklonićemo kolonu Korisnik, tako što ćemo u listi kliknuti na nju

[Slika 4. - Lista kolona]

Nakon klika kolone više nema i oko ispred nje je precrtano.

[Slika 5. - Uklonjena kolona Korisnik]

### Snimanje podešavanja

Ova podešavanja kolona su trenutna, što žnači da naredni put kada pokrenete formu, otvoriće se forma kao pre promene redosleda i uklanjanja kolone Korisnik. Da biste koristili podešavanje snimite ga.

Podešavanje kolona ćete snimiti tako što prvo kliknete na ikonicu za podešavanje (točkić) u desnom uglu, zatim kliknite na Podešavanje kolona, zatim na Snimi podešavanje, kao na slici ispod.

[Slika 6. - Snimanje podešavanja kolona]

Nakon snimanja u dodnjem desnom uglu će se pojaviti obaveštenje o uspešnom snimanju.

[Slika 7. - Uspešno snimljena podešavanja]

Naredni put kada budete otvarali formu na trenutak će se videti prvobitni raspored kolona i prvobitna vidljivost kolona.

[Slika 8. - Trenutak pre učitavanja snimljenih podešavanja]

Ali pre učitavanja podataka primeniće se podešavanja koja ste snimili, pa će se onda učitati podaci.

[Slika 9. - Snimljena podešavanja kolona su učitana]

Brisanje podešavanja

U slučaju da ste snimili podešavanja za neku formu ona će biti učitana svaki put kada otvorite tu formu.

Ako želite da obrišete podešavanja kolona kliknite na kružić za podešavanja, odaberite Podešavanje kolona, a zatim Obriši podešavanje.

[Slika 10. - Brisanje podešavanja]

U donjem desnom uglu ćete dobiti poruku da je podešavanje uspešno obrisano, a na sredini ćete dobiti poruku d amorate ponovo d aučitate formu da biste videli nova podešavanja (tj. početna, pre izmena koje smo napravili).

[Slika 11. - Poruka nakon obrisanog filtera]

---

## 1.2 Osnovne komande, prečice i liste vrednosti (LOV)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.2 Osnovne komande, prečice i liste vrednosti (LOV) | Obuhvat: `ALL,G5`*
Svaka forma u Apollo G5 podržava rad mišem preko palete alata (toolbar) kao i standardne tastaturne prečice za brz unos i pretragu podataka.

### Tastaturne prečice u Apollo G5 (Webix)

Prečica
 Akcija
 Opis
 
 
 F6
 Novi zapis (+)
 Dodaje novi prazan red u aktivnom bloku (ADD_ROW)
 
 
 Shift+F6
 Obriši zapis (-)
 Briše trenutno označeni red ako zapis nije zaključan ili knjižen (REMOVE_ROW)
 
 
 F4
 Kopiraj red
 Kopira vrednosti izabranog reda u novi zapis (COPY_ROW)
 
 
 F7
 Fokus u prosti filter
 Postavlja kursor u polje prostog filtera aktivne tabele
 
 
 F8
 Osveži / izvrši pretragu
 Primenjuje unete filtere i ponovo učitava podatke iz baze
 
 
 F9
 Lista vrednosti (LOV)
 Otvara šifarnik / listu dozvoljenih vrednosti za aktivno polje
 
 
 F10
 Snimi izmene
 Snima napravljene izmene u bazu podataka (isto kao ikonica diskete u gornjoj traci)
 
 
 Enter
 Ulazak / izlazak iz izmene ćelije
 U GRID tabeli pokreće ili potvrđuje izmenu selektovane ćelije
 
 
 Ctrl+Enter
 Povratak iz forme u tabelu
 U GRID_FORM bloku vraća prikaz iz detaljne forme (FORM) nazad u tabelu (GRID)
 
 
 Alt+D
 Veze robnih stavki
 U Dokument menadžeru (CDC006D001) otvara formu CDC007D004 za realizaciju i veze stavki
 
 
 Alt+9
 Veze dokumenata
 U Dokument menadžeru (CDC006D001) otvara formu CDC009D001 za pregled povezanih dokumenata
 
 
 Alt+V / Alt+1..8
 Kontekstne akcije forme
 Serverske prečice definisane na pojedinim formama (wx_lib1.key_comb_click)

### Rad sa listama vrednosti (LOV)

1. Postavite kursor u polje koje ima ikonicu lupe ili padajuću listu (npr. Partner, Artikal, Magacin, Konto).
2. Pritisnite taster F9 ili kliknite na ikonicu lupe desno od polja.
3. U otvorenom prozoru liste vrednosti suzite izbor kucanjem dela šifre ili naziva u polje filtera.
4. Dvoklikom na željeni red ili pritiskom na Enter izabrana vrednost i prateći opis automatski se upisuju u formu.

[Slika 1. Primer otvaranja liste vrednosti (LOV) na polju forme | Slika za dopunu: G5_01_lov_dijalog.png]

---

## 1.3 Prosti i složeni filteri (CRP009M002)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.3 Prosti i složeni filteri (CRP009M002) | Obuhvat: `ALL,G5`*
Pretraga podataka u tabelarnim panelima vrši se na dva načina: brzim prostim filterom u redu ispod zaglavlja kolona ili pomoću složenih sačuvanih filtera (CRP009M002).

### Prosti filteri u kolonama

1. U red filtera neposredno ispod naziva kolone unesite traženu vrednost.
2. Za tekstualna polja koristite džoker znak %: vrednost% (počinje sa), %vrednost (završava se sa) ili %vrednost% (sadrži bilo gde u tekstu).
3. Za datumske i numeričke kolone unosi se tačna vrednost. Unos kriterijuma u više kolona istovremeno povezuje uslove logičkim operatorom I (AND).
4. Pritisnite F8 ili kliknite ikonicu Refresh da biste primenili filter.
5. Za uklanjanje svih unetih kriterijuma kliknite na ikonicu podešavanja (zupčanik) i izaberite Obriši filter.

Slika 1. Pretraga podataka pomoću prostog filtera u zaglavlju kolona (G5)

### Složeni filteri (CRP009M002)

Složeni filteri omogućavaju kombinovanje operatora poređenja (>=, <=, =, je prazno, nije prazno), logičkih operatora AND i OR, grupisanje uslova i čuvanje filtera za višekratnu upotrebu.

1. Kliknite na dugme Filter u gornjoj traci panela i izaberite Konfiguracije.
2. Desnim klikom u listu filtera izaberite Dodaj stavku, unesite naziv filtera (npr. Dokumenti iznad 900.000) i kliknite Snimi i zatvori.
3. Selektujte novi filter, kliknite +ADD RULE, izaberite kolonu, operator poređenja i vrednost.
4. Po potrebi dodajte još pravila (AND ili OR) ili kliknite +ADD GROUP za složene uslove (npr. 1. ili 3. kvartal).
5. Kliknite Sačuvaj filter, zatvorite prozor i primenite filter izborom njegovog naziva iz padajuće liste Filter. Ponovnim klikom na isti naziv filter se isključuje.

Slika 2. Konfiguracija i primena složenog filtera

---

## 1.3a Prosti filteri — detaljni primeri
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.3a Prosti filteri — detaljni primeri | Obuhvat: `ALL,G5`*
Filter koji se nalazi na svakoj formi služi za pretragu (filtriranje) vrednosti i nalazi se odmah ispod naziva kolona (Slika 1.).

[Slika 1. - Filter na kolonama formi]

Filter funkcioniše tako što unesete vrednosti koje vas zanimaju i pritiskom na F8 (gornji red na tastaturi) zadati filteri se primene na podake. Filter možete primeniti i tako što kliknete na ikonicu Refresh , naravno nakon što prethodno unesete kriterijume za pretragu. Kod ovog pristupa ste mogli da birate datum koji je od interesa, da pretražujete brojevne vrednosti (npr. broj dokumenta ili iznos nekog ugovora), da odaberete neku stavku iz padajućeg menija, ili da pretražujete tekstualna polja.

/* Napomena: kao pokazni primer će biti korišćena forma PREGLED SVIH NALOGA ZA KNJIŽENJE*/

Najveću fleksibilnost pretrage kod ovog pristupa imaju tekstualna polja jer pored tačnog poklapanja unete reči dozvoljavaju i prepoznavanje dela teksta. Procenat je znak koji to omogućava, i ima sledeće značenje:

[Slika 2. - Primer pretrage tekstualnog polja]

Kod ostalih polja, koja nisu tekstualna, jedino možemo vršiti poređenje po jednakosti (za tačno određeni datum ili za tačno određeni broj stavke).

Još jedna bitna napomena je da ako filtrirate rezultat po više polja(kolona) direktno na formi, to je kao da koristite veznik I između tih polja, kao da ste rekli: „Želim da vidim sve rezultate kod kojih je datum 30.06.2015 i organizaciona jedinica je 01 i čiji je broj dokumenta jednak 1“.

[Slika 3. - Pretraga po kolonama]

Kriterijume možete obrisati odjednom. To ćete uraditi tako što ćete kliknuti na kružić za podešavanja i odabrati Obriši filter.

[Slika 4. - Brisanje kriterijuma za pretragu]

---

## 1.3b Složeni filteri — detaljni primeri
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.3b Složeni filteri — detaljni primeri | Obuhvat: `ALL,G5`*
### Kreiranje i primena filtera

Složeni filter olakšava i proširuje skup mogućnosti pretrage. Nalazi se u produžetku, sa desne strane, bara za rad sa podacima (dodavanje, brisanje, kopiranje). Klik na dugme Filter prikazuje padajuću listu sa postojećim filterima koje ste napravili, ako ih niste napravili videćete samo polje Konfiguracije.

[Slika 1. - Gde se nalazi složqni filter]

Snimljeni filteri olakšavaj rad na taj način što vam pružaju da klikom na filter ne morate da unosite pojedinačne vrednosti za pretragu (te vrednosti su zapaćene i biće odmah primenjene), dozvoljavaju Vam da koristite logički operator „ili“ i omogućavaju veći broj operatora za pretragu, takođe Vam omućava da grupišete više uslova i da radite sa tako formiranim grupama, o čemu sledi više u daljem tekstu.

Klikom na Konfiguracije otvara se prozor za rad sa filterima. Tu možete da dodajete, menjate i brišete filtere. Spisak filtera će na početku biti prazan. Kliknite desni klik na prazno polje ispod Spiska filtera i pojaviće se opcije: Dodaj stavku, Obriši stavku i Izmeni naziv.

[Slika 2. - Dodavanje novog filtera]

Klikom na Dodaj stavku otvoriće se novi prozor gde unosite naziv željenog filtera. Na primer: Ugovori veći od 900 000. Kliknite na Snimi i zatvori da sačuvate filter. A zatim kliknite na filter koji ste napravili da dodate logiku pretraživanja.

[Slika 3. - Ugovori veći od 900 000]

Ovo je primer jednostavnog filtera tako da će ispitivati samo jedno polje.

Kliknite na +ADD RULE. Pojaviće se prazno polje koje služi da odaberete koju ćete kolonu filtrirati. U ovom primeru će to biti Vrednost dok. Kada odaberete kolonu pojaviće se još jedno polje za unos operatora poređenja, odaberite >= (jer tražimo ugovore čija je vrednost veća od 900,000.00 din). Pojaviće se još jedno polje za unos vrenosti, tu unesite 900000. Na kraju kliknite Sačuvaj filter.

[Slika 4. - Postavljanje kriterijuma za vrednost]

Kliknite na Close da zatvorite prozor za rad sa složenim filterima.

Da primenite filter koji smo napravili kliknite na ikonicu za složeni filter i odaberite Ugovori veći od 900 000.

[Slika 5. - Primenite filter Ugovori veći od 900 000]

Videćete da su izlistani samo oni ugovori koji zadovoljaju zadati uslov.

[Slika 6. - Rezltati nakon primene filtera Ugovori veći od 900 000]

Da otklonite filter ponovite isti postupak kao kada želite da ga primenite. Kliknite na polje za složene filtere i „odštiklirajte“ primeni filter, odnosno kliknite ponovo na njega.

[Slika 7. - Uklanjanje filtera]

### Brisanje filtera

Kliknite na Konfiguracije, zatim kliknite desni klik na stavku (filter) koji želite da obrišete i odaberite Obriši stavku. Otvoriće se novi prozor gde ćete biti uputani da li želite da obrišete stavku ili da odustanete. Za brisanje odaberi Da.

[Slika 8. - Brisanje filtera]

### Izmena filtera

Funckioniše na način da možete izmeniti naziv, tako što kliknete desni klik na stavku iz liste i odaberete Izmeni naziv, unesete novi naziv i kliknete Snimi i zatvori.

[Slika 9. - Izmena naziva filtera]

Da izmenite logiku filtera kliknite levi klik na stavku i dodajte ili obrišite kriterijume za pretragu. Nakon zavšetka kliknite na Snimi i zatvori da sačuvate promene.

### Logički operator AND

Operator AND ima značenje I. Otvorite filter Ugovori veći od 900 000 i kliknite na +ADD RULE. Automatski je sa leve strane označeno And. U uslov ćemo dodati i Status za koji ćemo proveriti da li je Knjižen.

[Slika 10. - Izmena filtera i logički operator AND]

Sačuvajte filter. Interpretacija uslova je sledeća: Prikaži one podatke za koje važi da je vrednost dokumenta veća od 900 000 I (AND) da je nalog uknjižen.

Pretraživanje tekstualnih polja je funkcioniše isto kao što je opisano na početku poglavlja.

### Operator OR

Operator OR ima značenje ILI. Iskoristićemo ga da prikažemo one naloge čiji je Status Zatvoren-Neispravan ili Za brisanje. Napravićemo novi filter Neispravni / Za brisanje.

[Slika 11. - Filter neispravnih ili nalozi za brisanje]

Dodajte pravilo (+ADD RULE). Ispitivaćemo kolonu Status da li je jednaka vrednosti Zatvoren-Neispravan ILI (OR) je jednaka vrednosti Za brisanje (+ADD RULE).

[Slika 12. - Neispravni/za brisanje, logički uslov OR]

Kliknite na Sačuvaj filter da biste mogli da ga koristite.

### Operatori poređenja JE i NIJE

Poređenje vrednosti sa je i nije, služe da izlistaju one podatke koji za unetu kolonu (polje) imaju praznu, nepopunjenu vrednost. Tako da možemo pitati da li je polje prazno ili nije prazno. Napravite novu stavku u filterima sa nazivom Prazna vrednost dokumenta.

[Slika 13. - Prazna vrednost dokumenta]

Dodajte pravilo (+ADD RULE) koje ispituje polje vrednost, kao operaciju ispitivanja odaberite je i kao vrednost odaberite prazno iz padajuće liste. Nakon toga sačuvajte filter (klikom na Sačuvaj filter).

[Slika 14. - Prazna vrednost dokumenta logički uslov]

Primenite filter na formi. Biće izlistani oni podaci koji nemaju unetu vrednost dokumenta.

[Slika 15. - Primenjen filter prazna vrednost dokumenta]

Operator nije prazno će izlistati one podatke koji za ispitivanu kolonu imaju neku vrednost.

### Grupe

Grupe služe da povežemo više uslova u jednom filteru (više zasebnih logičkih celina). Na primer ako želimo da izlistamo naloge iz prvog i trećeg kvartala 2015. godine uradićemo sledeće. Napravićemo novi filter sa nazivom 1. i 3. kvartal 2015.

[Slika 16. - 1. i 3. kvartal kreiranje]

Ovde nas zanimaju oni nalozi čiji je datum između „01.01.2015. i 31.03.2015.“ + svi oni nalozi čiji je datum između „01.07.2015. i 30.09.2015.“. Ovde ćemo iskoristiti Grupe da bismo grupisali ove 2 logičke celine. Takođe ćemo iskoristiti oba logička operatora I i ILI. Prvi uslov će predstavljati prvi kvartal i smesti ćemo ga u grupu.

Kliknite na +ADD GROUP, zatim postavite uslov da je Datum veći ili jednak od 01. januara 2015. i dodajte još jedno pravilo (+ADD RULE) da je datum manji ili jednak od 31. marta 2015. Unutar grupe koristimo veznik I (AND).

[Slika 17. - 1. i 3. kvartal uslov za 1. kvartal]

Zatim kliknite na +ADD GROUP na koji strelica pokazuje, da napravite uslov za drugi kvartal (po istom principu) gde ćete u okviru druge grupe zadati uslov da je datum između 01. jula i 30 septembra

Obratite pažnju da se unutar grupa nalazi veznik AND (I), a između grupa veznik OR (ILI). Iako smo nazvali filter 1. i 3. kvartal, morali smo da iskoristimo operator ILI, jer u suprotnom ne bi dobili nikakav rezultat da je između stajalo I.

[Slika 18. - 1. i 3. kvartal celi uslov]

Sačuvajte i primenite pravilo.

[Slika 19. - 1. i 3. kvartal primenjen uslov]

---

## 1.4 Zadaci, kalendar, poruke i notifikacije
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.4 Zadaci, kalendar, poruke i notifikacije | Obuhvat: `ALL,G5`*
Apollo G5 sadrži ugrađene alate za internu saradnju: upravljanje zadacima (CRP012D001), kalendar događaja (CRP013M001), interne poruke (CRP018M001) i korisnička podešavanja obaveštenja (CRP020M001).

### Pregled sistemskih alata za saradnju

Forma
 Naziv
 Osnovne funkcije i ključna polja
 
 
 CRP012D001 / CRP012M001
 Moji zadaci / Zadaci
 Pregled dodeljenih zadataka (Prikaži moje, Novi, Pretraži, rok od/do, kategorija, dodavanje učesnika). Status završenog zadatka menja se isključivo iz kartice zadatka.
 
 
 CRP013M001
 Moj kalendar
 Dnevni, nedeljni i mesečni prikaz događaja i poziva; vezivanje događaja za partnere i poslovne prilike.
 
 
 CRP018M001 / CRP018M002
 Poruke
 Interna komunikacija kroz foldere Inbox, Sent, Drafts, Trash i grupe kontakata; slanje priloga i vraćanje poruka iz Trash-a.
 
 
 CRP020M001
 Podešavanja notifikacija
 Za svaki tip notifikacije korisnik bira prijem u aplikaciji (APP) i/ili putem e-pošte (MAIL).
 
 
 CRP027M001
 Zakazani zadaci
 Pregled i upravljanje automatskim periodičnim poslovima u sistemu.

### Rad sa internim porukama i profilnom slikom

- Otvaranje poruka — Kliknite na ikonicu oblačića sa brojem nepročitanih poruka u donjem desnom uglu ekrana i izaberite Prikaži poruke.
- Slanje priloga — U prozoru nove poruke kliknite Dodaj fajlove -> Akcije -> Upload fajla. Zatvaranje nedovršene poruke nudi snimanje u Drafts.
- Profilna slika — Klikom na ikonicu profila u donjem desnom uglu možete otpremiti ili ukloniti sopstvenu profilnu sliku.

Slika 1. Pregled zadataka i internih poruka u Apollo G5

---

## 1.4a Profilna slika korisnika
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.4a Profilna slika korisnika | Obuhvat: `ALL,G5`*
Aplikacija Vam pruža mogućnost postavljanja slike na Vašem nalogu. Slika će biti prikazana prilikom slanja poruka (i na još nekim formama). Dodavanje slike je prilično lako.

Potrebno je da imate sliku na vašem računaru, kako biste mogli da je dodate (Upload-ujete). U donjem desnom uglu kliknite na sličicu čovečuljka(Slika 1).

[Slika 1. - Gde se nalaze podešavanja]

Otvoriće se novi prozor sa opcijama Upload file(Slika 2.), koja služi za dodavanje slike, i Obriši koja služi za brisanje profilne slike. Kliknite na Upload file za dodavanje. Otvoriće se još jedan prozor koji Vam omogućava da sa računara postavite sliku. Kada odaberete sliku kliknite na Open.

[Slika 2. - Upload file]

[Slika 3. - Odabir slike za profil]

Na kraju pritisnite X i Vaša profilna slika je dodata.

[Slika 4. - Dodata profilna slika]

---

## 1.4b Interne poruke — korak po korak
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.4b Interne poruke — korak po korak | Obuhvat: `ALL,G5`*
Apollo G5 pruža mogućnost razmene poruka između korisnika u okviru aplikacije.

U donjem desnom uglu aplikacije se nalaze dva oblačića sa brojem, klikom na tu ikonicu i klikom na dugme Prikaži poruke otvara se tab za rad sa porukama. Broj iznad oblačića predstavlja broj nepročitanih poruka koje korisnik ima.

[Slika 1. - Otvaranje poruka]

Kada se otvore poruke u gornjem levom uglu se nalaze folderi za rad sa porukama: Inbox, Sent, Drafts, Trash i Grupe kontakata.

[Slika 2. - Otvoren tab Poruke]

Nova Poruka

/* Napomena: Novu poruku možete otvoriti iz Inboxa, Sent, Draft i Trash foldera.*/

Klikom na dugme Nova poruka otvara se novi tab sa sledećim poljima:

[Slika 3. - Nova poruka]

Tekst editor predstavlja polje za pisanje poruke.

Od opcija postoje strelice za vraćanje koraka unazad - undo (u neko prethodno stanje) ili pomeranje koraka unapred - redo (do poslednjeg stanja).

Naredna opcija Formats vam nudi listu pomoću koje možete menjati izgled teksta poruke tako što označite tekst koji želite da menjate (ako ne označite deo teksta menjaćete izgled cele poruke) i birate neku od opcija:

[Slika 5. - Text editor]

### Attachment - Dodak poruke

Klikom na Dodaj fajlove otvoriće se novi prozor. Da dodate neki fajl sa svog računara (sliku, dokument) kliknite na zeleno dugme Akcije, a zatim na Upload fajla(okačite fajl). Odaberite fajl(ove) koje želite da dodate u poruku.

[Slika 4. - Upload attachment, dodavanje dokumenata u poruku]

Otvoriće se novi prozor koji omogućava navigaciju kroz Vaš računar, odnosno omogućava odabir fajla za dodavanje u poruku koju želite da pošaljete. Kada odaberete fajl(ove) kliknite na dugme Open. Da izađete odavde bez dodavanja fajla(ova) kliknite na Cancel ili na X u gornjem desnom uglu prozora.

[Slika 5. - Odabir fajla za slanje u okviru poruke]

Nakon dodavanja fajla(ova), posle klika na Open, ovaj prozor će se zatvoriti. Sačekajte da se fajl(ovi) ubaci (popunjavanje zelenog bara na vrhu prozora i ispivanje poruke o uspešno ubačenom fajlu u donjem desnom uglu je znak da je fajl uspešno postavljen).

[Slika 6. - ubačeni fajlovi za slanje putem poruke]

Kada ste ubacili sve fajlove koje ste hteli kliknite na dugme Close.

Klikom na Pošalji poruka će biti poslata.

Ako se odlučite da odustanete od slanja poruke ili želite da nastavite kasnije pisanje kliknite na Zatvori tab. Otvoriće se poruka Da li želite da snimite poruku u 'DRAFTS' ? Ako kliknete na Da poruka će biti sačuvana u folderu Drafts i moći ćete da nastavite tamo gde ste stali. Ako odaberete Ne poruka neće biti sačuvana i nećete moći da je vratite.

### Inbox folder

Inbox predstavlja Sanduče, tu se nalaze primljene poruke. Ovde takođe broj u zagradi predstavlja broj nepročitanih poruka. Klikom na Inbox otvoriće se sve poruke. Poruke su sortirane po datumu dospeća.

Levi klik na poruku omogućava pregled primljene poruke. S obzirom da se ovde radi o pregledu izmene nisu dozvoljene. Jasno se vidi od koga je poruka primljena (kolona Od), Naslov poruke i Datum kada je poruka primljena.

[Slika 7. - Inbox folder]

Klikom na dugme Odgovori otvara se novi prozor koji izgleda isto kao prozor za Novu poruku (detaljnije u nastavku teksta). Razlika je što su Primalac i Naslov već popunjeni vrednostima iz primljene poruke na koju se odgovara. U delu za unos teksta odgovora se nalazi prepiska od ranije. Kada sastavite odgovor kliknite na dugme Pošalji i poruka će se poslati.

Ako se odlučite da odustanete od slanja poruke ili želite da nastavite kasnije pisanje kliknite na Zatvori tab. Otvoriće se poruka Da li želite da snimite poruku u 'DRAFTS' ? Ako kliknete na Da poruka će biti sačuvana u folderu Drafts i moći ćete da nastavite tamo gde ste stali. Ako odaberete Ne poruka neće biti sačuvana i nećete moći da je vratite.

[Slika 8. - da li želite da sačuvate poruku u Drafts]

### Sent folder

Sent predstavlja folder u kome se nalaze sve poruke koje ste poslali. Vidi se kome je poruka poslata (kolona Za), Naslov poruke kao i datum kada je poruka poslata.

[Slika 9. - Sent folder]

Pošto je tek otvoren folder Sent u delu za pregled sadržaja stoji: Nijedna poruka nije izabrana. Klikom na neku od poruka u tom delu će se prikazati njen sadržaj.

### Drafts folder

Drafts predstavlja folder sa porukama koje su u pripremi i još uvek nisu poslate. Klikom na poruku možete odabrati opciju Izmeni koja će vam u novom tabu omogućiti da nastavite pisanje poruke tamo gde ste stali.

[Slika 10. - Drafts folder]

### Trash folder

Svi folderi do sada imaju opciju za brisanje poruka. Poruke se, iz drugih foldera (Inbox, Sent, Drafts) mogu brisati pojedinačno ili više odjedanput, tako što štiklirate više poruka i kliknete na dugme Obriši. Brisanje poruka iz pomenutih foldera će za rezultat imati njihovo prebacivanje u Trash folder.

Trash folder ima istu funkciju kao Recycle bin na vašem računaru, tu se nalaze poruke koje ste obrisali iz Inbox, Sent ili Draft foldera, ali i dalje ih možete videti. Ako u Trash folderu odaberete poruku(e) i kliknete Obriši dugme, poruke će biti trajno obrisane i nećete moći da ih vratite. Poruke možete vratiti iz foldera odakle su došle tako što selektujete poruku i klinete dugme Vrati poruku. Obratite pažnju da samo jedna poruka može biti vraćenja u jednom trenutku, dok iz drugih foldera više poruka može biti obrisano odjedanput.

[Slika 11. - Brisanje poruka iz Trash foldera]

### Zajednički delovi kod svih opisanih foldera

Svi folderi imaju dugme Prilozi, koje ako poruka nema nikakvih priloga (dodataka, attachment) biće obojeno sivom bojom i nećete moći da kliknete na njega, a ako poruka sadrži neke priloge dugme će biti obojeno plavom bojom i klikom na dugme Prilozi otvoriće se novi prozor, kao onaj prilikom dodavanja fajla opisan u delu Attachment - Dodak poruke, gde ćete moći da listate priloge koje vam je neko poslao.

U svim, do sada opisanim folderima ispred poruka se nalazi kvadratić za označavanje poruka. Odabrane poruke će biti štiklirane. Ova opcija je pogodna za višestruko brisanje poruka, ali budite oprezni ako to radite.

/* Napomena: klikom na kvadratić u zaglavlju označićete sve poruke. */

U donjem levom uglu se nalazi kalendar koji vam omogućava filtriranje poruka po datumima. Možete odabrati neki određeni dan, ili opseg između 2 datuma. Ako filtrirate poruke po datumima štiklirajte polje iznad kalendara Prikaži sve da biste ponovo videli sve poruke.

[Slika 12. - Kalendar za filtriranje poruka]

### Grupe kontakata

Grupe kontakata – grupe vam omogućavaju da u njih dodate kontakte koje želite i olakšavaju vam slanje poruka (mejlova) u smislu da ne morate da navodite članove pojedinačno u polju Za, već možete samo navesti ime grupe u polju Grupa.

Efekat će biti isti – svi članovi grupe će se automatski dodati u polju Za bez da ih vi navodite. Prilikom slanja poruke klikom na polje za unos (u produžetku Grupa:) pojaviće se padajuća lista iz koje birate kojim grupama će poruka biti poslata.

Klikom na folder Grupe kontakata otvoriće se novi tab koji omogućava rad sa grupama.

Na gornjem panelu imate mogućnost za dodavanje, izmene i brisanje grupa.

Donji panel omogućava dodavanje i uklanjanje korisnika iz grupe.

Kada napravite grupu, dodajte u nju korisnike na donjem panelu. Dodavanje novih korisnika vrši se klikom iz ponuđene liste korisnika. Dodavanje, izmena i brisanje funkcionišu identično kao na ostalim formama sa kojima ste se susreli.

[Slika 13. - Kreiranje grupe kontakata]

Nakon kreiranja grupe, možete je koristiti u slanju poruka, tako što ćete je štiklirati kao na slici.

[Slika 14. - Korišćenje grupe prilikom slanja poruke]

---

## 1.5 Izveštaji, izvoz u Excel i BI (Pivot / grafikoni)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.5 Izveštaji, izvoz u Excel i BI (Pivot / grafikoni) | Obuhvat: `ALL,G5`*
Iz svake forme u Apollo G5 moguće je pokrenuti povezane Jasper/Oracle izveštaje, izvesti sadržaj tabele u Excel ili napraviti ad-hoc analitički prikaz preko Pivot tabele i grafikona.

### Pokretanje izveštaja (SCM100F001)

1. Otvorite formu i selektujte željeni zapis ili dokument, pa kliknite ikonicu štampača u gornjoj traci aplikacije.
2. U dijalogu parametara izveštaja (SCM100F001) u polju Izveštaj izaberite traženi izveštaj pomoću tastera F9 i potvrdite sa Enter kako bi se učitala parametarska polja.
3. Popunite parametre filtriranja (period, organizaciona jedinica, partner, tip dokumenta) i izaberite izlazni format (PDF, XLS/XLSX ili HTML).
4. Kliknite na dugme za pokretanje štampe.

[Slika 1. Izbor izveštaja, parametara i izlaznog formata | Forma: SCM100F001 | Slika za dopunu: G5_SCM100F001_parametri_izvestaja.png]

### Izvoz u Excel, Pivot tabele i grafikoni

- Izvoz tabele u Excel — Klikom na Excel ikonicu u paleti alata aktivne tabele preuzima se trenutni filtrirani pregled u .xlsx formatu.
- Pivot tabela — Iz menija podešavanja (zupčanik) izaberite Pivot. Prevlačenjem polja u zone Rows, Columns, Values i Filters formirajte zbirni izveštaj i po potrebi snimite konfiguraciju.
- Grafikoni (Chart) — Iz menija podešavanja izaberite Chart, definišite polje grupisanja (Group by), vrednosti (Values) i tip grafikona.

Slika 2. Analiza podataka u ugrađenom Pivot prikazu (G5 BI)

---

## 1.5a BI mogućnosti — pokretanje Pivota i grafikona (G5)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.5a BI mogućnosti — pokretanje Pivota i grafikona (G5) | Obuhvat: `ALL,G5`*
U ovoj sekcije opisane su BI (business intelligence) mogućnosti sistema. U sistemu postoje pivot tabele i čartovi koji služe za određena izručavanja i vizuelizaciju podataka.

Pivot tabele i čartovi mogu biti pokrenuti sa svake forme koja sadrži neke podatke.

Klikom na ikonicu koja se nalazi u krajnjem desnom uglu zaglavlja panela (zupčanik) otvara se padajući meni sa raznim opcijama. Klikom na opcije "Pivot tabela" ili "Chart" otvarju se dijalozi za dalja podešavanja pivota i čartova nad podacima forme.

---

## 1.5b Pivot tabele — konfiguracija i čuvanje (G5)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.5b Pivot tabele — konfiguracija i čuvanje (G5) | Obuhvat: `ALL,G5`*
Dijalog za pivot tabele se sastoji od nekoliko sekcija. Sekcija sa krajnje desne strane predstavlja listu prethodno kreiranih i sačuvanih konfiguracija pivota. Klikom na neku od ponuđenih konfiguracija na centralnoj sekciji otvara se pregled izabrane pivot tabele.

Konfigurisanje pivot tabele

Klikom na dugme za konfigurisanje, otvara se dijalog za podešavanje konfiguracije.

Sa leve strane ovog dijaloga nalazi se lista polja koja se nalaze na izabranoj formi. Ova polja pojedinačno mogu da se prevuku u neku od četiri ponuđene sekcije koje se nalaze sa desne strane.

- Columns - Polja prevučena na ovu sekciju postaće kolone u pivot tabeli koja se kreira.
- Rows - Polja prevučena na ovu sekciju postaće redovi u pivot tabeli koja se kreira.
- Filters - Polja prevučena na ovu sekciju postaće padajući meniji pomoću kojih će biti moguće filterisati podatke na pivot tabeli.
- Values - Polja prevučna na ovu sekciju postaće vrednosti u pivot tabeli. Jednostruki klik na prevučeno polje otvara padajući meni koji nosi sa sobom funkcije koja se mogu koristiti za računanje vrednosti.

Klikom na dugme "Apply" podešena konfiguracija pravi pivot tabelu na osnovu konfiguracije.

Ovako podešena konfiguracija daje sledeći rezultat.

Nazivi partnera su kolone pivot tabele. Nazivi gradova su redovi pivot tabele. Izračunate vrednosti predstavljaju prebrojane šifre partnera. Ovu pivot tabelu moguće je filterisati po nazivu države.

Nakon kreiranja tabele klikom na dugme Click to configure moguće je dodatno izmeniti konfiguraciju pivot tabele.

Konfiguracija pivot tabele može da se sačuva. Klikom na dugme "Snimanje konfiguracije pivota" otvara se dijalog za čuvanje trenutne konfiguracije. Kao parametar očekuje se da klijent unese naziv pod kojim želi da sačuva trenutnu konfiguraciju.

Klikom na dugme potvrdi, trenutna konfiguracija pivot tabele se čuva sa unešenim nazivom. Dugme close i otkaži izlaze iz režima čuvanja konfiguracije.

Nakon što je uspešno sačuvana, konfiguracija postaje vidljiva u listi sačuvanih konfiguracija.

Sačuvane konfiguracije mogu se i naknandno menjati. Za izabranu konfiguraciju iz liste, može se pokrenuti modifikovanje iste klikom na dugme za konfigurisanje. Nakon primenjenih izmena, postojeću konfiguraciju moguće je sačuvati klikom na dugme "Snimanje konfiguracije pivota". Nakon te akcije korisnik biva obavešten da je izabrana konfiguracija izmenjena porukom u donjem desnom uglu ekrana.

---

## 1.5c Grafikoni (Čartovi) — vizuelizacija podataka (G5)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.5c Grafikoni (Čartovi) — vizuelizacija podataka (G5) | Obuhvat: `ALL,G5`*
Dijalog za čartove, kao i za pivot tabele se sastoji od nekoliko sekcija. Sekcija sa krajnje desne strane predstavlja listu prethodno kreiranih i sačuvanih konfiguracija. Klikom na neku od ponuđenih konfiguracija na centralnoj sekciji otvara se pregled izabranog čarta.

Konfigurisanje čartova

Klikom na dugme za konfigurisanje, otvara se dijalog za podešavanje konfiguracije.

Sa leve strane ovog dijaloga nalazi se lista polja koja se nalaze na izabranoj formi. Ova polja pojedinačno mogu da se prevuku u neku od tri ponuđene sekcije koje se nalaze sa desne strane.

- Filters - Polja prevučena na ovu sekciju postaće padajući meniji pomoću kojih će biti moguće filterisati podatke na pivot čartu.
- Values - Polja prevučna na ovu sekciju postaće izračunatevrednosti za pivot tabeli. Jednostruki klik na prevučeno polje otvara padajući meni koji nosi sa sobom funkcije koja se mogu koristiti za računanje vrednosti.
- Group by - Polja prevučena na ovu sekciju biće polja po kojima će se grupisati izračunate vrednosti.

Takođe je moguće i odrediti boju vrednosti u čartu kao i sam izgled čarta.
Klikom na boju koja se nalazi sa leve strane neke od izabranih vrednosti, otvara se paleta boja odakle se može izabrati neka od boja jednostrukim klikom.

U padajućem meniju koji se nalazi u donjem desnom uglu ovog dijaloga, može da se izabere i kog tipa će da bude čart koji se kreira.

Klikom na dugme "Apply" podešena konfiguracija pravi čart na osnovu konfiguracije.

Ovako podešena konfiguracija daje sledeći rezultat.

Zbir svih šifara partnera su grupisane po gradovima. Pored toga, ovaj rezultat je moguće dodatno isfiltrirati po Državama pomoću definisanog filtera.

Nakon kreiranja čarta klikom na dugme Click to configure moguće je dodatno izmeniti konfiguraciju.

Konfiguracija čarta može da se sačuva. Klikom na dugme "Snimanje konfiguracije charta" otvara se dijalog za čuvanje trenutne konfiguracije. Kao parametar očekuje se da klijent unese naziv pod kojim želi da sačuva trenutnu konfiguraciju.

Klikom na dugme potvrdi, trenutna konfiguracija pivot tabele se čuva sa unešenim nazivom. Dugme close i otkaži izlaze iz režima čuvanja konfiguracije.

Nakon što je uspešno sačuvana, konfiguracija postaje vidljiva u listi sačuvanih konfiguracija.

Sačuvane konfiguracije mogu se i naknandno menjati. Za izabranu konfiguraciju iz liste, može se pokrenuti modifikovanje iste klikom na dugme za konfigurisanje. Nakon primenjenih izmena, postojeću konfiguraciju moguće je sačuvati klikom na dugme "Snimanje konfiguracije chart-a". Nakon te akcije korisnik biva obavešten da je izabrana konfiguracija izmenjena u donjem desnom uglu ekrana.

---

## 1.6 Uvoz podataka iz Excel/CSV fajlova (IMP001M001 / CRP003M001) i Podrška (TCC002M001)
*Putanja: 01. Opšte uputstvo i rad u Apollo G5 -> 1.6 Uvoz podataka iz Excel/CSV fajlova (IMP001M001 / CRP003M001) i Podrška (TCC002M001) | Obuhvat: `ALL,G5`*
Za masovno učitavanje podataka (rabati, odobrenja RM/RN, otpis osnovnih sredstava, stavke naloga JE ili šifarnici) Apollo G5 obezbeđuje standardizovani modul importa (IMP001M001) i definicije Master-Detail Excel šablona (CRP003M001), dok se prijava i praćenje zahteva korisničke podrške vodi u formi TCC002M001.

### Uvoz podataka iz Excel / CSV fajla (IMP001M001 i CRP003M001)

1. Priprema fajla po šablonu — Kolone u CSV/Excel fajlu moraju odgovarati tačnom redosledu definisanom za izabrani tip importa (npr. IMPORT_RABATA, IMPORT_ODOBRENJA_RM, IMPORT_ODOBRENJA_RN, OTPIS_PASTE_EXCEL). Struktura složenih šablona definiše se u CRP003M001.
2. Pokretanje uvoza (IMP001M001) — Iz menija otvorite odgovarajuću stavku importa, kliknite 1. Import i izaberite pripremljeni .csv ili .xlsx fajl.
3. Kontrola i potvrda — Sistem učitava redove u privremenu tabelu i označava eventualne greške (nepostojeća šifra artikla/partnera, neispravan format datuma). Nakon provere pokrenite obradu i snimanje u ciljne tabele.

Slika 1. Uvoz podataka iz CSV/Excel fajla (Import rabata) u formi IMP001M001

[Slika 2. Definisanje Master-Detail šablona za Excel import u CRP003M001 | Forma: CRP003M001 | Slika za dopunu: G5_CRP003M001_excel_template.png]

### Evidencija zahteva podrške (TCC002M001)

Kroz Sistem -> Podrška -> Pregled stavki - podrška (TCC002M001) korisnici prijavljuju i prate status otvorenih zahteva, izmena i intervencija sa pratećim komentarima i DMS prilozima.

[Slika 3. Pregled i praćenje zahteva korisničke podrške u TCC002M001 | Forma: TCC002M001 | Slika za dopunu: G5_TCC002M001_podrska.png]
