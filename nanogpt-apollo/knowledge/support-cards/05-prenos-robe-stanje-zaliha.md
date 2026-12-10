# Prenos robe između magacina i provera stanja zaliha (I01 / I02 / LIN003D001)

Simptomi: prenos robe iz jednog magacina u drugi, međumagacinski prenos, transfer nalog, gde proveriti stanje zaliha i robnu karticu artikla.
Forma: Prenos zaliha (`I01` Transfer order / `I02` Stock transfer / `CDC006M004` sa otpremnim `CENTR_SRC` i prijemnim `CENTR_DEST` magacinom) i `LIN003D001` (Prikaz stanja artikala).
Proveriti:
1. Za prenos robe između magacina kreirati dokument prenosa (`I01` / `I02` ili odgovarajuću opciju `PRENOS IZMEDJU MAGACINA` u meniju konkretne instalacije) i uneti otpremni i prijemni magacin.
2. Stanje zaliha proveriti na formi `LIN003D001`: prvi blok prikazuje stanje po artiklu, organizacionoj jedinici (O.J.), datumu važnosti i partneru, a drugi tab prikazuje robnu karticu (ulaz, izlaz, saldo po dokumentima).
3. Ako nedostaje konto zaliha pri otvaranju stanja na magacinu, proveriti podrazumevani konto u `LIN001M001` ili pojedinačni izuzetak u `LIT002M001`.
Ako ne pomaže: pošaljite šifru artikla, otpremni/prijemni magacin i tip dokumenta prenosa.
Izvor: Apollo G4 ERP Users Guide v2.txt:2143-2145; cela dokumentacija.txt:2384-2422
