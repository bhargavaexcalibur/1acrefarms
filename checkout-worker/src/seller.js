// Who sells, where, how to reach us, and the short terms shown before the Pay button, in the page footer and in the
// customer's order e-mail. ONE place for all of it: checkout-test/checkout.js and src/confirmation.js both read
// this file, so the page and the e-mail can never disagree.
//
// Figures must stay identical to policies.html (test/seller.test.js checks them): we ship the next working day after
// payment (Saturday and Sunday orders ship on Monday); delivery 2–4 days in Andhra Pradesh and Telangana, 4–7 days in
// the rest of India, up to 10 days in the North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and the islands (src/delivery.js has the same areas
// and days); the same remedies (damaged, wrong, faulty or not as described: replacement or refund; late: refuse or
// refund, policies.html #returns); refunds within 5–7 working days; complaints acknowledged within 48 hours and resolved
// within one month, with a complaint number.
//
// No secrets: GitHub Pages serves this file. NEVER put a licence number, a placeholder or a "pending" note here: the
// FSSAI licence line is shown only when the Worker env FSSAI_ECOM_LIC holds the real 14-digit number (src/config.js).

// Address labels: change them HERE only (the page, its footer and the e-mail all follow).
// The packing-unit label is to be settled after the 12-11 FSSAI filing; until then it says what the address is.
export const ADDRESS_LABELS = Object.freeze({
  shop: "Shop (walk in)",
  packing: "Packing unit (as printed on the pack)",
});

export const SELLER = Object.freeze({
  legalName: "Bhargava Reddy Medikonda, sole proprietor, trading as 1acrefarms",
  tradeName: "1acrefarms",
  website: "https://1acrefarms.co.in",
  gstin: "37BHKPR3386Q1Z8",
  fssaiRegNo: "20126161000590", // FSSAI registration of the packing unit, as printed on every pouch
  addresses: Object.freeze([
    Object.freeze({
      key: "shop",
      label: ADDRESS_LABELS.shop,
      text: "Shop No. 7, Ground Floor, Ponnapati's Hi Street, Opp. NSP Office, Near PWD Colony, Narasaraopet, Andhra Pradesh 522601",
    }),
    Object.freeze({
      key: "packing",
      label: ADDRESS_LABELS.packing,
      // character for character as printed on the pouch (and in Pack details on every product page)
      text: "1acrefarms, Flat No. 202, Prudhvi Exotica, D.No. 13-1-375/7/A, Srinivasa Nagar, Narasaraopet, Palnadu Dist., A.P. 522601",
    }),
  ]),
  // Customer care and grievance officer (CP (E-Commerce) Rules 2020 r.4(4)): the same person and contacts as policies.html.
  care: Object.freeze({
    name: "Bhargava Reddy Medikonda",
    designation: "Proprietor",
    phone: "+91 78999 29779",
    whatsapp: "917899929779", // wa.me number
    email: "1acrefarmsindia@gmail.com",
  }),
  policiesPath: "/policies.html",
  // Our Amazon.in store (tools/amazon.json "store"; test/seller.test.js checks it). Where buyers go when the website
  // checkout cannot take an order: WhatsApp is for help only, not for paid orders.
  amazonStoreUrl: "https://www.amazon.in/stores/page/50DF04FC-8BF5-4F2F-97C2-371C2DEB0A29",
});

// Short terms, in English. The page uses them as its STRINGS.en values (translations go in STRINGS.<lang>);
// the e-mail uses them as they are. {link} is replaced by a link to the privacy policy.
export const TERMS = Object.freeze({
  delivery: "We ship the next working day after payment (Saturday and Sunday orders ship on Monday; not on public holidays). Usual delivery time after dispatch: 2–4 days in Andhra Pradesh and Telangana, 4–7 days in the rest of India, and up to 10 days in the North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and the islands.",
  returns: "Cancel free of charge before dispatch. Damaged, wrong, faulty or not-as-described pack: a free replacement or a full refund, as you prefer; you never pay return shipping. Delivered later than the usual delivery time for your area (unless delayed by events beyond anyone's control, such as floods or strikes): you can refuse it or ask for a full refund. Refunds go to the original payment method within 5–7 working days of approval.",
  privacy: "We use these details to deliver your order, send its GST invoice and support you. Who we share them with: see our {link}.",
  grievance: "We acknowledge every complaint within 48 hours, give it a complaint number (for example 1AF-C-0001) that you can quote at any time to check its status, and resolve it within one month.",
  cancelHow: "To cancel before dispatch, or to report a problem with your order, message us on WhatsApp at +91 78999 29779 or e-mail 1acrefarmsindia@gmail.com with your order number.",
});

// A licence number is shown (and live mode allowed) only when it is exactly 14 digits and is not our registration
// number pasted by mistake. Anything else counts as "no licence".
export const FSSAI_LIC_RE = /^\d{14}$/;
export const isFssaiLicence = (v) => typeof v === "string" && FSSAI_LIC_RE.test(v) && v !== SELLER.fssaiRegNo;
