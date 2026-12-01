from pathlib import Path
import json
import pandas as pd

basis_ordner = Path(__file__).parent.parent
ausgabe_ordner = basis_ordner / "Daten"
ausgabe_ordner.mkdir(exist_ok=True)
ordner = basis_ordner / "Projekt Dateien"

dateien = sorted(
    ordner.glob("Untitled-*.py"),
    key=lambda p: int(p.stem.split("-")[1])
)

zeilen = []
fehler = []

for datei in dateien:
    try:
        daten = json.loads(datei.read_text(encoding="utf-8"))
    except Exception as e:
        fehler.append((datei.name, str(e)))
        continue

    for tag in daten.get("tagesPrognosen", []):
        wetter = tag.get("wetter") or {}
        zeilen.append({
            "datum": tag.get("datum"),
            "bezeichnung": daten.get("bezeichnung"),
            "ort": daten.get("wetterOrt"),
            "prognose": tag.get("prognose"),
            "tatsaechlicherWert": tag.get("tatsaechlicherWert"),
            "prognoseZeit": daten.get("prognoseZeit"),
            "temperaturMax": wetter.get("temperaturMax"),
            "temperaturMin": wetter.get("temperaturMin"),
            "wetter": wetter.get("text"),
            "anzahlReservationen": tag.get("anzahlReservationen"),
            "anzahlReservationPersonen": tag.get("anzahlReservationPersonen"),
            "keinBetrieb": tag.get("keinBetrieb"),
        })

df = pd.DataFrame(zeilen)
n_vorher = len(df)

# Tage ohne Betrieb entfernen (True löschen, False und fehlende Werte behalten)
df = df[df["keinBetrieb"] != True].copy()
n_kein_betrieb = n_vorher - len(df)

# keinBetrieb ist nun überall False und wird nicht mehr gebraucht
df = df.drop(columns=["keinBetrieb"])

df["datum"] = pd.to_datetime(df["datum"], utc=True).dt.tz_convert("Europe/Zurich").dt.date
df["prognoseZeit"] = pd.to_datetime(df["prognoseZeit"], utc=True)

df["fehler"] = df["prognose"] - df["tatsaechlicherWert"]
df["abweichung_abs"] = df["fehler"].abs()
df["abweichung_prozent"] = (df["fehler"].abs() / df["tatsaechlicherWert"] * 100).round(1)

df = (
    df.sort_values("prognoseZeit")
      .drop_duplicates(subset=["ort", "bezeichnung", "datum"], keep="last")
      .sort_values("datum")
)

df["datum"] = pd.to_datetime(df["datum"])

wochentage = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
df["wochentag"] = df["datum"].dt.dayofweek.map(lambda i: wochentage[i])
df["wochenende"] = df["datum"].dt.dayofweek >= 5
df["monat"] = df["datum"].dt.month

ausgabe = ausgabe_ordner / "prognose_vs_tatsaechlich.csv"
df.to_csv(ausgabe, index=False, encoding="utf-8-sig")

print(f"{len(dateien)} Dateien gelesen")
print(f"{n_kein_betrieb} Zeilen mit keinBetrieb=true entfernt")
print(f"{len(df)} Tage gespeichert in {ausgabe}")
print("Mittlere abs. Abweichung:", round(df["abweichung_abs"].mean(), 1))
if fehler:
    for name, msg in fehler:
        print("Fehler:", name, msg)

d = df.dropna(subset=["tatsaechlicherWert", "prognose"])

print("Anzahl Tage mit Ist-Wert:", len(d))
print("Mittlerer Fehler (Bias):", round(d["fehler"].mean(), 1))
print("MAE:", round(d["abweichung_abs"].mean(), 1))
print("Median abs. Abweichung:", round(d["abweichung_abs"].median(), 1))
print("RMSE:", round((d["fehler"] ** 2).mean() ** 0.5, 1))
print("MAPE %:", round((d["fehler"].abs() / d["tatsaechlicherWert"]).mean() * 100, 1))
print("Korrelation Prognose/Ist:", round(d["prognose"].corr(d["tatsaechlicherWert"]), 3))