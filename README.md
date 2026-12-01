# Statistik-Projekt-Nicole

Individuelle Projektarbeit Statistik 2 (Hochschule Luzern)

# Vorhersage der Ersteintritte bei der Bergbahn Sattel Hochstuckli

## Kurzbeschreibung

Dieses Projekt untersucht, wie zuverlässig ein Prognoseprogramm die Anzahl der Ersteintritte bei der Bergbahn Sattel Hochstuckli vorhersagt. Dazu werden die prognostizierten Werte mit den tatsächlich gezählten Ersteintritten verglichen.

Im Zentrum steht die Frage, ob die Vorhersage systematisch von der Realität abweicht. Die Analyse kombiniert einen Hypothesentest mit Regressionsmodellen (OLS und GLM).

## Fragestellung

1. Unterscheidet sich die vorhergesagte Anzahl Ersteintritte systematisch von der tatsächlich beobachteten Anzahl?
2. Wie gross sind die Abweichungen im Durchschnitt, und streuen sie stark?
3. Welche Faktoren erklären die Abweichungen, zum Beispiel Wochentag, Temperatur, Wetter oder Reservationen?
4. Eignet sich ein GLM für Zähldaten besser als ein klassisches OLS-Modell?

## Hypothesen

- **Nullhypothese \(H_0\):** Der mittlere Unterschied zwischen Prognose und tatsächlichem Wert ist null (Vorhersage im Mittel unverzerrt).
- **Alternativhypothese \(H_1\):** Der mittlere Unterschied ist ungleich null (systematische Abweichung).

Je nach Verteilung der Differenzen wird ein gepaarter t-Test oder ein Wilcoxon-Vorzeichen-Rang-Test verwendet. Zusätzlich werden Bias, MAE und RMSE berechnet.

## Daten und Datenaufbereitung

### Rohdaten (lokal gespeichert)

Die Rohdaten bestehen aus **106 JSON-Dateien** (`Untitled-1` bis `Untitled-106`). Jede Datei enthält eine Prognose-Abfrage mit Wetterprognose, Standort (Mostelberg) und Tagesprognosen.

**Die Untitled-Dateien sind nicht im Repository enthalten.** Sie liegen nur lokal bei mir im Ordner `Projekt Dateien`. Grund: Es sind viele Einzeldateien, und der bereinigte Datensatz enthält bereits alle relevanten Informationen. Der Ordner steht in der `.gitignore`.

### Verarbeitung mit `Daten.py`

Das Skript `Daten.py` erledigt folgende Schritte:

1. Alle `Untitled-*`-Dateien aus `Projekt Dateien` einlesen
2. Die verschachtelten Tagesprognosen in eine flache Tabelle umwandeln
3. Nur die benötigten Spalten behalten
4. Tage mit `keinBetrieb = true` entfernen, da die Bahn an diesen Tagen nicht gefahren ist
5. Prognose und tatsächlichen Wert gegenüberstellen und die Abweichungen berechnen
6. Das Ergebnis als `prognose_vs_tatsaechlich.csv` speichern

### Kennzahlen zur Datenaufbereitung

| Schritt | Wert |
|---|---|
| Eingelesene Dateien | 106 |
| Entfernte Zeilen mit `keinBetrieb = true` | 77 |
| Gespeicherte Betriebstage | 665 |
| Tage mit tatsächlichem Wert | 665 |

### Variablen im Datensatz

| Variable | Beschreibung |
|---|---|
| `datum` | Tag der Beobachtung |
| `bezeichnung` | Bezeichnung der Kennzahl (hier: Ersteintritte) |
| `ort` | Wetterort der Prognose (Mostelberg) |
| `prognose` | Vom Programm vorhergesagte Anzahl Ersteintritte |
| `tatsaechlicherWert` | Tatsächlich gezählte Anzahl Ersteintritte |
| `prognoseZeit` | Zeitpunkt, zu dem die Prognose erstellt wurde |
| `temperaturMax` | Maximale Tagestemperatur |
| `temperaturMin` | Minimale Tagestemperatur |
| `wetter` | Wetterkategorie |
| `anzahlReservationen` | Anzahl Reservationen |
| `anzahlReservationPersonen` | Anzahl reservierter Personen |
| `fehler` | Prognose minus tatsächlicher Wert (positiv = Prognose zu hoch) |
| `abweichung_abs` | Absoluter Prognosefehler |
| `abweichung_prozent` | Absoluter Fehler in Prozent des tatsächlichen Werts |
| `wochentag` | Wochentag aus `datum` abgeleitet (Montag bis Sonntag) |
| `wochenende` | `True` für Samstag und Sonntag, sonst `False` |
| `monat` | Monat aus `datum` abgeleitet (1 bis 12) |

Wochentag, Wochenende und Monat werden im Skript direkt aus `datum` abgeleitet.

## Methoden

1. **Deskriptive Auswertung:** Vergleich von Prognose und tatsächlichem Wert, Bias, MAE, RMSE, grafische Darstellung.
2. **Hypothesentest:** Prüfung, ob die mittlere Differenz von null abweicht. Vorher wird die Normalverteilung geprüft.
3. **Regressionsmodelle:**
   - **OLS:** Der Fehler oder der tatsächliche Wert wird durch Wochentag, Wochenende, Monat, Temperatur, Wetter und Anzahl Reservationen erklärt.
   - **GLM:** Poisson- oder Negativ-Binomial-Modell für Zähldaten, mit Prüfung auf Überdispersion.

Die Modelle werden anhand von Residualdiagnostik, Signifikanz der Koeffizienten und Modellgüte verglichen.

## Zwischenergebnisse (Stand Woche 1)

| Kennzahl | Wert |
|---|---|
| Bias (mittlerer Fehler) | -15.4 |
| MAE | 232.2 |
| Median der absoluten Abweichung | 147.0 |
| RMSE | 337.7 |
| MAPE | 96.6 % |
| Korrelation Prognose / Ist | 0.721 |

**Interpretation:** Der Bias von -15.4 heisst, dass die Prognose im Mittel leicht unter dem tatsächlichen Wert liegt. Die Prognose ist also kaum verzerrt, weicht aber an einzelnen Tagen deutlich ab (MAE 232.2). Die Korrelation zeigt einen klaren, aber nicht engen Zusammenhang.

Noch offen:

- p-Wert des Hypothesentests und Interpretation
- Signifikante Einflussfaktoren im OLS-Modell
- Vergleich zwischen Poisson-, Negativ-Binomial- und OLS-Modell
- Untersuchung, ob die Prognose näher am Tag genauer wird (`prognoseZeit`)

## Projektstruktur

```text
Statistik-Projekt-Nicole/
├── Daten/
│   └── prognose_vs_tatsaechlich.csv
├── Skripte/
│   └── Daten.py
├── Projekt Dateien/        (lokal, nicht im Repository)
├── .gitignore
└── README.md
```

`Projekt Dateien/` enthält die Rohdaten und wird über die `.gitignore` vom Repository ausgeschlossen.

## Reproduzierbarkeit

Um `Skripte/Daten.py` selbst auszuführen, braucht man die lokalen Rohdaten. Sie liegen nicht im Repository.

1. Die 106 Dateien in einen Ordner `Projekt Dateien` im Hauptordner des Projekts legen (neben `Skripte/`)
2. `pip install pandas`
3. `python Skripte/Daten.py`

Ohne Rohdaten kann die Analyse direkt mit `prognose_vs_tatsaechlich.csv` nachvollzogen werden. Die CSV verwendet Kommas als Trennzeichen. In Excel daher über `Daten` → `Aus Text/CSV` importieren.

## Arbeitsweise

Ab dem Zusammenfügen der Daten arbeite ich mit Git. Jede Woche hat einen eigenen Branch (aktuell `woche-1`). Die Commits dokumentieren die einzelnen Arbeitsschritte. Die Schritte davor, das Einlesen und Zusammenfügen der Rohdaten, geschahen lokal und sind in `Skripte/Daten.py` festgehalten.

## Limitationen

Die Analyse ist beobachtend. Wetter, kurzfristige Events, Ausfälle von Anlagen oder Änderungen am Prognoseprogramm können die Ersteintritte beeinflussen. Die Aussagekraft hängt zudem von der Vollständigkeit und Konsistenz der Prognose- und Zähldaten ab.

## Kontext

Das Projekt entsteht im Rahmen des Moduls Statistik 2 an der Hochschule Luzern (Hypothesentest, OLS, GLM).

## Autorinnen und Autoren

- Nicole Briggen
- Projektpartner: Curdin Derungs