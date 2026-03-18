#!/usr/bin/env python3
"""
Rezeptvorschläge basierend auf vorhandenen Zutaten.
Nutzt die Claude API (falls ANTHROPIC_API_KEY gesetzt) oder
zeigt Offline-Beispielrezepte an.
"""

import os
import time

VERFUEGBARE_ZUTATEN = [
    "Reis",
    "Tomaten",
    "Aubergine",
    "Kichererbsen",
    "Feta",
    "Avocado",
    "Mais",
]

# Offline-Rezepte: pro Kombination von Zutaten passende Vorschläge.
# Schlüssel = frozenset der benötigten Zutaten (Teilmenge reicht).
OFFLINE_REZEPTE = [
    {
        "name": "Kichererbsen-Tomaten-Eintopf mit Reis",
        "zutaten": ["Kichererbsen", "Tomaten", "Reis"],
        "zubereitung": [
            "Zwiebeln und Knoblauch in Öl anbraten.",
            "Kichererbsen und gewürfelte Tomaten dazugeben, 10 Min. köcheln lassen.",
            "Mit Kreuzkümmel, Salz und Pfeffer würzen.",
            "Reis separat kochen und zusammen servieren.",
        ],
    },
    {
        "name": "Gebratene Aubergine mit Feta und Tomaten",
        "zutaten": ["Aubergine", "Feta", "Tomaten"],
        "zubereitung": [
            "Aubergine in Scheiben schneiden, salzen und 10 Min. ziehen lassen.",
            "Auberginenscheiben in Olivenöl goldbraun braten.",
            "Tomaten würfeln und darübergeben.",
            "Mit zerbröseltem Feta und frischen Kräutern bestreuen.",
        ],
    },
    {
        "name": "Avocado-Mais-Bowl mit Reis",
        "zutaten": ["Avocado", "Mais", "Reis"],
        "zubereitung": [
            "Reis kochen und abkühlen lassen.",
            "Avocado würfeln und mit Limettensaft beträufeln.",
            "Mais (Dose oder frisch) kurz in der Pfanne rösten.",
            "Alles in einer Schüssel anrichten, mit Salz und Paprika würzen.",
        ],
    },
    {
        "name": "Feta-Kichererbsen-Salat",
        "zutaten": ["Feta", "Kichererbsen", "Tomaten", "Avocado"],
        "zubereitung": [
            "Kichererbsen abspülen und abtropfen lassen.",
            "Tomaten und Avocado würfeln.",
            "Alles mischen, Feta darüber bröseln.",
            "Mit Olivenöl, Zitronensaft, Salz und Oregano abschmecken.",
        ],
    },
    {
        "name": "Auberginen-Mais-Pfanne mit Feta",
        "zutaten": ["Aubergine", "Mais", "Feta"],
        "zubereitung": [
            "Aubergine würfeln und in Olivenöl scharf anbraten.",
            "Mais dazugeben und weitere 3 Min. mitbraten.",
            "Mit Knoblauch, Thymian und Pfeffer würzen.",
            "Feta darüber bröseln und sofort servieren.",
        ],
    },
    {
        "name": "Tomaten-Avocado-Reis",
        "zutaten": ["Tomaten", "Avocado", "Reis"],
        "zubereitung": [
            "Reis kochen.",
            "Tomaten klein schneiden, Avocado würfeln.",
            "Alles mit Olivenöl und Limette vermengen.",
            "Auf dem warmen Reis servieren und mit Salz abschmecken.",
        ],
    },
]


def zutaten_auswaehlen() -> list[str]:
    """Zeigt verfügbare Zutaten an und lässt den Nutzer eine Auswahl treffen."""
    print("\n🍽️  Willkommen beim Rezept-Generator!\n")
    print("Verfügbare Zutaten:")
    for i, zutat in enumerate(VERFUEGBARE_ZUTATEN, start=1):
        print(f"  {i}. {zutat}")

    print("\nWelche Zutaten hast du zur Verfügung?")
    print("Gib die Nummern durch Komma getrennt ein (z.B. 1,3,5)")
    print("Oder drücke Enter, um alle Zutaten zu verwenden.\n")

    eingabe = input("Deine Auswahl: ").strip()

    if not eingabe:
        return VERFUEGBARE_ZUTATEN.copy()

    ausgewaehlte = []
    for teil in eingabe.split(","):
        teil = teil.strip()
        if teil.isdigit():
            idx = int(teil) - 1
            if 0 <= idx < len(VERFUEGBARE_ZUTATEN):
                ausgewaehlte.append(VERFUEGBARE_ZUTATEN[idx])
            else:
                print(f"  ⚠️  Ungültige Nummer: {teil} (wird ignoriert)")
        else:
            print(f"  ⚠️  Ungültige Eingabe: '{teil}' (wird ignoriert)")

    if not ausgewaehlte:
        print("Keine gültigen Zutaten ausgewählt. Alle Zutaten werden verwendet.")
        return VERFUEGBARE_ZUTATEN.copy()

    return ausgewaehlte


def passende_rezepte(zutaten: list[str]) -> list[dict]:
    """Findet Offline-Rezepte, bei denen alle benötigten Zutaten vorhanden sind."""
    zutaten_set = {z.lower() for z in zutaten}
    treffer = [
        r for r in OFFLINE_REZEPTE
        if all(z.lower() in zutaten_set for z in r["zutaten"])
    ]
    # Falls weniger als 3 treffen, auffüllen mit den Rezepten mit den meisten Übereinstimmungen
    if len(treffer) < 3:
        rest = [r for r in OFFLINE_REZEPTE if r not in treffer]
        rest.sort(key=lambda r: sum(1 for z in r["zutaten"] if z.lower() in zutaten_set), reverse=True)
        treffer += rest[: 3 - len(treffer)]
    return treffer[:3]


def rezept_ausgeben(nummer: int, rezept: dict) -> None:
    """Gibt ein einzelnes Rezept formatiert aus (mit Tipp-Effekt)."""
    zeilen = [
        f"\n{'─' * 60}",
        f"Rezept {nummer}: {rezept['name']}",
        f"Zutaten: {', '.join(rezept['zutaten'])}",
        "Zubereitung:",
    ]
    for i, schritt in enumerate(rezept["zubereitung"], start=1):
        zeilen.append(f"  {i}. {schritt}")

    for zeile in zeilen:
        for zeichen in zeile:
            print(zeichen, end="", flush=True)
            time.sleep(0.01)
        print()
        time.sleep(0.05)


def rezepte_generieren_online(zutaten: list[str]) -> None:
    """Ruft die Claude API auf und gibt 3 Rezeptvorschläge aus."""
    import anthropic

    client = anthropic.Anthropic()
    zutaten_liste = ", ".join(zutaten)

    prompt = f"""Ich habe folgende Zutaten zur Verfügung: {zutaten_liste}.

Bitte schlage mir genau 3 Rezepte vor, die sich aus diesen Zutaten kochen lassen.
Es müssen nicht alle Zutaten verwendet werden.

Für jedes Rezept gib bitte an:
1. Den Namen des Gerichts
2. Welche der verfügbaren Zutaten verwendet werden
3. Eine kurze Zubereitungsbeschreibung (3–5 Schritte)

Antworte auf Deutsch."""

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)


def rezepte_generieren(zutaten: list[str]) -> None:
    """Generiert Rezepte – online (Claude API) oder offline (Beispielrezepte)."""
    zutaten_liste = ", ".join(zutaten)
    print(f"\n✅ Ausgewählte Zutaten: {zutaten_liste}")
    print("\n⏳ Rezepte werden generiert...\n")
    print("─" * 60)

    if os.environ.get("ANTHROPIC_API_KEY"):
        print("🌐 Verwende Claude API...\n")
        rezepte_generieren_online(zutaten)
    else:
        print("📦 Offline-Modus: Zeige Beispielrezepte\n")
        for i, rezept in enumerate(passende_rezepte(zutaten), start=1):
            rezept_ausgeben(i, rezept)

    print("\n" + "─" * 60)
    print("\n✨ Guten Appetit!")


def main() -> None:
    zutaten = zutaten_auswaehlen()
    rezepte_generieren(zutaten)


if __name__ == "__main__":
    main()
