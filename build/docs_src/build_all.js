const P = require('./docs_paid'); const Lc = require('./docs_local'); const O = require('./docs_other');
(async () => {
  const fns = [O.prikazUtv, P.polozhenie, P.prikazStoimost, P.dogovor, Lc.priem, Lc.pvr, Lc.rezhim, Lc.attest, Lc.perevod, Lc.otnosheniya, Lc.eios, Lc.dokument, O.politikaPD, O.svedeniya32];
  for (const f of fns) { const out = await f(); console.log('ok', require('path').basename(out)); }
})().catch(e => { console.error(e); process.exit(1); });
