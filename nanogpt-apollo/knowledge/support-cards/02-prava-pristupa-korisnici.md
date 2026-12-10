# Zaključavanje forme i prava pristupa po korisniku (SCM002 / privilegije)

Simptomi: zaključati formu za promene, ostaviti pravo izmene samo jednom korisniku, read-only pristup za ostale naloge, dodela ili oduzimanje privilegija.
Forma: Administracija korisnika, grupa i prava pristupa (zahteva administratorski nalog).
Proveriti:
1. Dodavanje ili izmenu privilegija može izvršiti isključivo nalog sa administratorskim pravima.
2. Za ograničavanje izmene na jedan nalog potrebno je razdvojiti prava na nivou korisničke grupe / uloge (pravo čitanja vs. pravo pisanja/izmene) za konkretnu formu ili meni stavku.
3. Za dokumente u DMS modulu (npr. zaključavanje pojedinačnog dokumenta) koriste se check-box opcije `Zaključan` i `Nepromenljiv` na panelu `Osobine` (zahteva pravo pisanja i zabrane izmene).
Ako ne pomaže: pošaljite naziv korisničkog naloga, tačnu šifru forme ili menija i verziju instalacije.
Izvor: G5 Igorl.txt:7059-7075; G5 Igorl.txt:7731-7732
