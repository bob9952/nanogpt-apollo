# Apollo support cards

One card = one recurring support question, written the way users ask it.
Cards are indexed with the manuals (`prepare --manual knowledge/support-cards/<file>.md`).

## Rules

- 10-20 lines. Serbian Latin. One problem per card.
- `Simptomi:` lists the user's own words (from real tickets, emails, chat).
- Every check must come from a manual line range or an SW3 export file. Put it in `Izvor:`.
- No customer names, account numbers, or live balances.
- Do not copy questions or reference answers from `docs/serbian-support-cases.json`.
  Cards written from the evaluation set make the benchmark score meaningless.
  Write cards from real tickets, then measure them on the evaluation set.

## Template

```markdown
# <Kratak naziv problema> (<FORMA>)

Simptomi: <kako korisnik pita, 3-5 varijanti>
Forma: `<FORMA>` (<putanja u meniju>)
Proveriti:
1. <provera>
2. <provera>
3. <provera>
Ako ne pomaže: pošaljite <podaci koje podrška treba>.
Izvor: <fajl>:<linije>; <fajl>:<linije>
```
