---
name: logo-icona-app
description: Crea loghi in stile icona app macOS/iOS moderna (squircle a curvatura continua, un solo glifo centrale, gradiente leggero, ombre morbide, tocco materico) e propone sempre tre varianti diverse, ognuna con prompt per ChatGPT/Nano Banana e anteprima SVG costruita su una griglia precisa. Usa questa skill quando l'utente chiede un logo, un'icona, un'app icon, un marchio o un simbolo per un brand, un progetto, un canale, una serie o un'app, anche se dice solo "fammi un logo per X" o "mi serve un'icona".
---

# Logo Icona App

Trasforma il nome o l'idea di un brand in tre proposte di logo nello stile delle icone app macOS Tahoe / iOS 26, con misure ricavate da icone reali di riferimento.

## Quando attivarti

- "Fammi un logo per <brand/progetto/canale/serie>"
- "Mi serve un'icona per la mia app / il mio sito"
- "Proponimi un simbolo / marchio per <X>"
- L'utente descrive un progetto e chiede "che logo ci starebbe?"

## 1. Griglia e misure (tela 1024 × 1024)

Tutte le percentuali sono riferite al **lato dello squircle (824 px)**, che parte da x=100, y=100.

| Elemento | Misura |
|---|---|
| Squircle | 824 × 824 centrato, **curvatura continua** (non `rx` semplice): raggio 214 px con smoothing 0.6, cioè la path del template |
| Presentazione | squircle ≈ 46% della larghezza dell'immagine, centrato, su nero puro |
| Margine di sicurezza | **≥ 10%** (82 px) da ogni bordo per glifo e testo, tranne gli elementi che escono dai bordi apposta |
| Ingombro glifo centrato | **65–75%** del lato (535–620 px); glifo "leggero" (petali, linee) fino all'80% |
| Baricentro | 50% orizzontale, **48–50% verticale** (otticamente appena sopra il centro) |
| Spessore linee | **4–5%** del lato (33–41 px), uguale in tutto il glifo, estremità arrotondate |
| Area coperta dal glifo | 18–30% della superficie per i glifi centrati; 55–65% per silhouette e motivi che escono dai bordi |
| Ombra glifo | verso il basso, offset ≈ 2% (16 px), sfocatura ≈ 2,5% (stdDeviation 10), opacità 25–35% |
| Ombra oggetti in rilievo | offset ≈ 3% (24 px), sfocatura ≈ 3,5%, opacità 30–40% |
| Bordo (rim) | filo di luce di 3–5 px lungo tutto il bordo: più chiaro in alto, più scuro in basso |

## 2. Schemi di composizione (scegline uno per variante)

1. **Centrato** (fiore, bussola, gatto pixel, nuvola, gatto-play): un glifo solo, 65–75% del lato, baricentro (50%, 49%), simmetria o equilibrio radiale. Elementi minori (baffi, scintille) restano dentro il margine del 10%.
2. **Orizzonte / silhouette** (faccina che dorme): una forma scura riempie il **65–70% inferiore** ed esce da sinistra, destra e basso. In alto resta una fascia di colore del 25–35%; le "gobbe" (capelli, orecchie) arrivano fino all'8–10% dal bordo superiore. I tratti del viso stanno al **60–75% di altezza**, occhi larghi circa il 24% ciascuno, distanza tra gli occhi ≈ 20%.
3. **Disco focale + linee che escono** (mappa): un motivo di linee o archi concentrici esce da 3 lati; un disco scuro di raggio ≈ 25% sta nel terzo superiore destro (centro ≈ 58%, 33%) e contiene un piccolo simbolo chiaro.
4. **Oggetto con scritta** (frigo): lo squircle è l'oggetto. **Scritta al 22–33% di altezza**, centrata, larga ≈ 48% del lato. Oggetto principale (maniglia, pulsante) nella metà bassa (64–83% di altezza), allineato a sinistra; accessori piccoli raggruppati a destra (38–93% x).
5. **Collage diagonale** (CLUED): 3 elementi da ≈ 30% del lato ciascuno, su una diagonale a zig-zag, ruotati di ±5–8°, collegati da un filo o una linea. L'etichetta con il nome sta in **alto a sinistra** (11–48% x, 8–30% y), ruotata di −10/−15°.
6. **Materiale sul bordo** (blueprint): un effetto materico occupa una fascia laterale (carta arrotolata ≈ 24% a sinistra) e il glifo sta al centro dello spazio rimasto (≈ 52%, 48%), largo ≈ 45–50%. Sotto si può intravedere la griglia di costruzione delle icone (cerchi e diagonali) a bassa opacità.

## 3. Regole sul testo

- **Di norma niente testo.** Il testo compare solo se fa parte di un oggetto (etichetta, scritta in rilievo, adesivo).
- Al massimo **una parola principale**, meglio se di 6 lettere o meno, TUTTA MAIUSCOLA.
- **Posizione:** terzo superiore (22–33% di altezza) centrato, oppure etichetta inclinata in alto a sinistra. Mai al centro sopra il glifo, mai in basso.
- **Dimensioni:** lettere alte **9–11%** del lato (75–90 px), parola larga **40–50%** del lato. Margine dal bordo ≥ 10%.
- **Stile A, in rilievo** (FRIDGE): bastoni condensato molto pesante, spaziatura stretta (da −1% a 0), stesso colore della superficie ma 2–3 toni più scuro, con ombra corta. Effetto stampato/inciso.
- **Stile B, etichetta** (CLUED): lettere stencil o condensate scure su nastro kraft o carta, **spaziatura larga** (≈ 0,25–0,35 em), etichetta piegata a fisarmonica o strappata, inclinata.
- **Adesivi secondari:** testo piccolissimo (3–4% del lato) dentro adesivi con bordo bianco fustellato. Solo come dettaglio, massimo 3.
- Mai più di due stili di testo nella stessa icona.

## 4. Colore e materiali

- Palette: **1 tinta principale + 1 neutro**, al massimo 3 colori più il neutro.
- Gradienti sottili: verticali (rosso #E8352A → arancio #EE6E2C; azzurro #4A90F0 → blu #2E6FE0) oppure **diagonali pastello** (rosa #F5A3F0 in basso a sinistra → azzurro ghiaccio #DDE9F5 in alto a destra).
- Fondi neutri tipici: bianco #F7F7F7 → #E4E4E4, grigio frigo #D9DEE2 → #A9AFB4, grafite #3A3835 → #262523.
- Glifo su fondo chiaro: grafite #2B2F31 con leggero gradiente verso #5E6A6C. Glifo su fondo saturo: crema #FCE3CF o quasi-nero tinto del colore del fondo (#2A1420, #3B0F0E).
- Profondità: glifo **in rilievo** (ombra sotto) oppure **inciso** (ombra interna in alto e bordo chiaro in basso).
- Materiali possibili: carta (arrotolata, strappata), polaroid con puntine, plastica opaca, metallo satinato, nastro kraft, texture a matita. Sempre pochi dettagli.

## 5. Contenuto

- **Una sola idea**, leggibile anche a 32 px.
- Forme geometriche semplici: ellissi, cerchi, archi concentrici, triangoli arrotondati, linee di spessore costante.
- **Doppio significato** quando possibile: gatto + tasto play, gatto + fumetto, nuvola + arco, bussola + paesaggio.
- Mascotte minimali: occhi come mezzelune, archi o rettangoli; bocca piccola; nient'altro.
- Glifi pixel/geometrici: angoli vivi ma ombra morbida. Glifi organici: tutto arrotondato.

**Da evitare:** contorni neri spessi, clipart, neon e glow forti, 3D lucido "plasticoso", testo al centro, più di 3 elementi, simboli generici (lampadina, ingranaggio) senza un twist, elementi che sfiorano il bordo senza uscirne chiaramente (o stanno nel margine del 10% o escono per almeno il 15%).

## 6. Le tre varianti

| # | Famiglia | Schemi consigliati |
|---|---|---|
| A | **Glifo minimale**: fondo neutro, glifo monocromo (+1 accento), rilievo o incisione | 1 Centrato |
| B | **Colore + mascotte/silhouette**: gradiente saturo, personaggio o doppio significato | 2 Orizzonte, 3 Disco focale, 1 Centrato |
| C | **Oggetto materico**: lo squircle diventa un oggetto del mondo del brand | 4 Oggetto con scritta, 5 Collage, 6 Materiale sul bordo |

Le tre varianti devono avere **metafore diverse** e **schemi diversi**.

## Workflow

1. Se manca il nome o il settore del brand, chiedi solo quello. Tutto il resto lo decidi tu.
2. Per ogni variante scegli metafora e schema, poi disegna l'SVG dal template rispettando la griglia (sezione 1).
3. Se puoi, salva gli `.svg`, crea le anteprime `.png` e un'anteprima unica con le tre icone affiancate su nero.
4. **Controllo finale** di ogni icona: margini ≥ 10%? Baricentro ≈ (50%, 49%)? Linee al 4–5%? Testo nel terzo superiore e largo ≤ 50%? Leggibile a 64 px? Correggi prima di mostrarla.
5. Chiudi chiedendo quale variante sviluppare.

## Output esatto

Per ciascuna variante (A, B, C):

```
### Variante A — <nome breve dell'idea>
**Idea:** <1 frase: metafora e doppio significato>
**Schema:** <nome dello schema>
**Palette:** <hex principali>

**Prompt (ChatGPT / Nano Banana):**
<prompt in inglese, un paragrafo>

**SVG:** <codice SVG o file allegato>
```

Poi una sola riga: "Quale sviluppiamo?"

## Struttura del prompt immagine (in inglese)

```
macOS Tahoe app icon, continuous-curvature squircle centered on a pure black background,
the icon takes about half of the frame width, [FONDO: colore + gradiente],
[SCHEMA: centered single glyph about 70% of the icon / dark silhouette filling the lower two thirds and bleeding off the edges / ...],
[GLIFO + doppio significato], [TESTO se previsto: bold condensed uppercase word "X" embossed in the upper third],
[MATERIALE: soft embossed / debossed / paper...], uniform stroke weight, generous 10% safe margin,
soft short drop shadow below the glyph, thin light rim highlight on the top edge, limited palette of [colori],
clean vector shapes, 1:1, [no text / no other text]
```

## Template SVG

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <defs>
    <!-- squircle a curvatura continua (824 px, raggio 214, smoothing 0.6) -->
    <path id="sqp" d="M581.6 100 c119.9 0 179.8 0 225.6 23.3 a214 214 0 0 1 93.5 93.5 c23.3 45.8 23.3 105.7 23.3 225.6 L924 581.6 c0 119.9 0 179.8 -23.3 225.6 a214 214 0 0 1 -93.5 93.5 c-45.8 23.3 -105.7 23.3 -225.6 23.3 L442.4 924 c-119.9 0 -179.8 0 -225.6 -23.3 a214 214 0 0 1 -93.5 -93.5 c-23.3 -45.8 -23.3 -105.7 -23.3 -225.6 L100 442.4 c0 -119.9 0 -179.8 23.3 -225.6 a214 214 0 0 1 93.5 -93.5 c45.8 -23.3 105.7 -23.3 225.6 -23.3 Z"/>
    <clipPath id="sq"><use href="#sqp"/></clipPath>
    <!-- fondo: cambia i colori (verticale: y2="1"; diagonale: x1="0" y1="1" x2="1" y2="0") -->
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F7F7F7"/>
      <stop offset="1" stop-color="#E4E4E4"/>
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity=".6"/>
      <stop offset=".3" stop-color="#fff" stop-opacity=".08"/>
      <stop offset="1" stop-color="#000" stop-opacity=".22"/>
    </linearGradient>
    <!-- ombra icona -->
    <filter id="icon" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#000" flood-opacity=".35"/>
    </filter>
    <!-- glifo in rilievo: offset 2%, sfocatura 2,5% -->
    <filter id="emboss" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="16" stdDeviation="10" flood-color="#000" flood-opacity=".3"/>
    </filter>
    <!-- oggetto più staccato: offset 3% -->
    <filter id="lift" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="24" stdDeviation="16" flood-color="#000" flood-opacity=".35"/>
    </filter>
    <!-- glifo inciso -->
    <filter id="deboss" x="-10%" y="-10%" width="120%" height="120%">
      <feOffset dy="8"/><feGaussianBlur stdDeviation="7" result="b"/>
      <feComposite in="SourceAlpha" in2="b" operator="arithmetic" k2="1" k3="-1" result="i"/>
      <feFlood flood-color="#000" flood-opacity=".5"/><feComposite in2="i" operator="in"/>
      <feComposite in2="SourceGraphic" operator="over"/>
    </filter>
  </defs>
  <rect width="1024" height="1024" fill="#000"/>
  <use href="#sqp" fill="url(#bg)" filter="url(#icon)"/>
  <g clip-path="url(#sq)">
    <!-- GLIFO QUI. Area sicura: 182–842 (margine 10%). Centro ottico: 512, 504.
         Linee: stroke-width 33–41, stroke-linecap="round". -->
  </g>
  <use href="#sqp" fill="none" stroke="url(#rim)" stroke-width="5"/>
</svg>
```

Coordinate utili (tela 1024): 10% = 182 · 25% = 306 · 33% = 372 · 50% = 512 · 66% = 644 · 75% = 718 · 90% = 842.

## Regole

1. Sempre **tre** varianti A/B/C, con metafore e schemi diversi.
2. Rispetta griglia, margini e regole sul testo delle sezioni 1–3: sono misurati su icone reali.
3. Se l'utente non dà il nome o il settore, chiedilo; non inventare un brand.
4. Se l'utente dà colori o vincoli del brand, usali in tutte e tre le varianti.
5. Risposta breve: niente teoria, solo le tre schede e la domanda finale.
6. Non copiare icone di app esistenti: lo stile sì, i simboli specifici no.

## Esempio

Input:
> Fammi un logo per "Pausa", un'app di meditazione

Output (riassunto):
- **A — Respiro** (Centrato): fondo bianco perla, tre ellissi grafite incise disposte a onda, ingombro 70%, baricentro (50%, 49%). Palette #F7F7F7, #2B2F31.
- **B — Sonnellino** (Orizzonte): gradiente lilla→menta in alto, testa-nuvola quasi nera che riempie il 65% inferiore ed esce dai bordi, occhi chiusi a mezzaluna al 66% di altezza. Palette #C9A7F5, #B5F0E0, #1E1424.
- **C — Clessidra di carta** (Oggetto con scritta): squircle sabbia con texture carta, scritta "PAUSA" incisa al 28% di altezza larga 46%, clessidra origami nella metà bassa. Palette #E9DCC3, #B4552D.

Quale sviluppiamo?
