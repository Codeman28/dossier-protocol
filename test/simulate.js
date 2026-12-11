// Runs test personas through the real Dossier engine (SAGE v2) taken from src/template.html.
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'src', 'template.html'), 'utf8');
const engine = src.match(/const CATS = \[[\s\S]*?return \{ plan, moment, ladder \};\s*\}\)\(\);/)[0];
const prodSrc = src.match(/const PRODUCTS = (\[[\s\S]*?\]);/)[1];
const { CATS, SAGE, PRODUCTS } = new Function(engine + `\nreturn { CATS, SAGE, PRODUCTS: ${prodSrc} };`)();
const addM = (m, k) => { const d = new Date(+m.slice(0, 4), +m.slice(5) - 1 + k, 1); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`; };
const daysIn = m => new Date(+m.slice(0, 4), +m.slice(5), 0).getDate();
const prod = id => PRODUCTS.find(p => p.id === id);
const FLEX = CATS.filter(c => c.flex).map(c => c.id);
const M = ['2026-12', '2027-01'], END = '2027-02';

const base = { fixed: { rent: 0, power: 0, phone: 0 }, events: [], eventAmt: 0, habits: [], bufferExtra: 0, bufferYes: true };
const personas = JSON.parse(fs.readFileSync(path.join(__dirname, 'personas.json'), 'utf8'));

const out = { products: PRODUCTS, cats: CATS.filter(c => !c.skip && c.id !== 'su_kien' && c.id !== 'co_dinh').map(c => ({ id: c.id, name: c.name, flex: c.flex })), personas: [] };
for (const P of personas) {
  let buffer = P.startBuffer || 0; const goals = P.goals.map(g => ({ ...g, saved: 0 })); const months = []; const deposits = [];
  P.months.forEach((mi, k) => {
    const m = M[k], ans = { ...base, ...mi.ans, fixed: { ...base.fixed, ...mi.ans.fixed } };
    const p = SAGE.plan(ans, goals.map(g => ({ ...g })), mi.level, buffer, PRODUCTS);
    const accepted = mi.decision === 'accept' && p.surplus > 0;
    const row = { month: m, ans, level: mi.level, decision: mi.decision, reason: mi.reason || '', bufferBefore: buffer,
      budgets: p.budgets, spend: p.spend, surplusRaw: p.surplusRaw, surplus: p.surplus, flexBudget: p.flexBudget, essMonth: p.essMonth,
      suggest: p.suggest, toBuffer: p.toBuffer, dailyFlex: Math.floor(p.flexBudget / daysIn(m) / 1000) * 1000,
      goals: p.goals.map(g => ({ id: g.id, name: g.name, monthly: g.monthly, productId: g.productId, monthsToGoal: g.monthsToGoal })),
      accepted, moved: accepted ? p.surplus : 0, flexActual: Math.round(p.flexBudget * (mi.flexActualPct ?? 1) / 1000) * 1000, withdraw: mi.withdraw || 0, withdrawWhy: mi.withdrawWhy || '' };
    if (accepted) {
      buffer += p.toBuffer; if (p.toBuffer) deposits.push({ month: m, payday: ans.payday, target: 'Quỹ bất ngờ', productId: 't1', amount: p.toBuffer });
      for (const g of p.goals) if (g.monthly > 0) { goals.find(x => x.id === g.id).saved += g.monthly; deposits.push({ month: m, payday: ans.payday, target: g.name, gid: g.id, productId: g.productId, amount: g.monthly }); }
    }
    if (row.withdraw) { const w = Math.min(row.withdraw, buffer); buffer -= w; row.withdraw = w; }
    row.bufferAfter = buffer; row.goalsAfter = goals.map(g => ({ id: g.id, saved: g.saved }));
    months.push(row);
  });
  // projection if the user keeps month 2's plan from month 3 on
  const last = P.months.at(-1), lastAns = { ...base, ...last.ans, fixed: { ...base.fixed, ...last.ans.fixed } };
  const p3 = SAGE.plan(lastAns, goals.map(g => ({ ...g })), last.level, buffer, PRODUCTS);
  const proj = goals.map(g => { const q = p3.goals.find(x => x.id === g.id); const reach = g.saved >= g.amount ? 'Đã đủ' : q.monthsToGoal > 0 ? addM(END, q.monthsToGoal - 1) : null;
    return { id: g.id, name: g.name, amount: g.amount, months: g.months, saved: g.saved, nextMonthly: q.monthly, nextProduct: q.productId, reach, deadline: addM(M[0], g.months - 1) }; });
  // interest per deposit (same rule as the engine: full rate only if held to the end of the term, else the early rate)
  for (const d of deposits) { const pr = prod(d.productId), held = M.length - M.indexOf(d.month);
    d.term = pr.months; d.rate = pr.rate; d.maturity = pr.months ? addM(d.month, pr.months) : null;
    d.interestAtMaturity = Math.round(d.amount * pr.rate * (pr.months || 12) / 12);
    d.heldMonths = held; d.interestIfCashedEnd = Math.round(pr.months === 0 ? d.amount * pr.rate * held / 12 : held >= pr.months ? d.amount * (pr.rate * pr.months / 12 + pr.earlyRate * (held - pr.months) / 12) : d.amount * pr.earlyRate * held / 12); }
  out.personas.push({ ...P, months, deposits, proj, bufferEnd: buffer });
}
fs.writeFileSync(path.join(__dirname, 'results.json'), JSON.stringify(out, null, 1));
for (const p of out.personas) console.log(p.name.padEnd(28), p.months.map(r => `${r.month} dư ${r.surplus} gửi ${r.moved}`).join(' | '), '| quỹ', p.bufferEnd, '|', p.proj.map(g => `${g.name} ${g.saved}/${g.amount} đủ ${g.reach} hạn ${g.deadline}`).join('; '));
