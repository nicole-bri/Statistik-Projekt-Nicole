# Statistik-Projekt-Nicole

Individuelle Projektarbeit im Modul Statistik 2 (EDS STAT02, HS26), Hochschule Luzern.

# Prognosegüte der Ersteintritte bei der Bergbahn Sattel Hochstuckli

## Kurzbeschreibung

Das Projekt untersucht, wie gut das Prognoseprogramm der Bergbahn Sattel Hochstuckli die tägliche Anzahl Ersteintritte vorhersagt und wovon die Abweichung zwischen Prognose und Realität abhängt. Die bestehende Prognose dient als Referenz. Es wird kein eigenes Prognosemodell (z. B. Poisson-GLM) geschätzt. Zielvariable ist die Abweichung zwischen Prognose und tatsächlichem Wert.

Methodisch verankert ist die Arbeit in der Vorlesung durch Hypothesentests, OLS-Regression und Residuendiagnostik.

## Fragestellung

1. Ist die Prognose verzerrt (Bias), im Mittel und abhängig von der Höhe der Prognose?
2. Wie gross sind die Abweichungen (MAE, RMSE), und wächst ihre Streuung mit der Höhe der Prognose?
3. Welche Faktoren erklären die Abweichung: Wochentag/Wochenende, Schulferien, Feiertage, Wetter, Temperatur, Saison?
4. Sind die Abweichungen aufeinanderfolgender Tage und gleicher Wochentage ähnlich (Autokorrelation)? Das würde auf Effekte hinweisen, die in der Prognose noch fehlen.

## Hypothesen

Die Abweichung ist definiert als `fehler = prognose - tatsaechlicherWert`. Ein positiver Wert bedeutet, dass die Prognose den tatsächlichen Wert überschätzt.

- **H1 (Bias):** Regression `fehler = b0 + b1 · prognose`
  - H0: b0 = b1 = 0 (die Prognose ist unverzerrt).
  - H1: Mindestens ein Koeffizient ist ungleich null. b0 steht für einen konstanten Bias, b1 für einen Bias, der mit der Höhe der Prognose wächst.
  - Test: gemeinsamer F-Test (Wald) mit HAC-Standardfehlern. Ergänzend t-Test auf den mittleren Fehler (Spezialfall b1 = 0).
- **H2 (Einflussfaktoren):**
  - H0: Wochenende, Schulferien, Feiertage, Wetter, Temperatur und Saison haben keinen Einfluss auf die Abweichung.
  - H1: Mindestens ein Faktor beeinflusst die Abweichung.
  - Test: OLS-Regression der transformierten Abweichung (Log-Verhältnis) mit t-Tests der Koeffizienten und F-Test des Gesamtmodells, jeweils auch mit HAC-Standardfehlern.
- **H3 (Autokorrelation):**
  - H0: Die Residuen aufeinanderfolgender Tage sind unkorreliert.
  - H1: Es besteht Autokorrelation.
  - Test: ACF-Plot, Durbin-Watson-Test und Ljung-Box-Test. Lag-Terme für den Vortag und den gleichen Wochentag der Vorwoche.

## Daten

Zeitraum: 02.09.2024 bis 15.11.2026, 665 Betriebstage mit Prognose und Ist-Wert. Es handelt sich um eine Reihe (`bezeichnung` = Ersteintritte, `ort` = Mostelberg). Zwischen den Betriebsphasen gibt es saisonale Lücken, etwa im November sowie im März und April. Tage mit `keinBetrieb = true` wurden entfernt. Im Datensatz fehlen keine Werte. Für die Modelle wurden 4 Tage mit Prognose = 0 ausgeschlossen (661 Tage), weil der relative und der standardisierte Fehler dort nicht definiert sind.

| Datei | Inhalt |
|---|---|
| `Daten/prognose_vs_tatsaechlich.csv` | Tagesdaten: Prognose, Ist-Wert, Wetter, Reservationen, Fehlermasse, Zeit-, Feiertags- und Ferienmerkmale |
| `Daten/externe_daten.csv` | Kalender mit Feiertagen und Schulferien der Kantone SZ, ZH, ZG, LU (ab 02.09.2024) |
| `Daten/feiertage_kantone.csv` | Feiertage pro Kanton (Python-Paket `holidays`) |
| `Daten/schulferien_kantone.csv` | Schulferien pro Kanton (Start, Ende, Ferienart) |

Wichtige Variablen:

| Variable | Beschreibung |
|---|---|
| `datum` | Tag der Beobachtung |
| `prognose` | Prognostizierte Ersteintritte |
| `tatsaechlicherWert` | Gezählte Ersteintritte |
| `fehler` | Prognose minus tatsächlicher Wert |
| `abweichung_abs`, `abweichung_prozent` | Absoluter und prozentualer Fehler |
| `fehler_rel`, `fehler_std`, `log_verhaeltnis` | Im Notebook gebildet: relativer Fehler, standardisierter Fehler (Fehler / Wurzel der Prognose) und Log-Verhältnis log((Prognose+1)/(Ist+1)) |
| `wochentag`, `wochenende`, `monat` | Zeitmerkmale |
| `wetter`, `wetter_kategorie`, `wetter_gewitter_moeglich` | Wettertext und abgeleitete Kategorie (Niederschlag, Wechselhaft, Bedeckt/Nebel, Wolkig, Klar) |
| `temperaturMax`, `temperaturMin`, `temperatur_mittel`, `temperatur_spanne` | Temperaturen der Wettervorhersage |
| `anzahlReservationen`, `anzahlReservationPersonen` | Reservationen für den Tag |
| `feiertag_xx`, `schulferien_xx` | Feiertag bzw. Schulferien in SZ, ZH, ZG, LU (0/1) |

Datenaufbereitung (`Skripte/Daten.py`): Es werden die JSON-Rohdateien der Prognosen eingelesen. Tage ohne Betrieb werden entfernt. Pro Tag wird die neueste Prognose behalten. Dazu kommen Fehlermasse, Zeit- und Wettermerkmale sowie die Kalenderdaten aus `Skripte/externe_daten.py`.

## Erste Befunde der Datenprüfung

- Mittlerer Fehler (Bias): ca. −13 Eintritte (Prognose liegt im Schnitt leicht unter dem Ist-Wert). MAE ca. 231, RMSE ca. 337 (661 Tage).
- Prognose und Ist-Wert korrelieren stark (r ca. 0.72).
- Die Streuung des Fehlers wächst mit der Prognose: Standardabweichung ca. 89 im untersten und ca. 526 im obersten Quartil der Prognose. Das spricht für eine Transformation der Zielvariable.
- Die Fehler sind nicht normalverteilt (Shapiro-Wilk: p < 0.001).
- Der Fehler am Folgetag ist ähnlich, ebenso der Fehler am gleichen Wochentag der Vorwoche (Lag 7: ca. 0.45). Es fehlen also wahrscheinlich Effekte in der Prognose.
- Am Wochenende ist die Streuung grösser.
- Der prozentuale Fehler ist bei kleinen Ist-Werten extrem gross (Maximum ca. 9100 %). Er eignet sich deshalb nur eingeschränkt als Zielvariable.

## Methodik

1. **Plausibilitätsprüfung und explorative Analyse:** fehlende Werte, Duplikate, Nullen, negative Werte, Ausreisser und Lücken in der Zeitreihe. Visualisierung von Prognose und Ist (Zeitreihe, Streudiagramm), der Fehlerverteilung sowie des Fehlers nach Wochentag, Ferien, Wetter, Saison, Feiertag und Temperatur. Kennzahlen: Bias, MAE, RMSE. Vier Tage mit Prognose = 0 werden für die weitere Analyse ausgeschlossen (661 Tage), weil Prognose im Nenner des relativen und des standardisierten Fehlers steht.
2. **Hypothesentest zum Bias (H1):** Normalitätsprüfung der Fehler (QQ-Plot, Shapiro-Wilk). t-Test auf den mittleren Fehler. Regression `fehler ~ prognose` mit gemeinsamem F-Test (H0: b0 = b1 = 0) und HAC-Standardfehlern (7 Lags, Robustheit mit 14 Lags). Der Wilcoxon-Test wird nicht verwendet, weil er die Lage (Median) und nicht den Mittelwert prüft.
3. **Transformation der Zielvariable:** Bei hohen Prognosen sind grössere Abweichungen zu erwarten (Heteroskedastizität). Diese wird mit Streuung je Prognose-Quartil, Spearman-Korrelation, Residuen gegen Prognose und dem Breusch-Pagan-Test geprüft. Verglichen werden vier Zielvariablen: Fehler (Prognose minus Ist), relativer Fehler (Fehler / Prognose), standardisierter Fehler (Fehler / Wurzel der Prognose) und das Log-Verhältnis log((Prognose+1)/(Ist+1)). Gewählt wurde das Log-Verhältnis, weil Über- und Unterschätzung symmetrisch behandelt werden und die Streuung gegenüber der Rohabweichung deutlich gleichmässiger ist. Logarithmiert wird das Verhältnis Prognose/Ist (immer positiv) und nicht der Fehler, der negativ sein kann. Das +1 verhindert log(0) bei Ist = 0.
4. **OLS-Regression (H2):** Log-Verhältnis ~ Wochenende + Anzahl Kantone mit Schulferien + Feiertag + Wetterkategorie (Referenz: Klar) + Gewitter möglich + mittlere Temperatur + Saison (Referenz: Sommer). Die Schulferien der vier Kantone überlappen stark und werden deshalb zu einer Variablen zusammengefasst. Multikollinearität wird mit dem VIF geprüft.
5. **Residuendiagnostik und Autokorrelation (H3):** QQ-Plot, Residuen gegen angepasste Werte, einflussreiche Punkte (Cook's Distance), ACF-Plot, Durbin-Watson-Test und Ljung-Box-Test. Geprüft wird auch, ob die sechs Wochentag-Variablen das Modell gegenüber der Variable «Wochenende» verbessern (adj. R², AIC/BIC, F-Test). Bei Autokorrelation werden Lag-Terme (Fehler des Vortages und der Vorwoche) als Prädiktoren ergänzt, und es werden robuste Standardfehler (HAC, Newey-West) verwendet.
6. **Robustheit:** Wiederholung der Regression mit HAC-Standardfehlern mit 14 statt 7 Lags, ohne einflussreiche Punkte und mit dem standardisierten Fehler als Zielvariable. Die Bias-Regression (H1) wird ebenfalls mit 14 Lags wiederholt.

Hinweis: Shapiro-Wilk, ACF, Breusch-Pagan, Durbin-Watson, Ljung-Box, Cook's Distance, Lag-Term, HAC-Standardfehler, VIF und die Bias-Regression mit Wald-Test (Mincer-Zarnowitz-Form) wurden in der Vorlesung nicht behandelt. Sie werden im Notebook kurz theoretisch erläutert.

## Ergebnisse

- **H1 (Bias):** Der mittlere Fehler beträgt −12.7 Eintritte (95-%-KI [−38.4, 13.0]). Der t-Test (p ≈ 0.33) verwirft H0 nicht. Es gibt keinen Hinweis auf einen Bias im Mittel. Die Regression `fehler ~ prognose` zeigt aber eine Verzerrung: b0 ≈ −92.9 (p < 0.001), b1 ≈ 0.154 (p ≈ 0.011), gemeinsamer F-Test p < 0.001 (auch mit 14 Lags, p ≈ 0.006). H0 (b0 = b1 = 0) wird verworfen. Die Prognose ist bei tiefen Werten zu tief und bei hohen zu hoch (Nulldurchgang bei etwa 604). MAE ≈ 231, RMSE ≈ 337.
- **Streuung:** Die Abweichung wächst mit der Prognose (Spearman ρ ≈ 0.62). Als Zielvariable wird das Log-Verhältnis Prognose/Ist verwendet.
- **H2 (Faktoren):** Das OLS-Modell ist signifikant (F-Test p < 0.001, R² ≈ 0.27). Mit HAC-Standardfehlern sind Niederschlag, Bedeckt/Nebel, Wochenende, Feiertag, Temperatur, Schulferien und Frühling stabil signifikant. Wolkig und Herbst sind grenzwertig und hängen von der Spezifikation ab. Bei Niederschlag (ca. 1.8-fach) und Bedeckt/Nebel (ca. 1.2-fach) liegt das Verhältnis Prognose/Ist höher als bei klarem Wetter, die Prognose überschätzt also stärker (Überkompensation des Wetters). Am Wochenende, an Feiertagen, bei höherer Temperatur, in den Ferien und im Frühling überschätzt sie weniger. Sechs Wochentag-Variablen verbessern das Modell nicht (adj. R² 0.256 statt 0.260): Nur Samstag und Sonntag unterscheiden sich von Montag. H0 wird verworfen.
- **H3 (Autokorrelation):** Durbin-Watson ≈ 1.76, der Ljung-Box-Test ist signifikant. Der Vortagsfehler ist signifikant (Koeffizient ≈ 0.16, p < 0.001), damit steigt Durbin-Watson von 1.69 auf 2.02 (gleiche 625 Tage). Der Fehler der Vorwoche (Lag 7) ist im Modell nicht signifikant (p ≈ 0.35), das Wochenmuster in den Rohfehlern wird durch die Variable Wochenende erklärt. Bei Lag 14 bleibt eine leichte Restautokorrelation (p ≈ 0.02). Der Prognose fehlen also noch Effekte.

## Limitationen

- Die Analyse ist beobachtend, die Ergebnisse sind keine Kausalaussagen.
- Das Wetter stammt aus der Wettervorhersage (Ort Mostelberg), nicht aus Messungen.
- Pro Tag wird die neueste Prognose verwendet. Der Prognosehorizont kann deshalb variieren.
- An wenigen Tagen ist die Prognose 0 (z. B. 08.11.2025, 09.11.2025, 08.11.2026, 14.11.2026). Der relative Fehler ist dort nicht definiert.
- Events, Anlagenausfälle oder Änderungen am Prognoseprogramm sind nicht erfasst.
- Schulferien stammen aus einer manuell erstellten Tabelle, Feiertage aus dem Paket `holidays`.

## Ausführung

1. Repository klonen.
2. Pakete installieren: `pip install pandas numpy matplotlib seaborn scipy statsmodels holidays`
3. Das Notebook `projekt_nicole.ipynb` von oben nach unten ausführen. Es liest die Dateien im Ordner `Daten/` und enthält die gesamte Analyse.
4. Optional: Die CSV-Dateien wurden mit `Skripte/externe_daten.py` und `Skripte/Daten.py` erzeugt. Die Rohdateien der Prognosen sind nicht Teil des Repositories. Für das Notebook genügt `Daten/prognose_vs_tatsaechlich.csv`.

## Projektstruktur

- `projekt_nicole.ipynb`: Notebook mit der gesamten Analyse
- `Daten/`: CSV-Dateien (Prognose, externe Daten, Feiertage, Schulferien)
- `Skripte/`: Datenaufbereitung (`Daten.py`, `externe_daten.py`)
- `README.md`: diese Datei

## Autorin und Betreuung

- Nicole Briggen
- Betreuung: Curdin Derungs, Hochschule Luzern