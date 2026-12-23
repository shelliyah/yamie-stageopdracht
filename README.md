# Yamie Pastabar stageopdracht

Dit is mijn website voor de stageopdracht van Yamie Pastabar. De website wordt in vijf stappen gemaakt. In deze branch staat stap 1: het menu en inloggen per rol.

## Wat werkt in stap 1?

Iedereen kan het menu bekijken zonder in te loggen. De gerechten staan in de groepen Pasta en Drinken. Bij elk gerecht staan een plaatje, naam, beschrijving en prijs.

Een klant kan zelf een account maken. Daarna kan de klant inloggen en uitloggen. Na het inloggen komt de klant op het klantenscherm. Bestellen komt pas in stap 2.

De eigenaar heeft een eigen scherm. Daar kan de eigenaar:

- een nieuw gerecht toevoegen;
- een gerecht aanpassen;
- de prijs veranderen;
- een gerecht aan- of uitzetten;
- een account maken voor de keuken of een bezorger.

Als een gerecht uit staat, ziet de klant het niet meer in het menu. Als de eigenaar de prijs verandert, ziet de klant meteen de nieuwe prijs.

De keuken en bezorger kunnen ook inloggen. Zij komen op hun eigen scherm. Die schermen zijn in stap 1 nog leeg, omdat hun werk in stap 2 komt.

## Rollen

Er zijn vier rollen:

- klant;
- eigenaar;
- keuken;
- bezorger.

De website controleert welke rol iemand heeft. Een klant kan niet naar het eigenaarsscherm gaan door zelf de link in te typen. Dan krijgt de klant een melding dat het scherm bij een andere rol hoort.

## Wachtwoorden en inloggen

Wachtwoorden staan niet als gewone tekst in de database. Ze worden eerst omgezet naar een hash. Bij het inloggen controleert de website of het ingevulde wachtwoord bij die hash past.

Als iemand ingelogd is, onthoudt de website dat met een sessie. Daardoor blijft iemand ook na het verversen van de pagina ingelogd.

Als het e-mailadres of wachtwoord fout is, laat de website een foutmelding zien.

## Database

Ik gebruik SQLite als database. Daarin staan de gebruikers, groepen en gerechten. In `DATAMODEL.md` staat hoe de tabellen met elkaar verbonden zijn.

## Website starten

Installeer eerst Flask:

```text
pip install -r requirements.txt
```

Start daarna de website:

```text
python app.py
```

Open daarna het adres dat in de terminal staat. Bij de eerste keer maakt de website zelf de database en de voorbeeldgerechten aan.

## Testaccount

Voor het eigenaarsscherm kan dit testaccount gebruikt worden:

- E-mailadres: `eigenaar@yamie.test`
- Wachtwoord: `Eigenaar123!`

## Nog niet gemaakt

Bestellen, bezorgen, openingstijden, voorraad en het rooster komen in de volgende stappen. Wachtwoord vergeten heb ik in stap 1 nog niet gemaakt.
