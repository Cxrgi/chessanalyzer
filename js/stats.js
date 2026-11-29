// Auswertung der eigenen Partien: welche Partien zählen (Zeitraum, Bedenkzeit), in welcher Reihenfolge
// (nach Spieldatum, nicht nach Analysezeitpunkt) und Kennzahlen pro Partie – damit alte Partien
// das Bild nicht verfälschen und Fortschritt sichtbar wird.

export const RANGES = { n30: 'Letzte 30 Partien', d90: 'Letzte 90 Tage', all: 'Alle' };
export const TIME_CLASSES = { bullet: 'Bullet', blitz: 'Blitz', rapid: 'Schnellschach', daily: 'Fernschach' };
const DAY = 86400000;

/** Wann die Partie gespielt wurde (ms). Ältere Einträge kennen nur das Datum – dann Tagesmitte. */
export function playedAt(m) {
  if (m.played) return m.played;
  const t = /^\d{4}-\d{2}-\d{2}$/.test(m.date || '') ? Date.parse(m.date + 'T12:00:00Z') : NaN;
  return Number.isFinite(t) ? t : m.at || 0;
}

/** Älteste zuerst; bei gleichem Spielzeitpunkt entscheidet die Analysezeit. */
export function byPlayed(list) {
  return [...list].sort((a, b) => playedAt(a) - playedAt(b) || (a.at || 0) - (b.at || 0));
}

/** Nur Partien, bei denen die eigene Seite und die Genauigkeit bekannt sind. */
export const ownGames = (metas) => metas.filter((m) => m.you && m.acc && m.acc[m.you] != null);

/**
 * Wählt die Partien für die Auswertung: Bedenkzeit-Filter, dann Zeitraum.
 * Liefert zusätzlich den gleich großen Block davor (für „besser/schlechter als vorher“).
 */
export function selectGames(metas, { range = 'n30', tc = 'all' } = {}, now = Date.now()) {
  const pool = byPlayed(ownGames(metas).filter((m) => tc === 'all' || m.timeClass === tc));
  let games, before;
  if (range === 'd90') {
    const from = now - 90 * DAY;
    games = pool.filter((m) => playedAt(m) >= from);
    before = pool.filter((m) => playedAt(m) >= from - 90 * DAY && playedAt(m) < from);
  } else if (range === 'all') {
    games = pool;
    before = [];
  } else {
    games = pool.slice(-30);
    before = pool.slice(-60, -30);
  }
  return { games, before, pool };
}

export const average = (xs) => (xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null);
export const accuracyOf = (games) => average(games.map((m) => m.acc[m.you]));

/** Grobe Fehler je Art, umgerechnet auf eine Partie (nur Partien mit Fehlerauswertung zählen). */
export function tagRates(games) {
  const withTags = games.filter((m) => m.tags);
  const sum = {};
  for (const m of withTags) for (const [t, n] of Object.entries(m.tags[m.you] || {})) sum[t] = (sum[t] || 0) + n;
  const rates = {};
  for (const [t, n] of Object.entries(sum)) rates[t] = n / withTags.length;
  return { rates, games: withTags.length, total: Object.values(sum).reduce((a, b) => a + b, 0) };
}

/** Bedenkzeiten, die in den eigenen Partien vorkommen (für die Auswahl). */
export function timeClassesIn(metas) {
  const seen = {};
  for (const m of ownGames(metas)) if (TIME_CLASSES[m.timeClass]) seen[m.timeClass] = (seen[m.timeClass] || 0) + 1;
  return Object.keys(TIME_CLASSES).filter((k) => seen[k]).map((k) => [k, seen[k]]);
}

/** Zeitraum der Auswahl als Text, z. B. „01.10. – 28.11.2026“. */
export function spanText(games) {
  if (!games.length) return '';
  const f = (t, year) => {
    const d = new Date(t);
    return `${String(d.getDate()).padStart(2, '0')}.${String(d.getMonth() + 1).padStart(2, '0')}.${year ? d.getFullYear() : ''}`;
  };
  const a = playedAt(games[0]), b = playedAt(games[games.length - 1]);
  const sameYear = new Date(a).getFullYear() === new Date(b).getFullYear();
  return a === b ? f(b, true) : `${f(a, !sameYear)} – ${f(b, true)}`;
}

/** Für lange Verläufe: Mittelwerte über Gruppen, damit die Kurve lesbar bleibt. */
export function downsample(values, max = 40) {
  if (values.length <= max) return values;
  const out = [];
  const size = values.length / max;
  for (let i = 0; i < max; i++) out.push(average(values.slice(Math.floor(i * size), Math.floor((i + 1) * size))));
  return out;
}
