---
name: logo-icona-app
description: Crea loghi in stile icona app macOS/iOS moderna (squircle, un solo glifo centrale, gradiente leggero, ombre morbide e un tocco materico) e propone sempre tre varianti diverse, ognuna con prompt per ChatGPT/Nano Banana e anteprima SVG. Usa questa skill quando l'utente chiede un logo, un'icona, un'app icon, un marchio o un simbolo per un brand, un progetto, un canale o un'app, anche se dice solo "fammi un logo per X" o "mi serve un'icona".
---

# Logo Icona App

Trasforma il nome o l'idea di un brand in tre proposte di logo nello stile delle icone app macOS Tahoe / iOS 26: squircle, glifo unico, profondità morbida.

## Quando attivarti

- "Fammi un logo per <brand/progetto/canale>"
- "Mi serve un'icona per la mia app / il mio sito"
- "Proponimi un simbolo / marchio per <X>"
- L'utente descrive un progetto e chiede "che logo ci starebbe?"

## DNA dello stile (regole da rispettare sempre)

**Forma base**
1. Tela 1024×1024. L'icona è uno **squircle** (quadrato a curvatura continua) di 824×824 centrato, raggio angoli ~185 px (~22%).
2. Lo squircle ha profondità: luce dall'alto (bordo superiore leggermente più chiaro), bordo inferiore un filo più scuro, leggero bevel/rim interno. Mai piatto al 100%.
3. In presentazione l'icona sta su **sfondo nero puro**, centrata, con molto respiro.

**Contenuto**
4. **Una sola idea**: un glifo centrale leggibile anche a 32 px. Niente scene, niente più di 3 elementi.
5. Il glifo occupa ~55–70% dello squircle, centrato otticamente (di solito un po' sopra il centro geometrico).
6. Forme geometriche semplici: ellissi, cerchi, archi concentrici, linee di spessore costante, triangoli arrotondati. Angoli sempre leggermente smussati.
7. **Doppio significato** quando possibile: gatto + tasto play, gatto + fumetto, nuvola + arco/persona, bussola + paesaggio. È la cosa che rende l'icona memorabile.
8. Personaggi = mascotte minimali: occhi come semplici forme (mezzelune, rettangoli, archi), bocca piccola, nessun dettaglio extra.
9. Il glifo può **uscire dai bordi** (crop) o sovrapporsi allo sfondo come silhouette: crea dinamismo.
10. Testo solo se fa parte di un oggetto (etichetta, scritta in rilievo). Mai il nome del brand scritto a caso nell'icona.

**Colore**
11. Palette ridotta: **1 tinta principale + 1 neutro** (bianco caldo, crema, grafite, quasi-nero). Massimo 3 colori più il neutro.
12. Gradiente **sottile e verticale** (es. rosso→arancio, rosa→lilla→menta, verde chiaro→verde acqua). Mai gradienti arcobaleno o ad alto contrasto.
13. Fondi neutri (bianco/grigio chiaro o grafite) con glifo scuro, oppure fondi saturi con glifo crema/scuro.

**Profondità e materiali**
14. Glifo in **rilievo** (ombra morbida sotto, offset verso il basso, blur ampio, opacità 20–35%) oppure **inciso** (ombra interna, come i petali stampati nel gesso).
15. Ombre sempre morbide e coerenti con la luce dall'alto. Niente ombre dure o lunghe "flat design".
16. Materiale opzionale ma leggero: carta che si arrotola, texture a matita, plastica opaca, metallo satinato, polaroid con puntine. Lo squircle può *diventare* l'oggetto (anta di frigo, foglio di progetto, bacheca).

**Da evitare**
- Contorni neri spessi, stile clipart, effetti neon/glow forti, 3D lucido "plasticoso", troppi dettagli, loghi testuali, stock icon generiche (lampadina, ingranaggio) senza un twist.

## Le tre varianti (sempre queste tre famiglie, una per tipo)

| # | Famiglia | Descrizione |
|---|----------|-------------|
| A | **Glifo minimale** | Fondo neutro chiaro (bianco/grigio perla) o grafite, glifo monocromo scuro (o un solo accento di colore), ombra morbida o effetto inciso. Massima pulizia. |
| B | **Colore + mascotte/silhouette** | Fondo con gradiente saturo, glifo crema o quasi-nero con doppio significato o faccina minimale, può uscire dai bordi. Più personalità. |
| C | **Oggetto materico** | Lo squircle diventa un oggetto fisico legato al brand (carta, bacheca, sportello, etichetta), dettagli semi-realistici ma pochi. Più racconto. |

Le tre varianti devono usare **metafore diverse**, non lo stesso simbolo in tre colori.

## Workflow

1. Se manca il nome o il settore del brand, chiedi solo quello (una riga). Tutto il resto lo decidi tu.
2. Per ogni variante scegli una metafora e scrivi il blocco di output.
3. Disegna l'SVG partendo dal template qui sotto; se puoi, salvalo come file `.svg` (e un'anteprima `.png`) e mostralo all'utente.
4. Chiudi chiedendo quale variante sviluppare.

## Output esatto

Per ciascuna variante (A, B, C):

```
### Variante A — <nome breve dell'idea>
**Idea:** <1 frase: metafora e doppio significato>
**Palette:** <hex principali>

**Prompt (ChatGPT / Nano Banana):**
<prompt in inglese, un paragrafo>

**SVG:** <codice SVG o file allegato>
```

Poi una sola riga: "Quale sviluppiamo?"

## Struttura del prompt immagine (in inglese)

```
macOS app icon, rounded squircle shape centered on a pure black background,
[FONDO: colore + gradiente], single central glyph: [GLIFO + doppio significato],
[MATERIALE/RILIEVO: soft embossed / debossed / paper texture...],
soft diffuse drop shadow, subtle top highlight and rim bevel, minimal,
limited palette of [colori], clean vector-like shapes, high detail, 1:1, no extra text
```

## Template SVG di partenza

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <defs>
    <!-- gradiente fondo: cambia i due colori -->
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FF4A2E"/>
      <stop offset="1" stop-color="#F07A2C"/>
    </linearGradient>
    <!-- luce sul bordo superiore -->
    <linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".55"/>
      <stop offset=".25" stop-color="#fff" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".25"/>
    </linearGradient>
    <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#000" flood-opacity=".3"/>
    </filter>
    <filter id="inset" x="-10%" y="-10%" width="120%" height="120%">
      <feOffset dy="6"/><feGaussianBlur stdDeviation="6" result="b"/>
      <feComposite in="SourceAlpha" in2="b" operator="arithmetic" k2="1" k3="-1" result="i"/>
      <feFlood flood-color="#000" flood-opacity=".45"/><feComposite in2="i" operator="in"/>
      <feComposite in2="SourceGraphic" operator="over"/>
    </filter>
    <clipPath id="sq"><rect x="100" y="100" width="824" height="824" rx="185"/></clipPath>
  </defs>
  <rect width="1024" height="1024" fill="#000"/>
  <g filter="url(#shadow)">
    <rect x="100" y="100" width="824" height="824" rx="185" fill="url(#bg)"/>
  </g>
  <g clip-path="url(#sq)">
    <!-- GLIFO QUI: usa filter="url(#shadow)" per rilievo, filter="url(#inset)" per inciso -->
  </g>
  <rect x="102" y="102" width="820" height="820" rx="183" fill="none" stroke="url(#rim)" stroke-width="4"/>
</svg>
```

## Regole

1. Sempre **tre** varianti, una per famiglia A/B/C, con metafore diverse.
2. Rispetta il DNA dello stile: squircle, un solo glifo, palette ridotta, ombre morbide.
3. Se l'utente non dà il nome/settore, chiedilo; non inventare un brand.
4. Se l'utente dà colori o vincoli del brand, usali in tutte e tre le varianti.
5. Risposta breve: niente spiegazioni teoriche, solo le tre schede e la domanda finale.
6. Non copiare icone di app esistenti: lo stile sì, i simboli specifici no.

## Esempio

Input:
> Fammi un logo per "Pausa", un'app di meditazione

Output (riassunto):
- **A — Respiro**: fondo bianco perla, tre ellissi grafite incise disposte come un'onda che sale e scende. Palette #F2F2F0, #2E3436.
- **B — Sonnellino**: gradiente lilla→menta, testa-nuvola quasi nera che esce dal bordo in basso con due occhi chiusi a mezzaluna bianchi. Palette #C9A7F5, #B5F0E0, #1E1424.
- **C — Clessidra di carta**: squircle sabbia con texture carta, clessidra piegata in origami che diventa il simbolo pausa "‖". Palette #E9DCC3, #B4552D.

Quale sviluppiamo?
