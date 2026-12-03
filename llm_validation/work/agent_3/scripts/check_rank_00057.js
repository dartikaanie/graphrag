// Deterministic checks for rank 57. Pure in-memory promises, no I/O, no network.
const markets = [1, 2, 3];
const fC = async (m) => 'C' + m;
(async () => {
  // 1. executor that never calls resolve: Promise.all never settles
  const never = markets.map(async (m) => new Promise(async function (resolve, reject) { return fC(m); }));
  const raced = await Promise.race([Promise.all(never).then(() => 'settled'), new Promise(r => setTimeout(() => r('still pending after 200ms'), 200))]);
  console.log('1 never-resolved executor:', raced);
  // 2. async map with conditional return: undefined entries
  const p2 = markets.map(async (m) => { if (m % 2 === 1) { return await fC(m); } });
  console.log('2 async map conditional return:', JSON.stringify(await Promise.all(p2)), '(JSON shows null for undefined)', (await Promise.all(p2)).map(x => typeof x));
  // 3. filtering undefined
  console.log('3 filter(Boolean):', (await Promise.all(p2)).filter(Boolean));
  // 4. then-chain without constructor returning null in else
  const p4 = markets.map((m) => Promise.resolve(m).then(v => { if (v % 2 === 1) return fC(v); return null; }));
  console.log('4 then chain:', await Promise.all(p4));
  // 5. forEach returns undefined -> Promise.all(undefined)
  const fe = markets.forEach(async (m) => fC(m));
  console.log('5 forEach returns:', fe);
  try { await Promise.all(fe); console.log('5 ok'); } catch (e) { console.log('5 Promise.all(undefined) rejects:', e.constructor.name); }
  // 6. Promise.all runs concurrently: total time ~ max, not sum
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const t0 = Date.now(); await Promise.all([sleep(100), sleep(100), sleep(100)]); const dt = Date.now() - t0;
  console.log('6 three 100ms tasks via Promise.all took < 250ms:', dt < 250);
  // 7. Promise.all rejects on first rejection
  try { await Promise.all([Promise.resolve(1), Promise.reject(new Error('x'))]); } catch (e) { console.log('7 rejects with first rejection:', e.message); }
  // 8. Promise.allSettled exists and keeps undefined
  console.log('8 allSettled typeof:', typeof Promise.allSettled);
})();
