# Povezivanje uplate i fakture — otvorene stavke (FCM012M001 / CDC006M200)

Simptomi: kupac je uplatio fakturu ali stavka i dalje stoji kao otvorena, zatvaranje otvorenih stavki, povezivanje uplate sa više računa, delimična uplata.
Forma: `FCM012M001` (Zatvaranje finansijskih stavki) ili `CDC006M200` (Unos izvoda -> blok `Dokumenti veze`).
Proveriti:
1. Prilikom unosa izvoda u `CDC006M200` uneti konto i partnera na bloku stavki izvoda, zatim na bloku `Dokumenti veze` kliknuti `Povezivanje sa više stavki` i izabrati otvorene fakture.
2. Za naknadno ručno povezivanje otvoriti `FCM012M001`: levim klikom izabrati stavku uplate (crvena), desnim klikom `uzmi`, zatim levim klikom stavku fakture (zelena) i desnim klikom `spusti`.
3. Kod delimične uplate ili preplate sistem automatski deli stavku na zatvoreni deo i otvorenu razliku (avans/ostatak).
Ako ne pomaže: pošaljite konto, šifru partnera, broj izvoda i broj fakture.
Izvor: cela dokumentacija.txt:4922-4940; cela dokumentacija.txt:5963-5975
