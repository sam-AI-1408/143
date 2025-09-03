// static/js/quests.js
// Quest system: offline defaults + online hints, random generation,
// daily/weekly/monthly rotation with "regen after all completed" timers,
// localStorage persistence, completion awards XP via backend and updates points.

// ---------- CONFIG ----------
const QUEST_STORAGE_KEY = "samai_quests_v1";
const QUEST_TS_KEY      = "samai_quest_timestamps_v1";             // (not used for regen-after-complete, kept for compatibility)
const COMPLETED_KEY     = "samai_completed_quests_v1";
const ALL_COMPLETED_TS_KEY = "samai_all_completed_timestamps_v1"; // when all quests for a period were completed

// REGEN intervals (user requested 24h / 7d / 28d)
const REGEN = {
  daily:   24 * 60 * 60 * 1000,      // 24 hours
  weekly:  7  * 24 * 60 * 60 * 1000, // 7 days
  monthly: 28 * 24 * 60 * 60 * 1000  // 28 days (user requested)
};

const COUNTS = { daily: 3, weekly: 2, monthly: 1 };
const REWARDS = { daily: 10, weekly: 30, monthly: 100 };

// ---------- OFFLINE DEFAULT POOLS ----------
const DEFAULT_POOLS = {
  daily: [
    { title: "Do 20 pushups", type: "physical" },
    { title: "Read 5 pages of a book", type: "mental" },
    { title: "Save 50 today", type: "financial" },
    { title: "Meditate 10 minutes", type: "mental" },
    { title: "Track today's expenses", type: "financial" },
    { title: "Plank for 60s", type: "physical" },
    { title: "Learn one new word", type: "mental" },
    { title: "Drink 8 glasses of water", type: "physical" },
    { title: "List 3 gratitudes", type: "mental" },
    { title: "Avoid junk food today", type: "physical" }
  ],
  weekly: [
    { title: "Run total 5 km this week", type: "physical" },
    { title: "Read one chapter", type: "mental" },
    { title: "Save X this week", type: "financial" },
    { title: "Handstand practice 10min/day", type: "physical" },
    { title: "No social media for 24hrs", type: "mental" },
    { title: "Make a weekly budget", type: "financial" }
  ],
  monthly: [
    { title: "Save X this month", type: "financial" },
    { title: "Finish one book", type: "mental" },
    { title: "Complete 1000 pushups total", type: "physical" }
  ]
};

// ---------- HELPERS ----------
function nowMs() { return Date.now(); }
function hasOnline() { return navigator.onLine; }
function randSample(arr, n) {
  const copy = arr.slice();
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy.slice(0, n);
}

// lightweight "online suggestion" (no API keys) - returns search URLs
async function fetchOnlineSuggestions(query, count) {
  try {
    const youtubeSearch = `https://www.youtube.com/results?search_query=${encodeURIComponent(query)}`;
    const arr = [];
    for (let i = 0; i < count; i++) {
      arr.push({ title: `Watch: ${query}`, resource: youtubeSearch });
    }
    return arr;
  } catch (err) {
    console.warn("online suggestions failed:", err);
    return null;
  }
}

// ---------- STORAGE ----------
function loadState() {
  const quests = JSON.parse(localStorage.getItem(QUEST_STORAGE_KEY) || '{}');
  const ts = JSON.parse(localStorage.getItem(QUEST_TS_KEY) || '{}');
  const completed = JSON.parse(localStorage.getItem(COMPLETED_KEY) || '{}');
  const allCompletedTs = JSON.parse(localStorage.getItem(ALL_COMPLETED_TS_KEY) || '{}');
  return { quests, ts, completed, allCompletedTs };
}
function saveState(quests, ts, completed, allCompletedTs) {
  localStorage.setItem(QUEST_STORAGE_KEY, JSON.stringify(quests));
  localStorage.setItem(QUEST_TS_KEY, JSON.stringify(ts));
  localStorage.setItem(COMPLETED_KEY, JSON.stringify(completed));
  localStorage.setItem(ALL_COMPLETED_TS_KEY, JSON.stringify(allCompletedTs));
}

// ---------- GENERATION ----------
async function generateQuestsFor(period, count) {
  const pool = DEFAULT_POOLS[period] || [];
  const chosen = randSample(pool, Math.min(count, pool.length));
  // Attempt online suggestions for resources if online
  if (hasOnline()) {
    // pick a reasonable query based on dominant type or period
    const q = (period === 'daily') ? 'quick workout' :
              (period === 'weekly') ? 'weekly habit training' : 'monthly challenge tutorial';
    const suggestions = await fetchOnlineSuggestions(q, count);
    if (suggestions && suggestions.length > 0) {
      return chosen.map((c, i) => ({
        title: `${c.title} — ${suggestions[i] ? suggestions[i].title : ''}`,
        type: c.type,
        resource: suggestions[i] ? suggestions[i].resource : undefined
      }));
    }
  }
  return chosen;
}

// ---------- ENSURE / ROTATION ----------
// Key logic changed here: we only regenerate after the user has completed ALL quests for a period
// and the corresponding REGEN interval has passed. If initial state has no quests and no "all completed"
// timestamp, we generate immediately.
async function ensureQuests() {
  const { quests, ts, completed, allCompletedTs } = loadState();
  const now = nowMs();
  const outQuests = { daily: [], weekly: [], monthly: [] };
  const outTs = { ...ts };
  const outCompleted = { ...completed };
  const outAllCompletedTs = { ...allCompletedTs };

  for (const period of ['daily', 'weekly', 'monthly']) {
    const need = COUNTS[period];
    const curList = (quests[period] && Array.isArray(quests[period])) ? quests[period] : [];

    // Remove any items that are in the completed history (defensive)
    const compSet = new Set((outCompleted[period] || []).map(x => x.title));
    let filtered = curList.filter(q => !compSet.has(q.title));

    if (!filtered || filtered.length === 0) {
      // No active quests currently for this period.
      const completedTs = outAllCompletedTs[period] || null;
      if (!completedTs) {
        // First-time or never completed all: generate immediately (initial fill)
        filtered = await generateQuestsFor(period, need);
        outAllCompletedTs[period] = null; // clear
        outTs[period] = now;
      } else {
        // The user completed all earlier; check regen delay
        const elapsed = now - completedTs;
        if (elapsed >= REGEN[period]) {
          // time has passed -> generate new ones
          filtered = await generateQuestsFor(period, need);
          outAllCompletedTs[period] = null; // reset completion timer
          outTs[period] = now;
        } else {
          // still waiting for timer; keep filtered empty (user will see a message)
          filtered = [];
        }
      }
    }

    outQuests[period] = filtered;
  }

  saveState(outQuests, outTs, outCompleted, outAllCompletedTs);
  return { quests: outQuests, ts: outTs, completed: outCompleted, allCompletedTs: outAllCompletedTs };
}

// ---------- RENDER ----------
function renderTabButtons() {
  const buttons = document.querySelectorAll('.quest-tabs button');
  buttons.forEach(btn => {
    btn.addEventListener('click', (e) => {
      buttons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderQuests(btn.dataset.type);
    });
  });
}

function formatRemaining(ms) {
  if (ms <= 0) return '0s';
  const sec = Math.floor(ms / 1000);
  const h = Math.floor(sec / 3600);
  const m = Math.floor((sec % 3600) / 60);
  const s = sec % 60;
  if (h > 0) return `${h}h ${m}m`;
  if (m > 0) return `${m}m ${s}s`;
  return `${s}s`;
}

async function renderQuests(period) {
  const board = document.getElementById('questsBoard');
  if (!board) return console.error("No #questsBoard found in DOM");
  board.innerHTML = '';

  const state = await ensureQuests();
  const periodQuests = state.quests[period] || [];
  const allCompletedTs = state.allCompletedTs || {};
  const completedTs = allCompletedTs[period] || null;

  if (!periodQuests || periodQuests.length === 0) {
    // Show informative empty state with countdown if waiting for regen
    const empty = document.createElement('div');
    empty.className = 'quest-card';
    if (completedTs) {
      const remaining = REGEN[period] - (nowMs() - completedTs);
      empty.innerHTML = `<h3>No ${period} quests right now</h3>
                         <p>You've completed all ${period} quests. New ${period} quests will appear in <strong>${formatRemaining(remaining)}</strong>.</p>`;
    } else {
      empty.innerHTML = `<h3>No ${period} quests</h3><p>New ${period} quests will be created soon.</p>`;
    }
    board.appendChild(empty);
    return;
  }

  periodQuests.forEach((q, idx) => {
    const card = document.createElement('div');
    card.className = 'quest-card';
    const resourceBtn = q.resource ? `<a href="${q.resource}" target="_blank" class="small" style="color:var(--muted);text-decoration:underline;">Resource</a>` : '';
    card.innerHTML = `
      <h3>${escapeHtml(q.title)}</h3>
      <p style="margin:6px 0 4px;"><em>${q.type}</em> ${resourceBtn}</p>
      <div class="quest-controls">
        <button class="complete-btn">✅ Complete (+${REWARDS[period]} XP)</button>
      </div>
    `;
    const btn = card.querySelector('.complete-btn');
    btn.addEventListener('click', () => completeQuest(period, idx, q, card, btn));
    board.appendChild(card);
  });
}

// ---------- COMPLETE QUEST ----------
async function completeQuest(period, idx, questObj, cardEl, btnEl) {
  try {
    btnEl.disabled = true;

    // load state
    const { quests, ts, completed, allCompletedTs } = loadState();
    completed[period] = completed[period] || [];

    // mark completed in history
    completed[period].push({ title: questObj.title, at: nowMs() });

    // remove quest in the stored list (defensive)
    if (!quests[period]) quests[period] = [];
    quests[period] = quests[period].filter(q => q.title !== questObj.title);

    // if after removal there are no more quests for this period => start the "all completed" timer
    if (!quests[period] || quests[period].length === 0) {
      allCompletedTs[period] = nowMs();
    }

    // persist locally
    saveState(quests, ts, completed, allCompletedTs);

    // award server points
    const reward = REWARDS[period] || 0;
    try {
      const resp = await fetch('/complete_quest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: questObj.title, points: reward, type: period })
      });
      const json = await resp.json();
      if (resp.ok && json.success) {
        updatePointsBadge(json.points);
      } else {
        console.warn("Server didn't accept quest completion:", json);
        // fallback: try to fetch points
        const p = await fetchPointsFromServer();
        if (p != null) updatePointsBadge(p);
      }
    } catch (err) {
      console.error("Failed to notify server:", err);
      const p = await fetchPointsFromServer();
      if (p != null) updatePointsBadge(p);
    }

    // UI: mark completed
    btnEl.textContent = '✔ Completed';
    cardEl.style.opacity = '0.6';
    btnEl.disabled = true;

    // re-render after a short delay (so removal is obvious)
    setTimeout(() => renderQuests(period), 300);
  } catch (e) {
    console.error(e);
    alert("Could not complete quest (see console).");
    btnEl.disabled = false;
  }
}

// ---------- POINTS / SERVER helpers ----------
function updatePointsBadge(pointsNum) {
  const el = document.getElementById('points');
  if (el) el.textContent = pointsNum;
}

async function fetchPointsFromServer() {
  try {
    const r = await fetch('/get_user_points');
    const j = await r.json();
    if (r.ok && typeof j.points !== 'undefined') return j.points;
    return null;
  } catch (e) {
    console.warn("Could not load points from server:", e);
    return null;
  }
}

// ---------- INIT ----------
async function initQuests() {
  renderTabButtons();

  const activeBtn = document.querySelector('.quest-tabs button.active') || document.querySelector('.quest-tabs button');
  const initial = (activeBtn && activeBtn.dataset.type) || 'daily';

  await ensureQuests();
  await renderQuests(initial);

  const p = await fetchPointsFromServer();
  if (p != null) updatePointsBadge(p);

  // periodic background sync to refresh quests state (keeps timers in localStorage correct)
  setInterval(async () => { await ensureQuests(); }, 60 * 60 * 1000);
}

window.addEventListener('load', initQuests);

// ---------- small helpers ----------
function escapeHtml(unsafe = '') {
  return String(unsafe)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}
