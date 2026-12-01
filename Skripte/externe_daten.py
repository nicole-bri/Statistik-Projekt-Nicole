import pandas as pd
import holidays

# Zeitraum: Beginn der Aufzeichnung
START = pd.Timestamp("2024-09-02")

# Ende grosszügig setzen; zusätzliche Kalendertage stören den späteren Merge nicht
ENDE = pd.Timestamp("2026-12-31")

KANTONE = ["SZ", "ZH", "ZG", "LU"]

kalender = pd.DataFrame({
    "date": pd.date_range(START, ENDE, freq="D")
})

for kanton in KANTONE:
    ch = holidays.Switzerland(
        subdiv=kanton,
        years=range(START.year, ENDE.year + 1),
        language="de"
    )
    kalender[f"feiertag_{kanton.lower()}"] = (
    kalender["date"].dt.date.isin(ch).astype(int)
)

# Kontrolle
assert kalender["date"].is_unique
assert set(kalender.columns) == {
    "date", "feiertag_sz", "feiertag_zh", "feiertag_zg", "feiertag_lu"
}
for spalte in kalender.columns[1:]:
    assert set(kalender[spalte].unique()).issubset({0, 1})

# Speichern
from pathlib import Path

projektordner = Path(__file__).resolve().parent.parent
zielordner = projektordner / "Daten"
zielordner.mkdir(parents=True, exist_ok=True)

ziel = zielordner / "feiertage_kantone.csv"
kalender.to_csv(ziel, index=False)

print(f"Gespeichert unter: {ziel}")

print(f"Gespeichert: {len(kalender)} Kalendertage")
print(kalender.head())

print(len(ch))                  # Anzahl Feiertage, muss grösser als 0 sein
print(list(ch.items())[:5])     # erste Feiertage anzeigen
print(kalender["date"].dt.date.head())

for kanton in ["sz", "zh", "zg", "lu"]:
    anzahl = kalender[f"feiertag_{kanton}"].sum()
    print(kanton.upper(), anzahl)

from pathlib import Path
import pandas as pd

projektordner = Path(__file__).resolve().parent.parent
datenordner = projektordner / "Daten"

ferien = pd.read_csv(
    datenordner / "schulferien_kantone.csv",
    parse_dates=["start", "ende"]
)

for kanton in ["SZ", "ZH", "ZG", "LU"]:
    spalte = f"schulferien_{kanton.lower()}"
    kalender[spalte] = 0
    for _, z in ferien[ferien["kanton"] == kanton].iterrows():
        maske = (kalender["date"] >= z["start"]) & (kalender["date"] <= z["ende"])
        kalender.loc[maske, spalte] = 1

kalender.to_csv(datenordner / "externe_daten.csv", index=False)

print(kalender.shape)
print(kalender.filter(like="schulferien_").sum())