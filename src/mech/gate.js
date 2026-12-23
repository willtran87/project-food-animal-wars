// The arena is prepared in the background, one piece at a time. While the screen changes, the graphics card is needed for that, so the next piece
// waits here. Without three.js, because main.js needs it before that is loaded.
let way = Promise.resolve(), clear = null;
/** Nothing new for the graphics card until the function this returns is called. */
export function hold() {
  clear?.();
  const open = new Promise(done => { clear = done; });
  way = open;
  const id = setTimeout(clear, 4000), mine = clear; // whatever goes wrong with the screen, the battle must get its mechs
  return () => { clearTimeout(id); mine(); };
}
/** Wait for your turn. */
export const turn = async () => { let now; do await (now = way); while (now !== way); };
