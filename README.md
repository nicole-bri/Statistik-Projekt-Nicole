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
5. Pro Tag und Ort nur die neueste Prognose behalten
6. Prognose und tatsächlichen Wert gegenüberstellen und die Abweichungen berechnen
7. Zeitmerkmale (Wochentag, Wochenende, Monat) und Wettermerkmale ableiten
8. Externe Daten (Feiertage und Schulferien der Kantone SZ, ZH, ZG, LU) per Datum dazufügen
9. Das Ergebnis als `prognose_vs_tatsaechlich.csv` speichern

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
| `temperaturMax` | Maximale Tagestemperatur |
| `temperaturMin` | Minimale Tagestemperatur |
| `wetter` | Wettertext aus der Prognose |
| `anzahlReservationen` | Anzahl Reservationen |
| `anzahlReservationPersonen` | Anzahl reservierter Personen |
| `fehler` | Prognose minus tatsächlicher Wert (positiv = Prognose zu hoch) |
| `abweichung_abs` | Absoluter Prognosefehler |
| `abweichung_prozent` | Absoluter Fehler in Prozent des tatsächlichen Werts |
| `wochentag` | Wochentag aus `datum` abgeleitet (Montag bis Sonntag) |
| `wochenende` | `True` für Samstag und Sonntag, sonst `False` |
| `monat` | Monat aus `datum` abgeleitet (1 bis 12) |
| `wetter_kategorie` | Wetter in fünf Gruppen: Klar, Wolkig, Bedeckt/Nebel, Wechselhaft, Niederschlag |
| `wetter_gewitter_moeglich` | 1, wenn der Wettertext ein Gewitter nennt, sonst 0 |
| `temperatur_mittel` | Mittel aus `temperaturMax` und `temperaturMin` |
| `temperatur_spanne` | Differenz zwischen `temperaturMax` und `temperaturMin` |
| `feiertag_sz` | 1, wenn der Tag ein Feiertag im Kanton Schwyz ist, sonst 0 |
| `feiertag_zh` | 1, wenn der Tag ein Feiertag im Kanton Zürich ist, sonst 0 |
| `feiertag_zg` | 1, wenn der Tag ein Feiertag im Kanton Zug ist, sonst 0 |
| `feiertag_lu` | 1, wenn der Tag ein Feiertag im Kanton Luzern ist, sonst 0 |
| `schulferien_sz` | 1, wenn der Tag in den Schulferien des Kantons Schwyz liegt, sonst 0 |
| `schulferien_zh` | 1, wenn der Tag in den Schulferien des Kantons Zürich liegt, sonst 0 |
| `schulferien_zg` | 1, wenn der Tag in den Schulferien des Kantons Zug liegt, sonst 0 |
| `schulferien_lu` | 1, wenn der Tag in den Schulferien des Kantons Luzern liegt, sonst 0 |

Wochentag, Wochenende und Monat werden im Skript direkt aus `datum` abgeleitet. Die Wetterkategorie wird aus dem Wettertext zugeordnet. Die Feiertage und Schulferien stammen aus externen Tabellen, die über das Datum dazugefügt werden.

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

Zusätzlich gibt das Skript den Bias und den MAE pro Wetterkategorie aus. So zeigt sich, ob die Prognose bei bestimmten Wetterlagen systematisch schlechter abschneidet.

Noch offen:

- p-Wert des Hypothesentests und Interpretation
- Signifikante Einflussfaktoren im OLS-Modell
- Vergleich zwischen Poisson-, Negativ-Binomial- und OLS-Modell
- Untersuchung, ob die Prognose näher am Tag genauer wird

## Projektstruktur

```text
Statistik-Projekt-Nicole/
├── Daten/
│   ├── prognose_vs_tatsaechlich.csv
│   ├── feiertage_kantone.csv
│   ├── schulferien_kantone.csv
│   └── externe_daten.csv
├── Skripte/
│   ├── Daten.py
│   └── externe_daten.py
├── Projekt Dateien/        (lokal, nicht im Repository)
├── .gitignore
└── README.md
```

`Projekt Dateien/` enthält die Rohdaten und wird über die `.gitignore` vom Repository ausgeschlossen.

Die Dateien `feiertage_kantone.csv` und `schulferien_kantone.csv` enthalten die Feiertage und Schulferien der Kantone Schwyz, Zürich, Zug und Luzern. Die Schulferien wurden aus den offiziellen Ferienplänen (PDF) zusammengestellt. `externe_daten.py` führt beide Tabellen zu `externe_daten.csv` zusammen, die `Daten.py` einliest.

## Reproduzierbarkeit

Um die Skripte selbst auszuführen, braucht man die lokalen Rohdaten. Sie liegen nicht im Repository.

1. Die 106 Dateien in einen Ordner `Projekt Dateien` im Hauptordner des Projekts legen (neben `Skripte/`)
2. `pip install pandas numpy`
3. `python Skripte/externe_daten.py` ausführen (erzeugt `Daten/externe_daten.csv`)
4. `python Skripte/Daten.py` ausführen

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