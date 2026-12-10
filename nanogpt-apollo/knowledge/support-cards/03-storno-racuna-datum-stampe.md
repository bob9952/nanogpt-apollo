# Pogrešan datum na štampi storno računa (izveštaj / šablon štampe)

Simptomi: na odštampanom storno računu izlazi stari datum izdavanja umesto datuma storniranja, štampa povlači datum prometa sa originalnog računa, greška na štampi dokumenta.
Forma: Unos/storno dokumenta (`CDC006M004`) i odgovarajući šablon štampe (report).
Proveriti:
1. Prvo proveriti u samoj formi dokumenta (`CDC006M004`) koja su polja datuma popunjena na zaglavlju storno računa (datum dokumenta, datum prometa / valute).
2. Ako su datumi u formi ispravni, a samo na odštampanom PDF-u izlazi datum sa originalnog računa, uzrok je u definiciji šablona štampe (report upit/polje) a ne u korisničkom podešavanju.
3. Izmene polja na šablonu štampe radi razvoj/podrška na konkretnoj instalaciji.
Ako ne pomaže: pošaljite broj i tip storno dokumenta, sken/PDF štampe i naziv izveštaja (reporta).
Izvor: cela dokumentacija.txt:3549-3565; SW3 CDC006M004
