// Countdown to Christmas: an advent calendar of 25 tiles on a fresh green.
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const partsOf = day => { const d = new Date(day * DAY); return { year: d.getUTCFullYear(), month: d.getUTCMonth() + 1, n: d.getUTCDate(), weekday: d.getUTCDay() }; };
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
const nextOccurrence = (month, n, now, zone) => { const today = dayOf(now, zone), year = partsOf(today).year; for (let y = year; y <= year + 8; y++) { const day = dayAt(y, +month, +n); if (day >= today && partsOf(day).n === +n) return day; } return undefined; };
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const P = (light, dark) => ({ light, dark });
const WHITE = "#FFFFFF", RED = "#D0122F", GOLD = "#FFD166", GOLD_INK = "#3A2A00";
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const { t, second, hero, root: base } = system({ ground: P("#0B6B4C", "#08402E"), well: P("#095A40", "#0B5038"), ink: WHITE, gray: "#FFFFFFC7", accent: RED });
const FEASTS = [["Vigilia", 12, 24], ["Santo Stefano", 12, 26], ["San Silvestro", 12, 31], ["Capodanno", 1, 1], ["Epifania", 1, 6]];
const inDays = n => (n === 0 ? "oggi" : n === 1 ? "domani" : "tra " + n + " giorni");

widget = {
  layout: 2,
  initialState: {},
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  render(ctx) {
    const f = ctx.family, W = ctx.width, H = ctx.height, today = dayOf(ctx.now, ctx.timeZone);
    const xmas = nextOccurrence(12, 25, ctx.now, ctx.timeZone), left = xmas - today, first = xmas - 24;
    const label = left === 0 ? "Buon Natale!" : left === 1 ? "Giorno a Natale" : "Giorni a Natale";
    const value = left === 0 ? "Oggi" : String(left);
    const when = left === 1 ? "Domani, " + sayDay(xmas, ctx.locale, { day: "numeric", month: "long" }) : sayDay(xmas, ctx.locale, { weekday: "short", day: "numeric", month: "long" });
    const state = i => { const d = first + i - 1; return d < today ? "past" : d === today ? "now" : "next"; };
    const dots = (o) => Dots({ data: Array.from({ length: 25 }, (_, i) => (state(i + 1) === "past" ? 1 : 0)), color: RED, empty: { color: WHITE, opacity: 0.18 }, shape: "rounded", gap: 0.3,
      today: left <= 24 ? 24 - left : undefined, label: "Calendario dell'Avvento: " + Math.max(0, 25 - left) + " caselle aperte", ...o });
    const root = { ...base, design: "rounded", align: "leading", spacing: 0 };

    if (f === "small")
      return VStack(root, second(label, 13), t(value, 48, "bold", { contentTransition: "numericText", accentable: true }),
        Spacer(), dots({ columns: 13, maxWidth: "infinity", height: 18 }));

    const head = VStack({ align: "leading", spacing: 6, ...LEFT }, hero(label, value, 48), second(when));
    if (f === "medium")
      return HStack({ ...root, spacing: 16, align: "center" }, head, dots({ columns: 5, width: 112, height: 112 }));

    // large and extraLarge: the advent calendar as real numbered tiles
    const g = 8, s = Math.floor((W - 40 - 6 * g) / 7);
    const tile = i => { const st = state(i), now = st === "now";
      return ZStack({ width: s, height: s, background: now ? GOLD : st === "past" ? RED : { color: WHITE, opacity: 0.16 }, cornerRadius: 10,
        border: now ? { color: WHITE, width: 2 } : undefined, label: i + " dicembre" + (st === "past" ? ", aperta" : now ? ", oggi" : "") },
        i === 25 ? Icon("gift", { font: 17, style: "fill", color: now ? GOLD_INK : WHITE }) : Text(String(i), { font: 15, weight: "semibold", color: now ? GOLD_INK : WHITE, monospacedDigit: true })); };
    const grid = Grid({ hSpacing: g, vSpacing: g }, [0, 1, 2, 3].map(r => GridRow(Array.from({ length: r < 3 ? 7 : 4 }, (_, c) => tile(r * 7 + c + 1)))));
    const top = HStack({ spacing: 12, align: "top" }, head, Icon("gift", { font: 48, style: "duotone", color: WHITE, fill: RED, label: "Regalo" }));
    if (f === "large")
      return VStack({ ...root, spacing: 16 }, top, grid, Spacer({ minLength: 0 }));

    const feasts = FEASTS.map(([name, m, d]) => { const day = nextOccurrence(m, d, ctx.now, ctx.timeZone); return { name, day, n: day - today }; }).sort((a, b) => a.n - b.n);
    const rest = H - 40 - 108 - 16 - (4 * s + 3 * g) - 16, rh = Math.floor((rest - 32) / feasts.length);
    const row = e => HStack({ spacing: 12, height: rh, maxWidth: "infinity" }, t(e.name, 15, "semibold", LEFT), second(sayDay(e.day, ctx.locale, { day: "numeric", month: "short" })), t(inDays(e.n), 15, "semibold", { width: 104, textAlign: "trailing", frameAlign: "trailing", monospacedDigit: true }));
    return VStack({ ...root, spacing: 16 }, top, grid,
      List({ id: "feste", spacing: 0 }, Header({ height: 32 }, t("Le altre feste", 17, "semibold", { ...LEFT, minScale: 0.8 })), feasts.map(row)));
  },
};
