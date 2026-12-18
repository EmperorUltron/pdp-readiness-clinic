// Weighted readiness scoring for PP 33/2026 (Indonesian personal data protection regulation).
// Pure functions, no DOM: the same module runs in the browser demo and in Node tests.
// Answers are "ya" (yes), "tidak" (no) or "tidaktahu" (don't know). Only "ya" earns points:
// "don't know" counts as not ready, because an undocumented control cannot be proven to a regulator.

export const AREAS = [
  { name: "Lawful basis & consent", qs: [
    { t: "A lawful basis is defined for every type of patient data.", fix: "Map each patient data type to a lawful basis; separate medical-care data from marketing data.", w: 3 },
    { t: "Registration forms carry a privacy notice (what, why, how long, patient rights).", fix: "Add a short privacy notice to paper and online registration forms.", w: 2 },
    { t: "Where consent is used, it is recorded, provable and revocable.", fix: "Keep proof of consent and offer an easy way to withdraw it.", w: 2 },
  ]},
  { name: "Data inventory (RoPA)", qs: [
    { t: "A written record lists the patient and staff data processed, where it lives and who can access it.", fix: "Build a Record of Processing Activities (RoPA), the base document every other duty refers to.", w: 3 },
    { t: "Retention periods are set per data type, with a disposal procedure.", fix: "Set retention per data type, following medical-record rules, and write a disposal procedure.", w: 1 },
    { t: "A Data Protection Impact Assessment (DPIA) for health data is done or scheduled.", fix: "Run a DPIA for health-data processing, especially with e-medical-record apps or cloud services.", w: 3 },
  ]},
  { name: "Security & access", qs: [
    { t: "Medical-record access is role-based and every staff member has their own account.", fix: "Remove shared accounts and restrict access by role.", w: 3 },
    { t: "Data is backed up and devices holding patient data are password-protected or encrypted.", fix: "Schedule backups and enable passwords and encryption on laptops, phones and folders.", w: 2 },
    { t: "Staff received confidentiality training in the last 12 months.", fix: "Run a short staff briefing on handling patient data.", w: 1 },
  ]},
  { name: "Vendors & third parties", qs: [
    { t: "Written data-processing agreements exist with vendors holding patient data.", fix: "Put a data-processing agreement in place with every vendor holding patient data (Art. 14–15).", w: 3 },
    { t: "The clinic knows in which country each vendor stores patient data.", fix: "Ask each vendor where data is stored; cross-border transfer has its own rules.", w: 1 },
    { t: "A written rule covers sending patient data via WhatsApp, email or personal chat.", fix: "Define allowed channels for patient data and ban personal accounts.", w: 2 },
  ]},
  { name: "Incidents & patient rights", qs: [
    { t: "A written breach procedure exists, including notifying patients within 3×24 hours.", fix: "Write a breach procedure: who reports to whom, notice content, 3×24-hour deadline (Art. 114–115).", w: 3 },
    { t: "One person is responsible for personal-data matters (not necessarily a formal DPO).", fix: "Name one person accountable for personal-data matters.", w: 2 },
    { t: "A procedure handles patient requests to access, correct or delete their data.", fix: "Create a patient-rights request procedure and form with response deadlines.", w: 1 },
  ]},
];

export const TOTAL_QUESTIONS = AREAS.reduce((n, a) => n + a.qs.length, 0);

const pct = (got, max) => Math.round((got / max) * 100);

export function level(score) {
  if (score >= 80) return "Mostly ready";
  if (score >= 50) return "Partly ready";
  return "Not ready";
}

// answers: array of arrays, answers[areaIndex][questionIndex] in {"ya","tidak","tidaktahu"}.
// Returns null until every question is answered, so a half-filled quiz never shows a misleading score.
export function computeScore(answers, areas = AREAS, maxGaps = 5) {
  const flat = [];
  areas.forEach((a, ai) => a.qs.forEach((q, qi) => flat.push({ ai, qi, q, v: answers?.[ai]?.[qi] ?? null })));
  if (flat.some((r) => !["ya", "tidak", "tidaktahu"].includes(r.v))) return null;

  const areaScores = areas.map((a, ai) => {
    const rs = flat.filter((r) => r.ai === ai);
    const got = rs.reduce((s, r) => s + (r.v === "ya" ? r.q.w : 0), 0);
    const max = rs.reduce((s, r) => s + r.q.w, 0);
    return pct(got, max);
  });
  const got = flat.reduce((s, r) => s + (r.v === "ya" ? r.q.w : 0), 0);
  const max = flat.reduce((s, r) => s + r.q.w, 0);

  // Gaps are ranked by weight (impact), stable within equal weights, capped to keep the report actionable.
  const gaps = flat
    .filter((r) => r.v !== "ya")
    .map((r) => ({ area: areas[r.ai].name, fix: r.q.fix, weight: r.q.w, unknown: r.v === "tidaktahu" }))
    .sort((x, y) => y.weight - x.weight)
    .slice(0, maxGaps);

  return { total: pct(got, max), areaScores, gaps };
}
