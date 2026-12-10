# Zaključavanje forme i prava pristupa po korisniku (SCM002 / CSS023)

Simptomi: zaključati formu za promene, ostaviti pravo izmene samo jednom korisniku, read-only pristup za ostale naloge, dodela ili oduzimanje privilegija, autorizacije po formama.
Forma: `SCM002` (korisnici) i `CSS023` (autorizacije po formama — zahteva administratorski nalog).
Proveriti:
1. Dodavanje ili izmenu privilegija može izvršiti isključivo nalog sa administratorskim pravima.
2. Korisnički nalozi se vode u `SCM002`, a prava pristupa i ograničenja izmene po pojedinačnim formama (read-only vs. pravo izmene za konkretan nalog) podešavaju se kroz `CSS023` (autorizacije po formama).
3. Za zaključavanje pojedinačnog DMS dokumenta (ne ERP forme) koriste se check-box opcije `Zaključan` i `Nepromenljiv` na panelu `Osobine`.
Ako ne pomaže: pošaljite naziv korisničkog naloga (`SCM002`), tačnu šifru forme i verziju instalacije.
Izvor: G5 Igorl.txt:7059-7075; G5 Igorl.txt:7731-7732; Apollo SW3 metadata (SCM002/CSS023)
