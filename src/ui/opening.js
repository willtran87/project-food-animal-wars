// Plays the storybook (storybook.js) before the title. Its pictures are only fetched when it is shown, so nobody waits for them twice.
import { h, stage } from './dom.js';
import { tuneUp } from './music.js';

export const MELT = 900; // milliseconds in which the book melts into the title

const sheet = href => document.querySelector(`link[href="${href}"]`) ? null : new Promise((done, fail) => document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href, onload: done, onerror: () => fail(new Error(`${href} is missing.`)) })));

export class Opening {
  /** after: what comes after the last page, or after "Skip". */
  constructor(app, after) { this.app = app; this.after = after; }
  async mount() {
    const { settings: s } = this.app, slow = setTimeout(() => stage().append(this.wait = h('div.screen.waiting', h('p', { role: 'status' }, 'Loading…'))), 150);
    try {
      const [{ Storybook }] = await Promise.all([import('./storybook.js'), sheet('storybook.css')]);
      const book = new Storybook({ still: s.still, volume: s.volume, music: s.music, done: this.after });
      await book.ready;
      if (this.gone) return book.unmount();
      this.book = book;
      stage().append(book.el);
      book.invite();
      tuneUp(); // so the title does not have to wait for its music
    } catch (e) { console.error('There is no opening.', e); if (!this.gone) this.after(); } finally { clearTimeout(slow); this.wait?.remove(); }
  }
  unmount() { this.gone = true; this.wait?.remove(); this.book?.unmount(MELT); }
}
