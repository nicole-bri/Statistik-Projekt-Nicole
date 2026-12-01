from pathlib import Path
import json
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Pfade
# ---------------------------------------------------------------------------
BASIS_ORDNER = Path(__file__).parent.parent
EINGABE_ORDNER = BASIS_ORDNER / "Projekt Dateien"
AUSGABE_ORDNER = BASIS_ORDNER / "Daten"
AUSGABE_ORDNER.mkdir(exist_ok=True)

EXTERNE_DATEI = AUSGABE_ORDNER / "externe_daten.csv"
AUSGABE_DATEI = AUSGABE_ORDNER / "prognose_vs_tatsaechlich.csv"

WOCHENTAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag",
              "Freitag", "Samstag", "Sonntag"]


# ---------------------------------------------------------------------------
# 1. Rohdaten einlesen
# ---------------------------------------------------------------------------
def lade_rohdaten():
    dateien = sorted(
        EINGABE_ORDNER.glob("Untitled-*.py"),
        key=lambda p: int(p.stem.split("-")[1])
    )
    zeilen, lesefehler = [], []

    for datei in dateien:
        try:
            daten = json.loads(datei.read_text(encoding="utf-8"))
        except Exception as e:
            lesefehler.append((datei.name, str(e)))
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

    return pd.DataFrame(zeilen), len(dateien), lesefehler


# ---------------------------------------------------------------------------
# 2. Bereinigung
# ---------------------------------------------------------------------------
def bereinige(df):
    n_vorher = len(df)

    # Tage ohne Betrieb entfernen (True löschen, False/fehlend behalten)
    df = df[df["keinBetrieb"] != True].copy()
    n_kein_betrieb = n_vorher - len(df)
    df = df.drop(columns=["keinBetrieb"])

    df["datum"] = (
        pd.to_datetime(df["datum"], utc=True)
          .dt.tz_convert("Europe/Zurich")
          .dt.tz_localize(None)
          .dt.normalize()
    )
    df["prognoseZeit"] = pd.to_datetime(df["prognoseZeit"], utc=True)

    # Pro Tag die neueste Prognose behalten
    df = (
        df.sort_values("prognoseZeit")
          .drop_duplicates(subset=["ort", "bezeichnung", "datum"], keep="last")
          .sort_values("datum")
          .drop(columns=["prognoseZeit"])
          .reset_index(drop=True)
    )
    return df, n_kein_betrieb


# ---------------------------------------------------------------------------
# 3. Prognosefehler
# ---------------------------------------------------------------------------
def fuege_fehler_hinzu(df):
    ist = df["tatsaechlicherWert"].replace(0, np.nan)
    df["fehler"] = df["prognose"] - df["tatsaechlicherWert"]
    df["abweichung_abs"] = df["fehler"].abs()
    df["abweichung_prozent"] = (df["abweichung_abs"] / ist * 100).round(1)
    return df


# ---------------------------------------------------------------------------
# 4. Zeitmerkmale
# ---------------------------------------------------------------------------
def fuege_zeitmerkmale_hinzu(df):
    df["wochentag"] = df["datum"].dt.dayofweek.map(lambda i: WOCHENTAGE[i])
    df["wochenende"] = df["datum"].dt.dayofweek >= 5
    df["monat"] = df["datum"].dt.month
    return df


# ---------------------------------------------------------------------------
# 5. Wettermerkmale
# ---------------------------------------------------------------------------
def fuege_wettermerkmale_hinzu(df):
    w = df["wetter"].fillna("")

    # Reihenfolge ist wichtig: die erste zutreffende Bedingung gewinnt
    bedingungen = [
        w.str.contains("Regen|Schneefall|Schneeschauer"),
        w.str.contains("Wechselhaft"),
        w.str.contains("Bedeckt|Nebel|Überwiegend bewölkt"),
        w.str.contains("Teilweise bewölkt|Wechselnd bewölkt"),
        w.str.startswith("Klar"),
    ]
    kategorien = ["Niederschlag", "Wechselhaft", "Bedeckt/Nebel", "Wolkig", "Klar"]

    df["wetter_kategorie"] = np.select(bedingungen, kategorien, default="Unbekannt")
    df["wetter_gewitter_moeglich"] = w.str.contains("Gewitter").astype(int)
    df["temperatur_mittel"] = (df["temperaturMax"] + df["temperaturMin"]) / 2
    df["temperatur_spanne"] = df["temperaturMax"] - df["temperaturMin"]

    assert (df["wetter_kategorie"] != "Unbekannt").all(), \
        f"Unbekannte Wettertexte: {df.loc[df['wetter_kategorie'] == 'Unbekannt', 'wetter'].unique()}"
    assert (df["temperaturMin"] <= df["temperaturMax"]).all(), \
        "temperaturMin liegt über temperaturMax"
    return df


# ---------------------------------------------------------------------------
# 6. Externe Daten (Feiertage und Schulferien SZ, ZH, ZG, LU)
# ---------------------------------------------------------------------------
def fuege_externe_daten_hinzu(df):
    externe = pd.read_csv(EXTERNE_DATEI, parse_dates=["date"])
    n_vorher = len(df)

    df = df.merge(
        externe,
        left_on="datum",
        right_on="date",
        how="left",
        validate="many_to_one"
    ).drop(columns=["date"])
    assert len(df) == n_vorher, "Merge hat die Zeilenzahl verändert"

    externe_spalten = [c for c in externe.columns if c != "date"]
    fehlend = int(df[externe_spalten].isna().sum().sum())
    if fehlend:
        print(f"Warnung: {fehlend} fehlende externe Werte (Datum ausserhalb des Kalenders?)")

    return df, externe_spalten


# ---------------------------------------------------------------------------
# 7. Kennzahlen
# ---------------------------------------------------------------------------
def zeige_kennzahlen(df, externe_spalten):
    d = df.dropna(subset=["tatsaechlicherWert", "prognose"])
    ist = d["tatsaechlicherWert"].replace(0, np.nan)

    print("\n--- Gesamtkennzahlen ---")
    print("Anzahl Tage mit Ist-Wert:", len(d))
    print("Mittlerer Fehler (Bias):", round(d["fehler"].mean(), 1))
    print("MAE:", round(d["abweichung_abs"].mean(), 1))
    print("Median abs. Abweichung:", round(d["abweichung_abs"].median(), 1))
    print("RMSE:", round((d["fehler"] ** 2).mean() ** 0.5, 1))
    print("MAPE %:", round((d["abweichung_abs"] / ist).mean() * 100, 1))
    print("Korrelation Prognose/Ist:",
          round(d["prognose"].corr(d["tatsaechlicherWert"]), 3))

    print("\n--- Fehler pro Wetterkategorie ---")
    print(
        d.groupby("wetter_kategorie")["fehler"]
         .agg(["count", "mean", lambda s: s.abs().mean()])
         .rename(columns={"mean": "bias", "<lambda_0>": "MAE"})
         .round(1)
    )

    print("\n--- Betriebstage mit Feiertag/Schulferien ---")
    print(df[externe_spalten].sum())


# ---------------------------------------------------------------------------
# Hauptablauf
# ---------------------------------------------------------------------------
def main():
    df, n_dateien, lesefehler = lade_rohdaten()
    df, n_kein_betrieb = bereinige(df)
    df = fuege_fehler_hinzu(df)
    df = fuege_zeitmerkmale_hinzu(df)
    df = fuege_wettermerkmale_hinzu(df)
    df, externe_spalten = fuege_externe_daten_hinzu(df)

    df.to_csv(AUSGABE_DATEI, index=False, encoding="utf-8-sig")

    print(f"{n_dateien} Dateien gelesen")
    print(f"{n_kein_betrieb} Zeilen mit keinBetrieb=true entfernt")
    print(f"{len(df)} Tage gespeichert in {AUSGABE_DATEI}")
    for name, msg in lesefehler:
        print("Lesefehler:", name, msg)

    zeige_kennzahlen(df, externe_spalten)


if __name__ == "__main__":
    main()