// Schedule for the fictional route. Times are milliseconds of animation.
export function replay(names) {
  const via = names.includes("Harbor");
  const events = names.map((name, i) => ({
    name, i, start: 3450 * i,
    dwell: name === "Harbor" ? 1660 : 970
  }));
  const schedule = new Map(events.map(event => [event.name, event]));
  const duration = events.at(-1).start + 2620;
  function sample(ms) {
    const t = (ms + duration) % duration;
    const event = events.findLast(q => t >= q.start) || events[0];
    const elapsed = t - event.start;
    const i = event.i;
    if (elapsed < event.dwell) return { i, next: i, phase: 0, stop: event.name, approach: elapsed };
    if (i === events.length - 1) {
      // A short fade loops the replay without moving the train backwards.
      return { i, next: i, phase: 0, stop: event.name, approach: elapsed,
        opacity: Math.max(0, Math.min(1, (duration - t - 120) / 455)) };
    }
    const p = (elapsed - event.dwell) / (3450 - event.dwell);
    return { i, next: i + 1, phase: p * p * (3 - 2 * p), stop: null };
  }
  return {
    via, duration, sample,
    next(name) { return names[(schedule.get(name)?.i ?? -2) + 1]; },
    dwell(name) { return schedule.get(name)?.dwell ?? 0; }
  };
}
