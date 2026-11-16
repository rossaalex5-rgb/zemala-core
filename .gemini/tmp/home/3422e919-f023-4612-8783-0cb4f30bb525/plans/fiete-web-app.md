# Plan: Fietes Interaktive Webanwendung (Minispiel & Visuelle Geschichte)

## Übersicht & Ziel
Entwicklung einer leichtgewichtigen, eigenständigen interaktiven Webanwendung (`fiete.html`) speziell für Fiete. Die Anwendung kombiniert eine spannende visuelle Entscheidungsgeschichte ("Choose Your Own Adventure") mit einem unterhaltsamen Minispiel, ist voll responsiv für Touch-Bedienung (Android) ausgelegt und benötigt keinerlei externe Build-Tools (reines HTML5, CSS3, Vanilla JavaScript in einer Datei).

---

## Kernkomponenten der Anwendung

### 1. Benutzeroberfläche & Design (UI/UX)
- **Farbschema & Stil**: Fröhliche, einladende Pastell- und Leuchtfarben (freundlicher Dark-/Light-Mode-Mix, große berührungssichere Buttons, klare Typografie).
- **Layout**: Ein zentrierter Container mit sanften Schatten, animierten Übergängen (Fade-ins, Slide-ups) und Emoji-/Canvas-basierten Illustrationen.
- **Audio-Feedback**: Optionaler Web Audio API Soundeffekt-Generator (keine externen Audiodateien nötig) für Klicks, Erfolg und Level-Up.

### 2. Story-Modus ("Fietes magische Reise")
- Interaktive Erzählung mit mehreren Kapiteln und verzweigten Entscheidungswegen.
- Jede Entscheidung führt zu neuen Situationen, lustigen Texten und visuellen Reaktionen.

### 3. Minispiel-Modus ("Sterne-Fänger" / Geschicklichkeitsspiel)
- Ein schnelles, interaktives Canvas- oder DOM-basiertes Minispiel, bei dem Fiete herabfallende Sterne oder Schätze fangen muss, um Punkte zu sammeln.
- Highscore-Speicherung via `localStorage`.

### 4. Errungenschaften & Belohnungen
- Kleine Badges (z. B. "Sternensammler", "Geschichtenerzähler", "Super-Entdecker"), die beim Erreichen bestimmter Meilensteine freigeschaltet werden.

---

## Technische Umsetzung (`fiete.html`)
- **Struktur**: Single-File-Architektur (`fiete.html`) mit eingebettetem CSS und JavaScript für einfache Portabilität und Ausführung.
- **State Management**: Einfacher JavaScript-Zustand für Spielerfortschritt, aktuelle Story-Node, Punkte und freigeschaltete Badges.
- **Barrierefreiheit & Responsivität**: Touch-optimiert, skalierbare Schriften, hohe Kontraste.

---

## Verifikations- und Testplan
1. **Lokaltest**: Öffnen der Datei in einem Browser / Testen der Responsivität.
2. **Interaktionstest**: Durchspielen der Story-Pfade, Testen des Minispiels (Touch & Maus), Überprüfen der Highscore-Speicherung (`localStorage`).
3. **Fehlerfreiheit**: Validierung von JavaScript-Konsolenausgaben und flüssigen Animationen (60fps).
