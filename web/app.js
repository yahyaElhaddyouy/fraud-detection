const form = document.getElementById("assessment-form");
const resultPanel = document.getElementById("result-panel");
const statusText = document.getElementById("status");
const reasonsBody = document.getElementById("reasons-body");
const actionsList = document.getElementById("actions-list");
const sampleBtn = document.getElementById("sample-btn");
const clearBtn = document.getElementById("clear-btn");
const modeBtn = document.getElementById("mode-btn");
const langButtons = {
  en: document.getElementById("lang-en"),
  fr: document.getElementById("lang-fr"),
  ar: document.getElementById("lang-ar"),
};

let currentLang = "en";
let isAdvancedMode = false;

const simpleHiddenFieldNames = new Set([
  "billing_country",
  "ip_country",
  "card_country",
  "merchant_category",
  "hour_local",
  "is_weekend",
  "is_3ds_authenticated",
  "attempts_last_24h",
  "chargebacks_last_90d",
  "email_age_days",
  "is_new_device",
  "device_changes_last_7d",
  "ip_risk_score",
  "amount_7d_avg",
  "amount_7d_std",
]);

const i18n = {
  en: {
    heroEyebrow: "Moroccan Payments Risk Engine",
    heroTitle: "Morocco Card Fraud Guard",
    heroSubtitle: "Analyze Moroccan card transactions with contextual risk signals and instant decision guidance.",
    intakeTitle: "Transaction Intake",
    demo: "Demo",
    reset: "Reset",
    mode_simple: "Simple Mode",
    mode_advanced: "Advanced Mode",
    groupCardTitle: "Card Details",
    groupContextTitle: "Context",
    groupBehaviorTitle: "Behavior Signals",
    submit: "Assess Fraud Risk",
    resultTitle: "Risk Outcome",
    riskScore: "Risk Score",
    riskBand: "Risk Band",
    decision: "Decision",
    cardCheck: "Card Check",
    reasons: "Reasons",
    thCode: "Code",
    thPoints: "Points",
    thReason: "Reason",
    actions: "Recommended Actions",
    statusAssessing: "Assessing transaction...",
    statusComplete: "Assessment complete.",
    statusDemo: "Demo scenario loaded.",
    statusReset: "Default values restored.",
    statusFailed: "Assessment failed.",
    valid: "VALID",
    invalid: "INVALID",
    decision_approve: "APPROVE",
    decision_manual_review: "MANUAL REVIEW",
    decision_block: "BLOCK",
    band_low: "LOW",
    band_medium: "MEDIUM",
    band_high: "HIGH",
    bool_true: "Yes",
    bool_false: "No",
    profile_ma: "Morocco (MA)",
    profile_global: "Global",
    mcc_grocery: "Grocery",
    mcc_utilities: "Utilities",
    mcc_travel: "Travel",
    mcc_digital_goods: "Digital Goods",
    mcc_cash_withdrawal: "Cash Withdrawal",
    mcc_gambling: "Gambling",
    mcc_electronics: "Electronics",
    mcc_other: "Other",
    field_card_number: "Card Number",
    field_expiry_month: "Expiry Month",
    field_expiry_year: "Expiry Year",
    field_cvv: "CVV",
    field_profile: "Profile",
    field_amount: "Amount",
    field_currency: "Currency",
    field_billing_country: "Billing Country",
    field_ip_country: "IP Country",
    field_card_country: "Card Issuer Country",
    field_merchant_category: "Merchant Category",
    field_hour_local: "Local Hour",
    field_is_weekend: "Weekend",
    field_is_3ds_authenticated: "3DS Authentication",
    field_attempts_last_24h: "Attempts In 24h",
    field_chargebacks_last_90d: "Chargebacks In 90d",
    field_email_age_days: "Email Age (days)",
    field_is_new_device: "New Device",
    field_device_changes_last_7d: "Device Changes 7d",
    field_ip_risk_score: "IP Risk (0-100)",
    field_amount_7d_avg: "Average Amount 7d",
    field_amount_7d_std: "Amount Variation 7d",
    hint_card_number: "Use numbers only, no spaces.",
    hint_expiry_month: "Month shown on card, from 1 to 12.",
    hint_expiry_year: "Year shown on card, for example 2030.",
    hint_cvv: "3 or 4 digits from card security code.",
    hint_profile: "Use Morocco for local cards. Use Global for generic checks.",
    hint_amount: "Payment amount in the selected currency.",
    hint_currency: "Use currency code like MAD, EUR, or USD.",
    hint_billing_country: "Country of customer billing address.",
    hint_ip_country: "Country detected from customer internet IP.",
    hint_card_country: "Country of the bank that issued the card.",
    hint_merchant_category: "Type of business where customer is paying.",
    hint_hour_local: "Local hour of payment, from 0 to 23.",
    hint_is_weekend: "Was this payment made on weekend?",
    hint_is_3ds_authenticated: "Did the 3DS challenge pass successfully?",
    hint_attempts_last_24h: "Number of payment tries in last 24 hours.",
    hint_chargebacks_last_90d: "How many recent chargebacks this profile has.",
    hint_email_age_days: "How old the customer email account is.",
    hint_is_new_device: "Is customer using a device not seen before?",
    hint_device_changes_last_7d: "Number of different devices used in 7 days.",
    hint_ip_risk_score: "External IP reputation score from 0 to 100.",
    hint_amount_7d_avg: "Customer average transaction amount for past 7 days.",
    hint_amount_7d_std: "How much customer amounts usually vary in 7 days.",
  },
  fr: {
    heroEyebrow: "Moteur de risque paiements Maroc",
    heroTitle: "Morocco Card Fraud Guard",
    heroSubtitle: "Analysez les transactions de cartes marocaines avec des signaux de risque contextuels.",
    intakeTitle: "Saisie de transaction",
    demo: "Démo",
    reset: "Réinitialiser",
    mode_simple: "Mode simple",
    mode_advanced: "Mode avancé",
    groupCardTitle: "Détails de la carte",
    groupContextTitle: "Contexte",
    groupBehaviorTitle: "Signaux comportementaux",
    submit: "Évaluer le risque de fraude",
    resultTitle: "Résultat de risque",
    riskScore: "Score de risque",
    riskBand: "Niveau de risque",
    decision: "Décision",
    cardCheck: "Vérification carte",
    reasons: "Motifs",
    thCode: "Code",
    thPoints: "Points",
    thReason: "Motif",
    actions: "Actions recommandées",
    statusAssessing: "Évaluation de la transaction...",
    statusComplete: "Évaluation terminée.",
    statusDemo: "Scénario démo chargé.",
    statusReset: "Valeurs par défaut restaurées.",
    statusFailed: "Échec de l'évaluation.",
    valid: "VALIDE",
    invalid: "INVALIDE",
    decision_approve: "APPROUVER",
    decision_manual_review: "REVUE MANUELLE",
    decision_block: "BLOQUER",
    band_low: "FAIBLE",
    band_medium: "MOYEN",
    band_high: "ÉLEVÉ",
    bool_true: "Oui",
    bool_false: "Non",
    profile_ma: "Maroc (MA)",
    profile_global: "Global",
    mcc_grocery: "Épicerie",
    mcc_utilities: "Services",
    mcc_travel: "Voyage",
    mcc_digital_goods: "Biens numériques",
    mcc_cash_withdrawal: "Retrait espèces",
    mcc_gambling: "Jeux d'argent",
    mcc_electronics: "Électronique",
    mcc_other: "Autre",
    field_card_number: "Numéro de carte",
    field_expiry_month: "Mois d'expiration",
    field_expiry_year: "Année d'expiration",
    field_cvv: "CVV",
    field_profile: "Profil",
    field_amount: "Montant",
    field_currency: "Devise",
    field_billing_country: "Pays de facturation",
    field_ip_country: "Pays IP",
    field_card_country: "Pays de la banque",
    field_merchant_category: "Catégorie commerçant",
    field_hour_local: "Heure locale",
    field_is_weekend: "Week-end",
    field_is_3ds_authenticated: "Authentification 3DS",
    field_attempts_last_24h: "Tentatives en 24h",
    field_chargebacks_last_90d: "Litiges en 90j",
    field_email_age_days: "Âge email (jours)",
    field_is_new_device: "Nouvel appareil",
    field_device_changes_last_7d: "Changements appareil 7j",
    field_ip_risk_score: "Risque IP (0-100)",
    field_amount_7d_avg: "Montant moyen 7j",
    field_amount_7d_std: "Variation montant 7j",
    hint_card_number: "Utilisez uniquement des chiffres, sans espaces.",
    hint_expiry_month: "Mois indiqué sur la carte, de 1 à 12.",
    hint_expiry_year: "Année sur la carte, par exemple 2030.",
    hint_cvv: "Code de sécurité à 3 ou 4 chiffres.",
    hint_profile: "Maroc pour cas locaux, Global pour contrôle générique.",
    hint_amount: "Montant du paiement dans la devise choisie.",
    hint_currency: "Code devise comme MAD, EUR ou USD.",
    hint_billing_country: "Pays de l'adresse de facturation client.",
    hint_ip_country: "Pays détecté via l'adresse IP du client.",
    hint_card_country: "Pays de la banque émettrice de la carte.",
    hint_merchant_category: "Type d'activité du commerçant.",
    hint_hour_local: "Heure locale du paiement, de 0 à 23.",
    hint_is_weekend: "Le paiement est-il effectué le week-end ?",
    hint_is_3ds_authenticated: "Le défi 3DS est-il validé ?",
    hint_attempts_last_24h: "Nombre de tentatives de paiement en 24h.",
    hint_chargebacks_last_90d: "Nombre de litiges récents sur 90 jours.",
    hint_email_age_days: "Ancienneté du compte email du client.",
    hint_is_new_device: "Client sur un appareil jamais vu avant ?",
    hint_device_changes_last_7d: "Nombre d'appareils différents en 7 jours.",
    hint_ip_risk_score: "Score de réputation IP externe entre 0 et 100.",
    hint_amount_7d_avg: "Montant moyen client sur les 7 derniers jours.",
    hint_amount_7d_std: "Variation habituelle des montants sur 7 jours.",
  },
  ar: {
    heroEyebrow: "محرك مخاطر المدفوعات المغربية",
    heroTitle: "حماية بطاقات المغرب من الاحتيال",
    heroSubtitle: "تحليل معاملات البطاقات المغربية باستخدام إشارات مخاطر سياقية وتوصيات فورية.",
    intakeTitle: "إدخال المعاملة",
    demo: "مثال",
    reset: "إعادة ضبط",
    mode_simple: "وضع بسيط",
    mode_advanced: "وضع متقدم",
    groupCardTitle: "بيانات البطاقة",
    groupContextTitle: "السياق",
    groupBehaviorTitle: "إشارات السلوك",
    submit: "تقييم مخاطر الاحتيال",
    resultTitle: "نتيجة المخاطر",
    riskScore: "درجة المخاطر",
    riskBand: "مستوى المخاطر",
    decision: "القرار",
    cardCheck: "فحص البطاقة",
    reasons: "الأسباب",
    thCode: "الرمز",
    thPoints: "النقاط",
    thReason: "السبب",
    actions: "الإجراءات المقترحة",
    statusAssessing: "جار تقييم المعاملة...",
    statusComplete: "اكتمل التقييم.",
    statusDemo: "تم تحميل سيناريو تجريبي.",
    statusReset: "تمت استعادة القيم الافتراضية.",
    statusFailed: "فشل التقييم.",
    valid: "صالحة",
    invalid: "غير صالحة",
    decision_approve: "قبول",
    decision_manual_review: "مراجعة يدوية",
    decision_block: "حظر",
    band_low: "منخفض",
    band_medium: "متوسط",
    band_high: "مرتفع",
    bool_true: "نعم",
    bool_false: "لا",
    profile_ma: "المغرب (MA)",
    profile_global: "عالمي",
    mcc_grocery: "بقالة",
    mcc_utilities: "خدمات",
    mcc_travel: "سفر",
    mcc_digital_goods: "منتجات رقمية",
    mcc_cash_withdrawal: "سحب نقدي",
    mcc_gambling: "مقامرة",
    mcc_electronics: "إلكترونيات",
    mcc_other: "أخرى",
    field_card_number: "رقم البطاقة",
    field_expiry_month: "شهر الانتهاء",
    field_expiry_year: "سنة الانتهاء",
    field_cvv: "رمز CVV",
    field_profile: "الملف",
    field_amount: "المبلغ",
    field_currency: "العملة",
    field_billing_country: "بلد الفوترة",
    field_ip_country: "بلد IP",
    field_card_country: "بلد البنك المصدر",
    field_merchant_category: "فئة التاجر",
    field_hour_local: "الساعة المحلية",
    field_is_weekend: "نهاية الأسبوع",
    field_is_3ds_authenticated: "توثيق 3DS",
    field_attempts_last_24h: "محاولات خلال 24 ساعة",
    field_chargebacks_last_90d: "الاعتراضات خلال 90 يوما",
    field_email_age_days: "عمر البريد (أيام)",
    field_is_new_device: "جهاز جديد",
    field_device_changes_last_7d: "تغييرات الجهاز 7 أيام",
    field_ip_risk_score: "مخاطر IP (0-100)",
    field_amount_7d_avg: "متوسط المبلغ 7 أيام",
    field_amount_7d_std: "تذبذب المبلغ 7 أيام",
    hint_card_number: "استخدم الأرقام فقط بدون مسافات.",
    hint_expiry_month: "شهر البطاقة من 1 إلى 12.",
    hint_expiry_year: "سنة الانتهاء الموجودة على البطاقة مثل 2030.",
    hint_cvv: "رمز أمان من 3 أو 4 أرقام.",
    hint_profile: "اختر المغرب للحالات المحلية أو عالمي للفحص العام.",
    hint_amount: "قيمة المعاملة بالعملة المحددة.",
    hint_currency: "رمز العملة مثل MAD أو EUR أو USD.",
    hint_billing_country: "بلد عنوان الفوترة الخاص بالعميل.",
    hint_ip_country: "البلد المستنتج من عنوان IP للعميل.",
    hint_card_country: "بلد البنك المصدر للبطاقة.",
    hint_merchant_category: "نوع نشاط التاجر.",
    hint_hour_local: "الساعة المحلية للمعاملة من 0 إلى 23.",
    hint_is_weekend: "هل تمت المعاملة في عطلة نهاية الأسبوع؟",
    hint_is_3ds_authenticated: "هل تم اجتياز توثيق 3DS بنجاح؟",
    hint_attempts_last_24h: "عدد محاولات الدفع خلال آخر 24 ساعة.",
    hint_chargebacks_last_90d: "عدد الاعتراضات السابقة خلال 90 يوما.",
    hint_email_age_days: "عمر حساب البريد الإلكتروني بالأيام.",
    hint_is_new_device: "هل هذا جهاز جديد لهذا العميل؟",
    hint_device_changes_last_7d: "عدد الأجهزة المختلفة خلال آخر 7 أيام.",
    hint_ip_risk_score: "درجة سمعة IP الخارجية من 0 إلى 100.",
    hint_amount_7d_avg: "متوسط مبالغ العميل خلال آخر 7 أيام.",
    hint_amount_7d_std: "مدى تذبذب مبالغ العميل خلال آخر 7 أيام.",
  },
};

const fields = [
  {
    group: "card",
    items: [
      { name: "card_number", labelKey: "field_card_number", hintKey: "hint_card_number", type: "text", defaultValue: "4111111111111111" },
      { name: "expiry_month", labelKey: "field_expiry_month", hintKey: "hint_expiry_month", type: "number", defaultValue: 12, min: 1, max: 12 },
      { name: "expiry_year", labelKey: "field_expiry_year", hintKey: "hint_expiry_year", type: "number", defaultValue: 2030, min: 2026, max: 2100 },
      { name: "cvv", labelKey: "field_cvv", hintKey: "hint_cvv", type: "text", defaultValue: "123" },
      {
        name: "profile",
        labelKey: "field_profile",
        hintKey: "hint_profile",
        type: "select",
        defaultValue: "ma",
        options: [
          { value: "ma", labelKey: "profile_ma" },
          { value: "global", labelKey: "profile_global" },
        ],
      },
    ],
  },
  {
    group: "context",
    items: [
      { name: "amount", labelKey: "field_amount", hintKey: "hint_amount", type: "number", defaultValue: 890, step: 0.01, min: 0 },
      { name: "currency", labelKey: "field_currency", hintKey: "hint_currency", type: "text", defaultValue: "MAD" },
      { name: "billing_country", labelKey: "field_billing_country", hintKey: "hint_billing_country", type: "text", defaultValue: "MA" },
      { name: "ip_country", labelKey: "field_ip_country", hintKey: "hint_ip_country", type: "text", defaultValue: "MA" },
      { name: "card_country", labelKey: "field_card_country", hintKey: "hint_card_country", type: "text", defaultValue: "MA" },
      {
        name: "merchant_category",
        labelKey: "field_merchant_category",
        hintKey: "hint_merchant_category",
        type: "select",
        defaultValue: "grocery",
        options: [
          { value: "grocery", labelKey: "mcc_grocery" },
          { value: "utilities", labelKey: "mcc_utilities" },
          { value: "travel", labelKey: "mcc_travel" },
          { value: "digital_goods", labelKey: "mcc_digital_goods" },
          { value: "cash_withdrawal", labelKey: "mcc_cash_withdrawal" },
          { value: "gambling", labelKey: "mcc_gambling" },
          { value: "electronics", labelKey: "mcc_electronics" },
          { value: "other", labelKey: "mcc_other" },
        ],
      },
      { name: "hour_local", labelKey: "field_hour_local", hintKey: "hint_hour_local", type: "number", defaultValue: 14, min: 0, max: 23 },
      {
        name: "is_weekend",
        labelKey: "field_is_weekend",
        hintKey: "hint_is_weekend",
        type: "select",
        defaultValue: "false",
        options: [
          { value: "false", labelKey: "bool_false" },
          { value: "true", labelKey: "bool_true" },
        ],
      },
      {
        name: "is_3ds_authenticated",
        labelKey: "field_is_3ds_authenticated",
        hintKey: "hint_is_3ds_authenticated",
        type: "select",
        defaultValue: "true",
        options: [
          { value: "true", labelKey: "bool_true" },
          { value: "false", labelKey: "bool_false" },
        ],
      },
    ],
  },
  {
    group: "behavior",
    items: [
      { name: "attempts_last_24h", labelKey: "field_attempts_last_24h", hintKey: "hint_attempts_last_24h", type: "number", defaultValue: 0, min: 0 },
      { name: "chargebacks_last_90d", labelKey: "field_chargebacks_last_90d", hintKey: "hint_chargebacks_last_90d", type: "number", defaultValue: 0, min: 0 },
      { name: "email_age_days", labelKey: "field_email_age_days", hintKey: "hint_email_age_days", type: "number", defaultValue: 400, min: 0 },
      {
        name: "is_new_device",
        labelKey: "field_is_new_device",
        hintKey: "hint_is_new_device",
        type: "select",
        defaultValue: "false",
        options: [
          { value: "false", labelKey: "bool_false" },
          { value: "true", labelKey: "bool_true" },
        ],
      },
      { name: "device_changes_last_7d", labelKey: "field_device_changes_last_7d", hintKey: "hint_device_changes_last_7d", type: "number", defaultValue: 0, min: 0 },
      { name: "ip_risk_score", labelKey: "field_ip_risk_score", hintKey: "hint_ip_risk_score", type: "number", defaultValue: 10, min: 0, max: 100 },
      { name: "amount_7d_avg", labelKey: "field_amount_7d_avg", hintKey: "hint_amount_7d_avg", type: "number", defaultValue: 750, step: 0.01, min: 0 },
      { name: "amount_7d_std", labelKey: "field_amount_7d_std", hintKey: "hint_amount_7d_std", type: "number", defaultValue: 220, step: 0.01, min: 1 },
    ],
  },
];

function t(key) {
  return i18n[currentLang][key] || i18n.en[key] || key;
}

function setStatus(message, isError = false) {
  statusText.textContent = message;
  statusText.style.color = isError ? "#b91c1c" : "#5f6d78";
}

function parseValue(spec, value) {
  if (spec.type === "number") {
    return Number(value);
  }
  if (spec.type === "select" && (value === "true" || value === "false")) {
    return value === "true";
  }
  return String(value).trim();
}

function createInput(spec) {
  if (spec.type === "select") {
    const select = document.createElement("select");
    select.id = spec.name;
    select.name = spec.name;
    for (const optionSpec of spec.options) {
      const option = document.createElement("option");
      option.value = String(optionSpec.value);
      option.textContent = t(optionSpec.labelKey);
      if (String(optionSpec.value) === String(spec.defaultValue)) {
        option.selected = true;
      }
      select.appendChild(option);
    }
    return select;
  }

  const input = document.createElement("input");
  input.id = spec.name;
  input.name = spec.name;
  input.type = spec.type;
  input.value = String(spec.defaultValue);
  if (spec.step !== undefined) {
    input.step = String(spec.step);
  }
  if (spec.min !== undefined) {
    input.min = String(spec.min);
  }
  if (spec.max !== undefined) {
    input.max = String(spec.max);
  }
  input.required = true;
  return input;
}

function mountFields() {
  const groupSelectors = {
    card: document.querySelector("#group-card .grid"),
    context: document.querySelector("#group-context .grid"),
    behavior: document.querySelector("#group-behavior .grid"),
  };

  for (const group of fields) {
    const target = groupSelectors[group.group];
    for (const spec of group.items) {
      const wrap = document.createElement("div");
      wrap.className = "field";
      wrap.dataset.fieldName = spec.name;

      const label = document.createElement("label");
      label.htmlFor = spec.name;
      label.dataset.labelKey = spec.labelKey;
      label.textContent = t(spec.labelKey);
      wrap.appendChild(label);

      if (spec.hintKey) {
        const hint = document.createElement("small");
        hint.className = "hint";
        hint.dataset.hintKey = spec.hintKey;
        hint.textContent = t(spec.hintKey);
        wrap.appendChild(hint);
      }

      const input = createInput(spec);
      wrap.appendChild(input);
      target.appendChild(wrap);
    }
  }
}

function getPayload() {
  const payload = {};
  for (const group of fields) {
    for (const spec of group.items) {
      const element = document.getElementById(spec.name);
      payload[spec.name] = parseValue(spec, element.value);
    }
  }
  payload.currency = String(payload.currency).toUpperCase();
  payload.billing_country = String(payload.billing_country).toUpperCase();
  payload.ip_country = String(payload.ip_country).toUpperCase();
  payload.card_country = String(payload.card_country).toUpperCase();
  return payload;
}

function setDecisionClass(decision) {
  const decisionEl = document.getElementById("decision");
  decisionEl.classList.remove("decision-approve", "decision-manual", "decision-block");
  if (decision === "approve") {
    decisionEl.classList.add("decision-approve");
  } else if (decision === "manual_review") {
    decisionEl.classList.add("decision-manual");
  } else {
    decisionEl.classList.add("decision-block");
  }
}

function renderResult(body) {
  document.getElementById("risk-score").textContent = `${body.risk_score}/100`;
  document.getElementById("risk-progress").style.width = `${Math.max(0, Math.min(100, body.risk_score))}%`;
  document.getElementById("risk-band").textContent = t(`band_${body.risk_band}`);
  document.getElementById("decision").textContent = t(`decision_${body.decision}`);
  setDecisionClass(body.decision);
  document.getElementById("card-validity").textContent = body.card_valid ? t("valid") : t("invalid");

  reasonsBody.innerHTML = "";
  for (const reason of body.reasons) {
    const row = document.createElement("tr");
    row.innerHTML = `<td>${reason.code}</td><td>${reason.points}</td><td>${reason.message}</td>`;
    reasonsBody.appendChild(row);
  }

  actionsList.innerHTML = "";
  for (const action of body.recommended_actions) {
    const item = document.createElement("li");
    item.textContent = action;
    actionsList.appendChild(item);
  }

  resultPanel.hidden = false;
}

function resetToDefaults() {
  for (const group of fields) {
    for (const spec of group.items) {
      const element = document.getElementById(spec.name);
      element.value = String(spec.defaultValue);
    }
  }
}

function loadDemoScenario() {
  resetToDefaults();
  const risky = Math.random() > 0.5;
  document.getElementById("ip_country").value = risky ? "FR" : "MA";
  document.getElementById("is_new_device").value = risky ? "true" : "false";
  document.getElementById("ip_risk_score").value = String(risky ? 72 : 15);
  document.getElementById("amount").value = String(risky ? 6800 : 920);
  document.getElementById("merchant_category").value = risky ? "digital_goods" : "grocery";
  document.getElementById("attempts_last_24h").value = String(risky ? 6 : 1);
}

function refreshSelectOptions() {
  for (const group of fields) {
    for (const spec of group.items) {
      if (spec.type !== "select") {
        continue;
      }
      const select = document.getElementById(spec.name);
      const currentValue = select.value;
      select.innerHTML = "";
      for (const optionSpec of spec.options) {
        const option = document.createElement("option");
        option.value = String(optionSpec.value);
        option.textContent = t(optionSpec.labelKey);
        select.appendChild(option);
      }
      select.value = currentValue;
    }
  }
}

function applyModeVisibility() {
  document.querySelectorAll(".field[data-field-name]").forEach((fieldWrap) => {
    const fieldName = fieldWrap.dataset.fieldName;
    const shouldHide = !isAdvancedMode && simpleHiddenFieldNames.has(fieldName);
    fieldWrap.style.display = shouldHide ? "none" : "";
  });

  ["group-card", "group-context", "group-behavior"].forEach((groupId) => {
    const group = document.getElementById(groupId);
    const visibleFields = Array.from(group.querySelectorAll(".field")).filter((field) => field.style.display !== "none");
    group.classList.toggle("is-hidden", visibleFields.length === 0);
  });
}

function applyTranslations() {
  document.documentElement.lang = currentLang;
  document.documentElement.dir = currentLang === "ar" ? "rtl" : "ltr";

  document.getElementById("hero-eyebrow").textContent = t("heroEyebrow");
  document.getElementById("hero-title").textContent = t("heroTitle");
  document.getElementById("hero-subtitle").textContent = t("heroSubtitle");
  document.getElementById("intake-title").textContent = t("intakeTitle");
  document.getElementById("sample-btn").textContent = t("demo");
  document.getElementById("clear-btn").textContent = t("reset");
  modeBtn.textContent = isAdvancedMode ? t("mode_advanced") : t("mode_simple");
  document.getElementById("group-card-title").textContent = t("groupCardTitle");
  document.getElementById("group-context-title").textContent = t("groupContextTitle");
  document.getElementById("group-behavior-title").textContent = t("groupBehaviorTitle");
  document.getElementById("submit-btn").textContent = t("submit");
  document.getElementById("result-title").textContent = t("resultTitle");
  document.getElementById("metric-risk-score-label").textContent = t("riskScore");
  document.getElementById("metric-risk-band-label").textContent = t("riskBand");
  document.getElementById("metric-decision-label").textContent = t("decision");
  document.getElementById("metric-card-check-label").textContent = t("cardCheck");
  document.getElementById("reasons-title").textContent = t("reasons");
  document.getElementById("th-code").textContent = t("thCode");
  document.getElementById("th-points").textContent = t("thPoints");
  document.getElementById("th-reason").textContent = t("thReason");
  document.getElementById("actions-title").textContent = t("actions");

  document.querySelectorAll("label[data-label-key]").forEach((label) => {
    label.textContent = t(label.dataset.labelKey);
  });
  document.querySelectorAll(".hint[data-hint-key]").forEach((hint) => {
    hint.textContent = t(hint.dataset.hintKey);
  });

  refreshSelectOptions();
  applyModeVisibility();

  Object.entries(langButtons).forEach(([lang, button]) => {
    button.classList.toggle("active", lang === currentLang);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus(t("statusAssessing"));
  try {
    const response = await fetch("/assess-transaction", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(getPayload()),
    });
    const body = await response.json();
    if (!response.ok) {
      throw new Error(body.detail || t("statusFailed"));
    }
    renderResult(body);
    setStatus(t("statusComplete"));
  } catch (error) {
    setStatus(error.message, true);
  }
});

sampleBtn.addEventListener("click", () => {
  loadDemoScenario();
  setStatus(t("statusDemo"));
});

clearBtn.addEventListener("click", () => {
  resetToDefaults();
  setStatus(t("statusReset"));
});

modeBtn.addEventListener("click", () => {
  isAdvancedMode = !isAdvancedMode;
  applyTranslations();
});

Object.entries(langButtons).forEach(([lang, button]) => {
  button.addEventListener("click", () => {
    currentLang = lang;
    applyTranslations();
  });
});

mountFields();
applyTranslations();
