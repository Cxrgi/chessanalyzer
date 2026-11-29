// Auswertung der eigenen Partien (Profil, Trainieren-Seite): Reihenfolge, Zeitraum, Fehler pro Partie
import test from 'node:test';
import assert from 'node:assert/strict';
import { playedAt, byPlayed, selectGames, tagRates, timeClassesIn, spanText, downsample } from '../js/stats.js';
import { playedFromHeaders } from '../js/chesscom.js';

const DAY = 86400000;
const NOW = Date.parse('2026-11-29T12:00:00Z');
const game = (i, extra = {}) => ({
  id: 'g' + i, you: 'w', acc: { w: 50 + i, b: 50 }, result: '1-0', timeClass: 'blitz',
  date: new Date(NOW - (100 - i) * DAY).toISOString().slice(0, 10), at: NOW + i, ...extra,
});

test('Reihenfolge nach Spieldatum, nicht nach Analysezeitpunkt', () => {
  // Eine alte Partie, die erst heute analysiert wurde, darf nicht als „neueste“ gelten
  const old = game(1, { at: NOW + 1000 });
  const recent = game(90, { at: NOW - 1000 });
  assert.deepEqual(byPlayed([recent, old]).map((m) => m.id), ['g1', 'g90']);
  // genaue Spielzeit schlägt das reine Datum
  assert.equal(playedAt({ played: 123, date: '2020-01-01' }), 123);
  // ohne Datum: Analysezeitpunkt als Notlösung
  assert.equal(playedAt({ date: '', at: 77 }), 77);
});

test('Zeitraum: letzte 30 Partien mit gleich großem Block davor', () => {
  const metas = Array.from({ length: 70 }, (_, i) => game(i + 1));
  const { games, before } = selectGames(metas, { range: 'n30' }, NOW);
  assert.equal(games.length, 30);
  assert.equal(games[29].id, 'g70');
  assert.equal(games[0].id, 'g41');
  assert.deepEqual([before.length, before[0].id, before[29].id], [30, 'g11', 'g40']);
});

test('Zeitraum: letzte 90 Tage und Bedenkzeit-Filter', () => {
  const metas = [game(5), game(20), game(95), game(99, { timeClass: 'bullet' }), { id: 'x', you: null, acc: { w: 1 } }];
  const d90 = selectGames(metas, { range: 'd90' }, NOW);
  assert.deepEqual(d90.games.map((m) => m.id), ['g20', 'g95', 'g99']);
  assert.deepEqual(d90.before.map((m) => m.id), ['g5']);
  const blitz = selectGames(metas, { range: 'all', tc: 'blitz' }, NOW);
  assert.deepEqual(blitz.games.map((m) => m.id), ['g5', 'g20', 'g95']);
  assert.deepEqual(timeClassesIn(metas), [['bullet', 1], ['blitz', 3]]);
});

test('Fehler pro Partie statt Gesamtzahl', () => {
  const games = [
    { you: 'w', tags: { w: { hung: 2, pin: 1 }, b: { hung: 5 } } },
    { you: 'b', tags: { w: {}, b: { hung: 1 } } },
    { you: 'w' }, // ohne Fehlerauswertung: zählt nicht mit
  ];
  const r = tagRates(games);
  assert.equal(r.games, 2);
  assert.equal(r.total, 4);
  assert.equal(r.rates.hung, 1.5);
  assert.equal(r.rates.pin, 0.5);
});

test('Spielzeit aus PGN-Kopfzeilen, Zeitraum als Text, Verlauf glätten', () => {
  assert.equal(playedFromHeaders({ UTCDate: '2026.11.20', UTCTime: '18:05:09' }), Date.parse('2026-11-20T18:05:09Z'));
  assert.equal(playedFromHeaders({ EndDate: '2026.11.20', EndTime: '18:05' }), Date.parse('2026-11-20T18:05:00Z'));
  assert.equal(playedFromHeaders({ Date: '2026.11.20' }), null);
  assert.equal(playedFromHeaders({ UTCDate: '????.??.??' }), null);
  assert.equal(spanText([{ played: Date.parse('2026-10-01T12:00:00') }, { played: Date.parse('2026-11-28T12:00:00') }]), '01.10. – 28.11.2026');
  assert.equal(downsample([1, 2, 3, 4], 2).join(), '1.5,3.5');
  assert.equal(downsample([1, 2], 40).length, 2);
});
