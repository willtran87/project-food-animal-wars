// Plays the storybook (storybook.js) before the title. Its pictures are only fetched when it is shown, so nobody waits for them twice.
import { settled, stage } from './dom.js';
import { Curtain } from './curtain.js';
import { tuneUp } from './music.js';

export const MELT = 900; // milliseconds in which the book melts into the title

const sheet = href => document.querySelector(`link[href="${href}"]`) ? null : new Promise((done, fail) => document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href, onload: done, onerror: () => fail(new Error(`${href} is missing.`)) })));

export class Opening {
  /** after: what comes after the last page, or after "Skip". wait: a curtain that hangs already. shown: called when the book lies there. */
  constructor(app, after, { wait, shown } = {}) { Object.assign(this, { app, after, wait, shown }); }
  async mount() {
    let book;
    const { settings: s } = this.app, slow = this.wait ? 0 : setTimeout(() => { this.wait = new Curtain('', { still: s.still }); if (book) this.wait.watch(book.loads); }, 150);
    try {
      const [{ Storybook }] = await Promise.all([import('./storybook.js'), sheet('storybook.css')]);
      book = new Storybook({ still: s.still, volume: s.volume, music: s.music, done: this.after });
      await (this.wait ? this.wait.watch(book.loads) : book.ready);
      clearTimeout(slow);
      if (this.gone) return book.unmount();
      this.book = book;
      stage().append(book.el); // still behind the other curtain, which hangs in the same place: nobody sees the browser stop to paint it
      await new Promise(done => setTimeout(done, 120)); // the stop comes a few frames later
      await settled(2500);
      await book.rehearse();
      if (this.gone) return;
      const turned = await this.wait?.turn();
      if (this.gone) return;
      book.invite(turned);
      this.wait?.fade(); this.wait = null;
      tuneUp(); // so the title does not have to wait for its music
      Promise.all([book.pictures, new Promise(done => setTimeout(done, 900))]).then(() => { if (!this.gone) this.shown?.(); }); // the title's pictures after the book's own, and not while the sign moves
    } catch (e) { console.error('There is no opening.', e); if (!this.gone) this.after(); } finally { clearTimeout(slow); this.wait?.remove(); }
  }
  unmount() { this.gone = true; this.wait?.remove(); this.book?.unmount(MELT); }
}
