#!/usr/bin/env python3
"""
Rezeptvorschläge basierend auf vorhandenen Zutaten.
Nutzt die Claude API, um 3 passende Rezepte vorzuschlagen.
"""

import anthropic

VERFUEGBARE_ZUTATEN = [
    "Reis",
    "Tomaten",
    "Aubergine",
    "Kichererbsen",
    "Feta",
    "Avocado",
    "Mais",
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


def rezepte_generieren(zutaten: list[str]) -> None:
    """Ruft die Claude API auf und gibt 3 Rezeptvorschläge aus."""
    client = anthropic.Anthropic()

    zutaten_liste = ", ".join(zutaten)
    print(f"\n✅ Ausgewählte Zutaten: {zutaten_liste}")
    print("\n⏳ Rezepte werden generiert...\n")
    print("─" * 60)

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

    print("\n" + "─" * 60)
    print("\n✨ Guten Appetit!")


def main() -> None:
    zutaten = zutaten_auswaehlen()
    rezepte_generieren(zutaten)


if __name__ == "__main__":
    main()
