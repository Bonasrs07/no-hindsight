// The page: asks the simulator for a run, then shows it up to the day the visitor picked.

const WAYS = [
  ['rule', 'This strategy'],
  ['hold', 'Just holding'],
  ['hindsight', 'With hindsight'],
];
const HEIGHT = 230;
const EDGE = 14; // room above and below the lines

const $ = (id) => document.getElementById(id);
const dollars = (value) => `$${Math.round(value).toLocaleString('en-US')}`;

let run; // the last answer of the simulator
let playing;
let asked = 0;

async function simulate() {
  const mine = ++asked;
  $('charts').classList.add('waiting');
  try {
    const answer = await fetch(`/api/simulate?${new URLSearchParams(new FormData($('choices')))}`);
    if (!answer.ok) throw new Error();
    const data = await answer.json();
    if (mine !== asked) return; // a newer question is on its way
    run = data;
    $('problem').textContent = '';
    draw();
  } catch {
    if (mine === asked) $('problem').textContent = 'The simulator did not answer. Change something to try again.';
  }
  if (mine === asked) $('charts').classList.remove('waiting');
}

function draw() {
  if (!run) return;
  const today = Number($('today').value);
  const days = run.prices.length;
  const width = $('price').clientWidth;
  const left = 56;
  const x = (day) => left + ((width - left) * day) / (days - 1);
  const now = x(today - 1);
  const seen = (values) => values.slice(0, today);

  // Price, with the days the strategy owned it tinted
  const [low, high] = [Math.min(...run.prices), Math.max(...run.prices)];
  const price = (value) => HEIGHT - EDGE - ((value - low) / (high - low)) * (HEIGHT - 2 * EDGE);
  chart('price', width, `Price until day ${today}`, [
    ...steps(low, high).flatMap((value) => guide(price(value), left, width, String(value))),
    ...owned(run.rule.trades, today).map(([from, to]) =>
      shape('rect', { class: 'owned', x: x(from), width: Math.max(1, x(to) - x(from)), y: 0, height: HEIGHT }),
    ),
    line('', seen(run.prices), x, price),
    ...cover(now, width, ['The strategy cannot see this', 'Not seen yet']),
  ]);

  // Worth of $1,000. Doubling lines, because hindsight leaves the others far below.
  const all = WAYS.flatMap(([way]) => run[way].worth);
  const [floor, roof] = [Math.log2(Math.min(...all)), Math.log2(Math.max(...all))];
  const worth = (value) => HEIGHT - EDGE - ((Math.log2(value) - floor) / (roof - floor || 1)) * (HEIGHT - 2 * EDGE);
  const doubles = [];
  for (let value = 1000 / 2 ** 6; value < 2 ** roof; value *= 2) if (Math.log2(value) >= floor) doubles.push(value);
  chart('worth', width, `Worth of $1,000 until day ${today}`, [
    ...doubles.flatMap((value) => guide(worth(value), left, width, dollars(value))),
    ...['hold', 'rule', 'hindsight'].map((way) => line(way, seen(run[way].worth), x, worth)),
    ...cover(now, width),
    ...WAYS.map(([way]) =>
      shape('circle', { class: `end ${way}`, cx: now, cy: worth(run[way].worth[today - 1]), r: 5 }),
    ),
  ]);

  $('day').textContent = `Day ${today} of ${days}`;
  $('so-far').caption.textContent = `Up to day ${today}`;
  $('so-far').tBodies[0].replaceChildren(
    ...WAYS.map(([way, name]) => {
      const row = document.createElement('tr');
      const head = document.createElement('th');
      head.scope = 'row';
      const key = document.createElement('span');
      key.className = `key ${way}`;
      head.append(key, name);
      row.append(head);
      const trades = run[way].trades.filter(([day]) => day < today).length;
      for (const text of [dollars(run[way].worth[today - 1]), trades]) row.insertCell().textContent = text;
      return row;
    }),
  );
}

/** The stretches between a purchase and the sale after it. */
function owned(trades, today) {
  const stretches = [];
  for (const [day, what] of trades) {
    if (day >= today) break;
    if (what === 'buy') stretches.push([day, today - 1]);
    else stretches.at(-1)[1] = day;
  }
  return stretches;
}

/** Three or four round numbers between two prices. */
function steps(low, high) {
  const size = [1, 2, 5, 10, 20, 25, 50, 100, 200, 500].find((step) => (high - low) / step <= 4) ?? 1000;
  const values = [];
  for (let value = Math.ceil(low / size) * size; value <= high; value += size) values.push(value);
  return values;
}

// Drawing

function shape(name, attributes, text) {
  const element = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
  if (text) element.textContent = text;
  return element;
}

const line = (name, values, x, y) =>
  shape('polyline', { class: `line ${name}`, points: values.map((value, day) => `${x(day)},${y(value)}`).join(' ') });

const guide = (y, left, width, label) => [
  shape('line', { class: 'grid', x1: left, x2: width, y1: y, y2: y }),
  shape('text', { x: 0, y: y + 5 }, label),
];

/** The black sheet over the days that have not happened yet. */
function cover(from, width, texts = []) {
  if (width - from < 1) return [];
  const sheet = shape('rect', { class: 'future', x: from, width: width - from, y: 0, height: HEIGHT });
  const middle = { class: 'cover', x: (from + width) / 2, y: HEIGHT / 2 + 5, 'text-anchor': 'middle' };
  const text = texts.find((one) => width - from > one.length * 9); // the longest that fits
  return text ? [sheet, shape('text', middle, text)] : [sheet];
}

function chart(id, width, label, shapes) {
  const svg = shape('svg', { height: HEIGHT, role: 'img', 'aria-label': `${label}. The table below has the numbers.` });
  svg.setAttribute('viewBox', `0 0 ${width} ${HEIGHT}`);
  svg.append(...shapes);
  $(id).replaceChildren(svg);
}

// Controls

function stop() {
  cancelAnimationFrame(playing);
  playing = undefined;
  $('play').textContent = 'Play';
}

$('play').addEventListener('click', () => {
  if (playing) return stop();
  const slider = $('today');
  const last = Number(slider.max);
  let day = Number(slider.value) >= last ? 2 : Number(slider.value);
  let before = performance.now();
  $('play').textContent = 'Pause';
  const next = (time) => {
    day = Math.min(last, day + (time - before) * 0.06); // sixty days a second
    before = time;
    slider.value = Math.floor(day);
    draw();
    if (day >= last) return stop();
    playing = requestAnimationFrame(next);
  };
  playing = requestAnimationFrame(next);
});

$('today').addEventListener('input', () => {
  stop();
  draw();
});

for (const id of ['price', 'worth']) {
  const move = (event) => {
    if (!run || (event.pointerType === 'mouse' && event.type === 'pointermove' && !event.buttons)) return;
    const box = $(id).getBoundingClientRect();
    const part = (event.clientX - box.left - 56) / (box.width - 56);
    stop();
    $('today').value = Math.round(1 + part * (run.prices.length - 1));
    draw();
  };
  $(id).addEventListener('pointerdown', move);
  $(id).addEventListener('pointermove', move);
}

$('choices').addEventListener('change', simulate);
$('choices').addEventListener('submit', (event) => {
  event.preventDefault();
  const number = $('choices').elements.number;
  number.value = (Number(number.value) % 50) + 1;
  simulate();
});
new ResizeObserver(draw).observe($('price'));
simulate();
