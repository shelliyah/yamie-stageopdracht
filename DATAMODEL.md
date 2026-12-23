# Datamodel stap 1

```mermaid
erDiagram
    GROEPEN ||--o{ GERECHTEN : "heeft"

    GEBRUIKERS {
        int id
        string naam
        string email
        string wachtwoord
        string rol
    }

    GROEPEN {
        int id
        string naam
    }

    GERECHTEN {
        int id
        int groep_id
        string naam
        string beschrijving
        int prijs_cent
        string afbeelding
        int actief
    }
```

## Uitleg

In de tabel `gebruikers` staan alle accounts. De rol bepaalt welk scherm iemand mag zien: klant, eigenaar, keuken of bezorger. Het wachtwoord staat als hash in de database.

In de tabel `groepen` staan de groepen van het menu, bijvoorbeeld Pasta en Drinken.

In de tabel `gerechten` staan alle gerechten. Met `groep_id` weet de website bij welke groep een gerecht hoort. De prijs staat in centen, bijvoorbeeld 1250 voor € 12,50. Met `actief` bepaalt de eigenaar of klanten het gerecht mogen zien.
