/* ============================================================
   NutriAI — app.js
   Multi-step wizard logic, API communication, and dynamic
   results rendering.
   ============================================================ */

const API_URL = window.location.origin;

/* ============================================================
   App State
   ============================================================ */

const state = {
  currentStep: 1,
  gender:      'Male',
  activity:    'Moderate',
  goal:        'Balanced Diet',
  foodPref:    'Vegetarian',
  results:     null,
};

/* ============================================================
   Step Navigation
   ============================================================ */

function goStep(n) {
  const current = document.getElementById(`step-${state.currentStep}`);
  const next    = document.getElementById(`step-${n}`);
  if (!next) return;

  current.classList.remove('active');
  next.classList.add('active');

  state.currentStep = n;
  updateDots(n);
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function updateDots(n) {
  for (let i = 1; i <= 3; i++) {
    const dot  = document.getElementById(`dot-${i}`);
    const line = document.getElementById(`line-${i}`);

    dot.classList.remove('active', 'done');
    if (i < n)  dot.classList.add('done');
    if (i === n) dot.classList.add('active');

    if (line) {
      line.classList.toggle('done', i < n);
    }
  }
}

/* ============================================================
   Step 1 → Step 2 validation
   ============================================================ */

function goStep2() {
  const name = document.getElementById('name').value.trim();
  if (!name) {
    showToast('Please enter your name to continue.', 'error');
    document.getElementById('name').focus();
    return;
  }
  goStep(2);
}

/* ============================================================
   Gender selection
   ============================================================ */

function selectGender(g) {
  state.gender = g;
  document.getElementById('btn-male').classList.toggle('active',   g === 'Male');
  document.getElementById('btn-female').classList.toggle('active', g === 'Female');

  // Switch background tint
  const canvas = document.querySelector('.bg-canvas');
  canvas.classList.remove('tint-male', 'tint-female');
  canvas.classList.add(g === 'Male' ? 'tint-male' : 'tint-female');
}

/* ============================================================
   Activity selection
   ============================================================ */

function selectActivity(val, el) {
  state.activity = val;
  document.querySelectorAll('#activity-grid .choice-card').forEach(c => {
    c.classList.remove('active', 'active-purple', 'active-green');
  });
  el.classList.add('active');
}

/* ============================================================
   Goal selection
   ============================================================ */

function selectGoal(val, el) {
  state.goal = val;
  document.querySelectorAll('#goal-grid .choice-card').forEach(c => {
    c.classList.remove('active', 'active-purple', 'active-green');
  });
  el.classList.add('active');
}

/* ============================================================
   Food Preference toggle
   ============================================================ */

function selectPref(pref) {
  state.foodPref = pref;

  const btnVeg    = document.getElementById('btn-veg');
  const btnNonVeg = document.getElementById('btn-nonveg');
  const extras    = document.getElementById('nonveg-extras');

  btnVeg.className    = 'pref-btn';
  btnNonVeg.className = 'pref-btn';

  if (pref === 'Vegetarian') {
    btnVeg.classList.add('active-veg');
    extras.classList.remove('show');
  } else {
    btnNonVeg.classList.add('active-nonveg');
    extras.classList.add('show');
  }
}

/* ============================================================
   Checkbox items
   ============================================================ */

function toggleCheckbox(label) {
  const cb = label.querySelector('input[type="checkbox"]');
  if (!cb) return;
  cb.checked = !cb.checked;
  label.classList.toggle('checked', cb.checked);
}

function getCheckedValues(gridId) {
  const grid = document.getElementById(gridId);
  if (!grid) return [];
  const items = grid.querySelectorAll('input[type="checkbox"]:checked');
  const vals  = [];
  items.forEach(cb => {
    cb.value.split(' ').forEach(v => v && vals.push(v));
  });
  return [...new Set(vals)];
}

/* ============================================================
   Collect Form Data
   ============================================================ */

function collectFormData() {
  return {
    name:              document.getElementById('name').value.trim(),
    age:               parseInt(document.getElementById('age').value),
    gender:            state.gender,
    height:            parseFloat(document.getElementById('height').value),
    weight:            parseFloat(document.getElementById('weight').value),
    activity:          state.activity,
    goal:              state.goal,
    food_preference:   state.foodPref,
    meat_preference:   getCheckedValues('meat-grid'),
    cuisine_preference:document.getElementById('cuisine')?.value || '',
    health_conditions: getCheckedValues('condition-grid'),
  };
}

/* ============================================================
   Generate Recommendations (API Call)
   ============================================================ */

async function generateRecommendations() {
  const spinner = document.getElementById('btn-spinner');
  const btnText = document.getElementById('btn-text');

  spinner.style.display = 'block';
  btnText.textContent   = 'Analysing...';

  goStep(3);

  const loadingScreen  = document.getElementById('loading-screen');
  const resultsContent = document.getElementById('results-content');
  loadingScreen.style.display  = 'block';
  resultsContent.style.display = 'none';

  // Animate loading steps
  animateLoadingSteps();

  const formData = collectFormData();

  try {
    // Test backend connectivity first
    let healthCheck;
    try {
      healthCheck = await fetch(`${API_URL}/api/health`, { mode: 'cors' });
    } catch {
      throw new Error(
        'Cannot connect to the backend.\n\n' +
        'Please make sure the Flask server is running:\n' +
        '  ▶ Double-click start.bat\n  or run: python backend/app.py'
      );
    }

    if (!healthCheck.ok) throw new Error('Backend returned an error.');

    const response = await fetch(`${API_URL}/api/recommend`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      mode:    'cors',
      body:    JSON.stringify(formData),
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || `Server error: ${response.status}`);
    }

    const data = await response.json();
    state.results = data;

    loadingScreen.style.display  = 'none';
    resultsContent.style.display = 'block';

    renderResults(data);
    showToast('Your personalised diet plan is ready! 🎉', 'success');

  } catch (err) {
    loadingScreen.style.display  = 'none';
    goStep(2);
    showToast(err.message, 'error', 8000);
    console.error(err);
  } finally {
    spinner.style.display = 'none';
    btnText.textContent   = '🔮 Generate My Plan';
  }
}

/* ============================================================
   Animate Loading Steps
   ============================================================ */

function animateLoadingSteps() {
  const steps = ['ls-1','ls-2','ls-3','ls-4','ls-5'];
  let idx = 0;

  const tick = () => {
    if (idx > 0) {
      const prev = document.getElementById(steps[idx - 1]);
      if (prev) { prev.classList.remove('active'); prev.classList.add('done'); }
    }
    if (idx < steps.length) {
      const cur = document.getElementById(steps[idx]);
      if (cur) cur.classList.add('active');
      idx++;
      setTimeout(tick, 700);
    }
  };

  // Reset first
  steps.forEach(id => {
    const el = document.getElementById(id);
    if (el) { el.classList.remove('active','done'); }
  });

  setTimeout(tick, 300);
}

/* ============================================================
   Render Results
   ============================================================ */

function renderResults(data) {
  const health = data.health;
  const user   = data.user;

  // Greeting
  document.getElementById('result-name').textContent = user.name;

  // Animate metric counters
  animateCounter('m-bmi',   health.bmi,           1);
  animateCounter('m-bmr',   health.bmr,           0);
  animateCounter('m-cal',   health.daily_calories, 0);
  animateCounter('m-water', health.water_intake,   1);

  // BMI badge
  const badge = document.getElementById('m-bmi-badge');
  badge.textContent = health.bmi_status;
  badge.className   = 'bmi-badge bmi-' + health.bmi_status.toLowerCase().replace(/ /g, '-');

  // Exercise
  document.getElementById('exercise-text').textContent = health.exercise;

  // Macros
  document.getElementById('m-protein').textContent = health.macros?.protein_g ?? '—';
  document.getElementById('m-carbs').textContent   = health.macros?.carbs_g   ?? '—';
  document.getElementById('m-fat').textContent     = health.macros?.fat_g     ?? '—';

  // Decision Tree note
  if (health.dt_predicted_diet) {
    document.getElementById('dt-predicted').textContent = health.dt_predicted_diet;
    document.getElementById('dt-note').style.display    = 'block';
  }

  // Recipes
  renderRecipeList('knn-recipes',   data.knn_recipes,   'KNN');
  renderRecipeList('dt-recipes',    data.dt_recipes,    'Decision Tree');
  renderRecipeList('tfidf-recipes', data.tfidf_recipes, 'TF-IDF');

  // All combined (deduplicated by name)
  const combined = deduplicateByName([
    ...data.knn_recipes,
    ...data.dt_recipes,
    ...data.tfidf_recipes,
  ]);
  renderRecipeList('all-recipes', combined, 'Combined');
}

/* ============================================================
   Animate Counter
   ============================================================ */

function animateCounter(id, target, decimals = 0) {
  const el  = document.getElementById(id);
  if (!el) return;
  const start    = 0;
  const duration = 1200;
  const startTs  = performance.now();

  const tick = (ts) => {
    const progress = Math.min((ts - startTs) / duration, 1);
    const eased    = 1 - Math.pow(1 - progress, 3); // ease-out cubic
    const current  = start + (target - start) * eased;
    el.textContent = current.toFixed(decimals);
    if (progress < 1) requestAnimationFrame(tick);
  };

  requestAnimationFrame(tick);
}

/* ============================================================
   Algorithm Tab Switching
   ============================================================ */

function switchTab(name, btn) {
  // Deactivate all tabs + panels
  document.querySelectorAll('.algo-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

  btn.classList.add('active');
  document.getElementById(`panel-${name}`).classList.add('active');
}

/* ============================================================
   Render Recipe List
   ============================================================ */

function renderRecipeList(containerId, recipes, algoName) {
  const container = document.getElementById(containerId);
  if (!container) return;

  if (!recipes || recipes.length === 0) {
    container.innerHTML = `
      <div style="text-align:center;padding:40px;color:var(--text-muted);">
        No recipes found for these settings. Try adjusting your preferences.
      </div>`;
    return;
  }

  container.innerHTML = '';
  recipes.forEach((recipe, i) => {
    container.appendChild(buildRecipeCard(recipe, i + 1, algoName));
  });
}

/* ============================================================
   Build Recipe Card Element
   ============================================================ */

function buildRecipeCard(recipe, index, algoName) {
  const card = document.createElement('div');
  card.className = 'recipe-card';
  card.style.animationDelay = `${index * 0.08}s`;

  const isVeg = recipe.food_preference === 'Vegetarian';

  // Calc bar widths
  const pctP = Math.min((recipe.protein / 50)  * 100, 100).toFixed(0);
  const pctC = Math.min((recipe.carbs   / 80)  * 100, 100).toFixed(0);
  const pctF = Math.min((recipe.fat     / 40)  * 100, 100).toFixed(0);
  const pctFi= Math.min((recipe.fiber   / 20)  * 100, 100).toFixed(0);

  // Algorithm badge colour
  const algoBadge = {
    'KNN':           'badge-cyan',
    'Decision Tree': 'badge-purple',
    'TF-IDF':        'badge-blue',
    'Combined':      'badge-pink',
  }[algoName] || 'badge-cyan';

  // Diet type badge colour
  const dietBadge = {
    'Weight Loss':  'badge-cyan',
    'Weight Gain':  'badge-orange',
    'Balanced Diet':'badge-green',
  }[recipe.diet_type] || 'badge-cyan';

  const uid = `r-${algoName.replace(/\s/g,'')}-${index}`;

  card.innerHTML = `
    <div class="recipe-header">
      <div class="recipe-number">${index}</div>

      <div class="recipe-info">
        <div class="recipe-name">${escHtml(recipe.name)}</div>
        <div class="recipe-badges">
          <span class="badge ${isVeg ? 'badge-green' : 'badge-orange'}">
            ${isVeg ? '🌿 Veg' : '🍗 Non-Veg'}
          </span>
          <span class="badge ${dietBadge}">${escHtml(recipe.diet_type)}</span>
          <span class="badge ${algoBadge}">${algoName}</span>
          ${recipe.score ? `<span class="badge badge-blue">Score: ${(recipe.score * 100).toFixed(0)}%</span>` : ''}
        </div>
      </div>

      <div class="recipe-cal">
        <span class="cal-number">${recipe.calories}</span>
        <span class="cal-unit">kcal</span>
      </div>
    </div>

    <div class="recipe-nutrition">
      <div class="nut-bar">
        <span class="nut-label">Protein</span>
        <div class="bar-track">
          <div class="bar-fill bar-protein" style="width:${pctP}%"></div>
        </div>
        <span class="nut-value">${recipe.protein}g</span>
      </div>
      <div class="nut-bar">
        <span class="nut-label">Carbs</span>
        <div class="bar-track">
          <div class="bar-fill bar-carbs" style="width:${pctC}%"></div>
        </div>
        <span class="nut-value">${recipe.carbs}g</span>
      </div>
      <div class="nut-bar">
        <span class="nut-label">Fat</span>
        <div class="bar-track">
          <div class="bar-fill bar-fat" style="width:${pctF}%"></div>
        </div>
        <span class="nut-value">${recipe.fat}g</span>
      </div>
      <div class="nut-bar">
        <span class="nut-label">Fiber</span>
        <div class="bar-track">
          <div class="bar-fill bar-fiber" style="width:${pctFi}%"></div>
        </div>
        <span class="nut-value">${recipe.fiber}g</span>
      </div>
    </div>

    <div class="recipe-actions">
      <button class="expand-btn" onclick="toggleExpand(this, '${uid}-ing')">
        <span>🧅 Ingredients</span>
        <span class="expand-icon">▼</span>
      </button>
      <div class="expand-content" id="${uid}-ing">
        <p class="ingredients-text">${formatIngredients(recipe.ingredients)}</p>
      </div>

      <button class="expand-btn" onclick="toggleExpand(this, '${uid}-ins')">
        <span>📋 Instructions</span>
        <span class="expand-icon">▼</span>
      </button>
      <div class="expand-content" id="${uid}-ins">
        <p class="instructions-text">${formatInstructions(recipe.instructions)}</p>
      </div>
    </div>
  `;

  return card;
}

/* ============================================================
   Toggle Expand/Collapse
   ============================================================ */

function toggleExpand(btn, targetId) {
  const content = document.getElementById(targetId);
  if (!content) return;

  const isOpen = content.classList.toggle('open');
  btn.classList.toggle('open', isOpen);
}

/* ============================================================
   Format Helpers
   ============================================================ */

function formatIngredients(raw) {
  if (!raw) return 'Not available';
  // Remove R-style c("...","...") wrapper
  let text = raw.replace(/^c\(/, '').replace(/\)$/, '');
  // Split by comma+quote boundaries
  const parts = text.match(/"([^"]+)"/g);
  if (parts && parts.length > 1) {
    return parts.map((p, i) => `${i + 1}. ${p.replace(/"/g, '').trim()}`).join('\n');
  }
  return text.replace(/"/g, '').trim();
}

function formatInstructions(raw) {
  if (!raw) return 'Not available';
  // Remove R-style wrapper
  let text = raw.replace(/^c\(/, '').replace(/\)$/, '');
  const parts = text.match(/"([^"]+)"/g);
  if (parts && parts.length > 1) {
    return parts.map((p, i) => `Step ${i + 1}: ${p.replace(/"/g, '').trim()}`).join('\n\n');
  }
  return text.replace(/"/g, '').trim();
}

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ============================================================
   Deduplication
   ============================================================ */

function deduplicateByName(arr) {
  const seen = new Set();
  return arr.filter(r => {
    if (seen.has(r.name)) return false;
    seen.add(r.name);
    return true;
  });
}

/* ============================================================
   Toast Notifications
   ============================================================ */

let toastTimer = null;

function showToast(msg, type = 'error', duration = 5000) {
  const toast = document.getElementById('toast');
  toast.innerHTML = (type === 'error' ? '⚠️ ' : '✅ ') + msg.replace(/\n/g, '<br>');
  toast.className = `toast show ${type === 'success' ? 'success' : ''}`;

  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.classList.remove('show'); }, duration);
}

/* ============================================================
   Download Diet Report
   ============================================================ */

function downloadReport() {
  if (!state.results) {
    showToast("No diet recommendations available to download.", "error");
    return;
  }
  const r = state.results;
  const user = r.user;
  const health = r.health;

  let text = `============================================================\n`;
  text += `              NUTRIAI DIET RECOMMENDATION REPORT\n`;
  text += `============================================================\n\n`;
  text += `USER PROFILE:\n`;
  text += `  Name:             ${user.name}\n`;
  text += `  Age:              ${user.age} years\n`;
  text += `  Gender:           ${user.gender}\n`;
  text += `  Height:           ${user.height} cm\n`;
  text += `  Weight:           ${user.weight} kg\n`;
  text += `  Activity Level:   ${user.activity}\n`;
  text += `  Target Goal:      ${user.goal}\n`;
  text += `  Diet Preference:  ${user.food_preference}\n\n`;

  text += `HEALTH REPORT METRICS:\n`;
  text += `  BMI Index:        ${health.bmi} (${health.bmi_status})\n`;
  text += `  Ideal Weight:     ${health.ideal_weight} kg\n`;
  text += `  BMR:              ${health.bmr} kcal/day\n`;
  text += `  Daily Calories:   ${health.daily_calories} kcal/day (TDEE)\n`;
  text += `  Water Intake:     ${health.water_intake} Litres/day\n\n`;

  text += `DAILY MACRONUTRIENT TARGETS:\n`;
  text += `  Protein:          ${health.macros.protein_g} g\n`;
  text += `  Carbohydrates:    ${health.macros.carbs_g} g\n`;
  text += `  Fat:              ${health.macros.fat_g} g\n\n`;

  text += `EXERCISE ROUTINE RECOMMENDATION:\n`;
  text += `  ${health.exercise}\n\n`;

  text += `============================================================\n`;
  text += `                  TOP RECOMMENDED RECIPES\n`;
  text += `============================================================\n\n`;

  const addRecipes = (list, algoName) => {
    text += `[${algoName.toUpperCase()} ALGORITHM RECOMMENDATIONS]\n`;
    text += `------------------------------------------------------------\n`;
    list.forEach((rec, idx) => {
      text += `${idx + 1}. ${rec.name}\n`;
      text += `   Calories:   ${rec.calories} kcal\n`;
      text += `   Macros:     Protein: ${rec.protein}g | Carbs: ${rec.carbs}g | Fat: ${rec.fat}g | Fiber: ${rec.fiber}g\n`;
      text += `   Type:       ${rec.food_preference} | ${rec.diet_type}\n`;
      text += `   Ingredients:\n`;
      let ing = rec.ingredients.replace(/^c\(/, '').replace(/\)$/, '');
      const parts = ing.match(/"([^"]+)"/g);
      if (parts && parts.length > 1) {
        parts.forEach((p) => {
          text += `     - ${p.replace(/"/g, '').trim()}\n`;
        });
      } else {
        text += `     ${ing.replace(/"/g, '').trim()}\n`;
      }
      text += `   Instructions:\n`;
      let inst = rec.instructions.replace(/^c\(/, '').replace(/\)$/, '');
      const instParts = inst.match(/"([^"]+)"/g);
      if (instParts && instParts.length > 1) {
        instParts.forEach((p, i) => {
          text += `     Step ${i + 1}: ${p.replace(/"/g, '').trim()}\n`;
        });
      } else {
        text += `     ${inst.replace(/"/g, '').trim()}\n`;
      }
      text += `\n`;
    });
    text += `\n`;
  };

  addRecipes(r.knn_recipes, "KNN Matcher");
  addRecipes(r.dt_recipes, "Decision Tree Classifier");
  addRecipes(r.tfidf_recipes, "TF-IDF Vector Space");

  // Create blob and download
  const blob = new Blob([text], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `${user.name.replace(/\s+/g, '_')}_Diet_Report.txt`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

/* ============================================================
   Reset / Start Over
   ============================================================ */

function resetAll() {
  // Reset form
  document.getElementById('name').value    = '';
  document.getElementById('age').value     = 25;
  document.getElementById('height').value  = 170;
  document.getElementById('weight').value  = 70;
  document.getElementById('age-display').textContent    = '25';
  document.getElementById('height-display').textContent = '170';
  document.getElementById('weight-display').textContent = '70';

  // Reset selectors
  selectGender('Male');
  selectPref('Vegetarian');

  // Reset activity & goal cards
  document.querySelectorAll('#activity-grid .choice-card').forEach(c => c.classList.remove('active'));
  document.querySelectorAll('#goal-grid .choice-card').forEach(c => c.classList.remove('active'));
  document.querySelectorAll('#activity-grid .choice-card')[1]?.classList.add('active'); // Moderate
  document.querySelectorAll('#goal-grid .choice-card')[1]?.classList.add('active');     // Balanced

  state.activity = 'Moderate';
  state.goal     = 'Balanced Diet';

  // Reset checkboxes
  document.querySelectorAll('.checkbox-item').forEach(item => {
    const cb = item.querySelector('input[type="checkbox"]');
    if (cb) cb.checked = false;
    item.classList.remove('checked');
  });

  // Reset tabs
  document.querySelectorAll('.algo-tab').forEach((t,i) => t.classList.toggle('active', i === 0));
  document.querySelectorAll('.tab-panel').forEach((p,i) => p.classList.toggle('active', i === 0));

  // Go to step 1
  goStep(1);
}

/* ============================================================
   Init
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  // Mark Moderate (index 1) as active on load
  const actCards = document.querySelectorAll('#activity-grid .choice-card');
  actCards.forEach((c,i) => c.classList.toggle('active', i === 1));

  // Mark Balanced Diet (index 1) as active on load
  const goalCards = document.querySelectorAll('#goal-grid .choice-card');
  goalCards.forEach((c,i) => c.classList.toggle('active', i === 1));

  // Pre-check connectivity silently
  fetch(`${API_URL}/api/health`)
    .then(r => r.json())
    .then(() => console.log('✓ Backend connected'))
    .catch(() => console.warn('⚠ Backend not reachable — please start Flask server'));
});
