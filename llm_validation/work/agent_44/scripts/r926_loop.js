// Deterministic check: try/catch placement around await in a for...of loop. No network, no writes.
const send = (x) => new Promise((res, rej) => setTimeout(() => (x === 'bad' ? rej(new Error('fail')) : res(x)), 5));
const items = ['a', 'bad', 'c'];
async function inner() { const done = []; for (const x of items) { try { await send(x); done.push(x); } catch (e) {} } return done; }
async function outer() { const done = []; try { for (const x of items) { await send(x); done.push(x); } } catch (e) {} return done; }
(async () => {
  console.log('inner', JSON.stringify(await inner()));
  console.log('outer', JSON.stringify(await outer()));
  const r = inner(); console.log('isPromise', r instanceof Promise);
})();
