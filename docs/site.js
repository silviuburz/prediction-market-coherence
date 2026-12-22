"use strict";

const copyButton = document.getElementById("copy-citation");
const citation = document.getElementById("bibtex");
const copyStatus = document.getElementById("copy-status");

for (const picker of document.querySelectorAll(".panel-picker")) {
  const view = picker.closest("figure").querySelector(".figure-scroll");
  const plot = view.querySelector(".figure-plot");
  const focus = document.createElement("span");
  focus.className = "panel-focus";
  plot.append(focus);
  const note = document.createElement("p");
  note.className = "panel-note";
  note.setAttribute("role", "status");
  view.before(note);

  function centerPanel() {
    if (!focus.hidden) {
      view.scrollLeft = focus.offsetLeft - Math.max(0, (view.clientWidth - focus.offsetWidth) / 2);
    }
  }

  function showPanel() {
    const option = picker.selectedOptions[0];
    note.textContent = option.value ? option.dataset.note : "";
    focus.hidden = !option.value;
    focus.style.inset = option.value;
    plot.style.removeProperty("--panel-fit");
    view.scrollLeft = 0;
    if (focus.hidden) return;

    // Fit a column to the phone viewport without shrinking a full-width chart.
    const fraction = focus.getBoundingClientRect().width / plot.getBoundingClientRect().width;
    if (fraction < 1) plot.style.setProperty("--panel-fit", `${100 / fraction}%`);
    centerPanel();
  }

  picker.addEventListener("change", showPanel);
  new ResizeObserver(centerPanel).observe(view);
  picker.hidden = false;
  showPanel();
}

copyButton.hidden = false;
copyButton.addEventListener("click", async () => {
  copyStatus.classList.remove("error");
  if (!navigator.clipboard || !navigator.clipboard.writeText) {
    copyStatus.classList.add("error");
    copyStatus.textContent = "Clipboard access is unavailable. Select the citation below or download the .bib file.";
    return;
  }
  try {
    await navigator.clipboard.writeText(citation.textContent.trim() + "\n");
    copyStatus.textContent = "BibTeX copied.";
  } catch {
    copyStatus.classList.add("error");
    copyStatus.textContent = "Copy did not succeed. Select the citation below or download the .bib file.";
  }
});

const demo = document.getElementById("demo");
const { examples, groups } = JSON.parse(document.getElementById("market-data").textContent);
const example = document.getElementById("example");
const quotes = document.getElementById("quotes");
const adjust = document.getElementById("adjust");
const ranges = document.getElementById("ranges");
const split = document.getElementById("split");
const fit = document.getElementById("fit");
const reason = document.getElementById("reason");
const group = document.getElementById("contract-group");
let adjusted = false;

// Sixths of a cent keep the points where two or three bounds meet exact.
const cent = 6;
const dollar = 100 * cent;
const centsText = value => (value / cent).toFixed(value % cent ? 2 : 0);
const price = value => `${centsText(value)}\u00a2`;
const sum = values => values.reduce((a, b) => a + b, 0);

function displayBound(field, value) {
  field.valueAsNumber = value / cent;
  field.previousElementSibling.querySelector("strong").textContent = price(value);
  field.setAttribute("aria-valuetext", `${centsText(value)} cents`);
}

function interval(low, high) {
  return low === high ? price(low) : `${price(low)}\u2013${price(high)}`;
}

function showRanges(quoted, required) {
  document.getElementById("total-label").textContent = adjusted ? "Total after widening" : "Total of selected prices";
  const start = Math.min(quoted[0], required[0]);
  const end = Math.max(quoted[1], required[1]);
  const padding = Math.max(cent, (end - start) / 8);
  const width = end - start + 2 * padding;
  [quoted, required].forEach(([low, high], i) => {
    const row = ranges.children[i];
    row.querySelector("strong").textContent = interval(low, high);
    const bar = row.querySelector(".track span");
    bar.style.left = `${100 * (low - start + padding) / width}%`;
    bar.style.width = `${100 * (high - low) / width}%`;
  });
}

function showSplit(lows, highs) {
  // Home or draw is the complement of away; draw or away is the complement of home.
  if (lows.length === 2) {
    [lows, highs] = [
      [dollar - highs[1], 0, dollar - highs[0]],
      [dollar - lows[1], dollar, dollar - lows[0]],
    ];
  }
  // Share the remaining probability equally, filling the narrowest ranges first.
  const room = lows.map((low, i) => highs[i] - low);
  const order = [0, 1, 2].sort((a, b) => room[a] - room[b]);
  const fractions = ["", "\u2159", "\u2153", "\u00bd", "\u2154", "\u215a"];
  let remaining = dollar - sum(lows);
  const labels = split.querySelectorAll("strong");
  order.forEach((i, index) => {
    const extra = Math.min(room[i], remaining / (3 - index));
    remaining -= extra;
    const value = lows[i] + extra;
    const whole = value >= cent || !value ? Math.floor(value / cent) : "";
    labels[i].textContent = `${whole}${fractions[value % cent]}%`;
  });
}

function checkQuotes(showAdjustment = false, edited = null) {
  adjusted = showAdjustment;
  adjust.textContent = adjusted ? "Show original ranges" : "Find minimum adjustment";
  const rows = [...quotes.children];
  const bids = [];
  const asks = [];
  let omitted = 0;
  for (const row of rows) {
    const [active, bid, ask] = row.querySelectorAll("input");
    bid.disabled = ask.disabled = !active.checked;
    row.querySelector("small").hidden = true;
    // Never use the fractional preview as the starting point for the next calculation.
    for (const field of [bid, ask]) {
      if (field.dataset.original === undefined) continue;
      const next = field === edited ? Math.round(field.valueAsNumber) : field.dataset.original;
      field.step = "1";
      field.value = next;
      delete field.dataset.original;
    }
    if (bid.valueAsNumber > ask.valueAsNumber) {
      if (edited === ask) bid.value = ask.value;
      else ask.value = bid.value;
    }
    if (!adjusted || !active.checked) {
      displayBound(bid, bid.valueAsNumber * cent);
      displayBound(ask, ask.valueAsNumber * cent);
    }
    if (!active.checked) omitted++;
    bids.push(active.checked ? bid.valueAsNumber * cent : 0);
    asks.push(active.checked ? ask.valueAsNumber * cent : dollar);
  }
  ranges.hidden = omitted === rows.length;
  if (ranges.hidden) {
    split.hidden = adjust.disabled = true;
    fit.textContent = "No markets selected";
    fit.classList.remove("conflict");
    reason.textContent = "Turn on a market to test its prices.";
    return;
  }

  const exclusive = example.value === "match";
  const excess = exclusive ? Math.max(0, sum(bids) - dollar) : 0;
  const shortfall = Math.max(0, dollar - sum(asks));
  // If the lowest bid reaches zero, only the other two can absorb the remaining excess.
  const minimum = Math.max(excess / 3, (excess - Math.min(...bids)) / 2, shortfall / rows.length);
  const widening = adjusted ? minimum : 0;
  adjust.disabled = minimum === 0;
  if (adjust.disabled) adjust.textContent = "No adjustment needed";
  split.hidden = minimum > 0 && !adjusted;
  fit.classList.toggle("conflict", split.hidden);
  if (adjusted) {
    fit.textContent = `Widen by ${price(minimum)} per bound`;
    if (shortfall) {
      reason.textContent = `The asks need to rise by ${price(shortfall)} in total. Split that gap equally across ${rows.length} contracts.`;
    } else if (minimum * 3 > excess) {
      reason.textContent = "No bid can fall below zero. The two highest bids must cover the rest of the excess.";
    } else {
      reason.textContent = `The bids exceed $1 by ${price(excess)}. Split that excess equally across the three contracts.`;
    }
  } else if (minimum === 0) {
    fit.textContent = "The prices fit";
    if (rows.length - omitted === 1) {
      fit.textContent = "One market selected";
      reason.textContent = "A single quote fits on its own. Turn on another market to test the two together.";
    } else if (omitted) {
      const lowest = Math.max(0, 2 * dollar - sum(asks));
      reason.textContent = `The two selected markets leave ${interval(lowest, dollar - sum(bids))} for the unchecked result.`;
    } else {
      reason.textContent = exclusive
        ? "One price from each range can add up to exactly $1."
        : "The two prices can cover $1. Anything above $1 counts the draw a second time.";
    }
  } else {
    fit.textContent = excess ? `${price(excess)} too high` : `${price(shortfall)} too low`;
    reason.textContent = excess
      ? `Even the lowest prices total ${price(sum(bids))}. Try lowering a bid.`
      : `Even the highest prices total only ${price(sum(asks))}. Try raising an ask.`;
  }

  const lows = bids.map(bid => Math.max(0, bid - widening));
  const highs = asks.map(ask => Math.min(dollar, ask + widening));
  if (adjusted) {
    rows.forEach((row, i) => {
      const [active, bid, ask] = row.querySelectorAll("input");
      if (!active.checked) return;
      const note = row.querySelector("small");
      note.hidden = false;
      note.textContent = `Original: ${interval(bids[i], asks[i])}`;
      for (const field of [bid, ask]) {
        field.dataset.original = field.value;
        field.step = "any";
      }
      displayBound(bid, lows[i]);
      displayBound(ask, highs[i]);
    });
  }

  const required = omitted ? [0, dollar] : [dollar, exclusive ? dollar : 2 * dollar];
  showRanges([sum(lows), sum(highs) - omitted * dollar], required);
  if (!split.hidden) showSplit(lows, highs);
}

function loadExample() {
  document.getElementById("payoff-rule").textContent = example.value === "match"
    ? "Only one result pays $1. Can you pick a price between each bid and ask so the three add up to 100 cents?"
    : "A draw pays both contracts. A win pays only one. The two prices must total 100 to 200 cents.";
  quotes.replaceChildren();
  for (const [name, low, high] of examples[example.value]) {
    const row = document.getElementById("quote-row").content.cloneNode(true);
    row.querySelector("label span").textContent = name;
    const [bid, ask] = row.querySelectorAll('input[type="range"]');
    bid.setAttribute("aria-label", `${name} bid in cents`);
    ask.setAttribute("aria-label", `${name} ask in cents`);
    bid.value = low;
    ask.value = high;
    quotes.append(row);
  }
  checkQuotes();
}

function showStudy() {
  const [effect, low, high] = groups[group.value];
  const digits = Math.abs(effect) < .001 ? 4 : 3;
  const signed = value => `${value < 0 ? "\u2212" : "+"}${Math.abs(value).toFixed(digits)}\u00a2`;
  document.getElementById("group-effect").textContent = signed(effect);
  document.getElementById("group-interval").textContent = `95% interval: ${signed(low)} to ${signed(high)}`;
}

example.addEventListener("change", loadExample);
document.getElementById("reset-quotes").addEventListener("click", loadExample);
quotes.addEventListener("input", event => checkQuotes(false, event.target));
adjust.addEventListener("click", () => checkQuotes(!adjusted));
group.addEventListener("change", showStudy);
loadExample();
showStudy();
demo.hidden = false;
if (location.hash === "#demo") demo.open = true;
