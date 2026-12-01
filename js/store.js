/* 紀錄儲存：優先存到 NAS（api.php），連不上時先暫存在這台裝置，下次連上再補傳。
   放在沒有 PHP 的免費空間（例如 GitHub Pages 分享版）時，自動改成「只存在這台裝置」模式。 */
(function () {
  const PROFILE = (window.SITE && SITE.profile) || 'kid';
  const LS_CACHE = 'qm_cache_' + PROFILE;
  const LS_QUEUE = 'qm_queue_' + PROFILE;
  const api = (action) => `api.php?action=${action}&p=${PROFILE}`;

  const ls = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } },
  };

  // 分享版：放在靜態網站空間，沒有 api.php
  const STATIC_HOST = /(\.github\.io|\.pages\.dev|\.netlify\.app)$/i.test(location.hostname);
  class NoServer extends Error {}

  const Store = {
    online: false,
    localOnly: false,   // true = 分享版，紀錄只存在這台裝置（不是錯誤）
    reason: '',
    data: { attempts: [], templates: {} },
    listeners: [],
    onChange(fn) { this.listeners.push(fn); },
    emit() { this.listeners.forEach(f => { try { f(); } catch (e) { console.error(e); } }); },

    async request(action, body, timeout = 6000) {
      const ctl = new AbortController();
      const t = setTimeout(() => ctl.abort(), timeout);
      try {
        const res = await fetch(api(action), body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: ctl.signal } : { signal: ctl.signal, cache: 'no-store' });
        if (res.status === 404 || res.status === 405) throw new NoServer('no api');
        const j = await res.json();
        if (!j.ok) throw new Error(j.error || '伺服器錯誤');
        return j;
      } finally { clearTimeout(t); }
    },

    async init() {
      this.data = ls.get(LS_CACHE, { attempts: [], templates: {} });
      if (location.protocol === 'file:' || STATIC_HOST) { this.useLocal(); return; }
      await this.sync();
    },

    useLocal() {
      this.localOnly = true;
      this.online = false;
      this.reason = '紀錄存在這台裝置';
      if (!this.data.templates || Array.isArray(this.data.templates)) this.data.templates = {};
      window.HandRec.setPersonal(this.data.templates);
      this.emit();
    },

    async sync() {
      if (this.localOnly) { this.emit(); return; }
      try {
        const queue = ls.get(LS_QUEUE, []);
        if (queue.length) {
          await this.request('attempts', { items: queue }, 20000);
          ls.set(LS_QUEUE, []);
        }
        const j = await this.request('load');
        this.data = j.data;
        if (!this.data.templates || Array.isArray(this.data.templates)) this.data.templates = {};
        this.online = true;
        this.reason = j.writable ? '' : 'NAS 的 records 資料夾不能寫入';
        if (!j.writable) this.online = false;
        this.saveCache();
      } catch (e) {
        if (e instanceof NoServer) { this.useLocal(); return; }
        this.online = false;
        this.reason = '沒有連上 NAS，紀錄先存在這台裝置';
        // 把還沒上傳的也合併進畫面
        const queue = ls.get(LS_QUEUE, []);
        const have = new Set(this.data.attempts.map(a => a.aid));
        queue.forEach(a => { if (!have.has(a.aid)) this.data.attempts.push(a); });
      }
      window.HandRec.setPersonal(this.data.templates);
      this.emit();
    },

    saveCache() {
      // 分享版：這台裝置就是唯一的存放處，先試著連手寫圖一起存，空間不夠再拿掉圖片
      if (this.localOnly && ls.set(LS_CACHE, this.data)) return;
      // 快取不存圖片，避免塞滿空間
      const slim = { attempts: this.data.attempts.map(a => { const b = { ...a }; if (b.img && b.img.startsWith('data:')) delete b.img; if (b.img2 && b.img2.startsWith('data:')) delete b.img2; return b; }), templates: this.data.templates };
      ls.set(LS_CACHE, slim);
    },

    async addAttempt(a) {
      this.data.attempts.push(a);
      this.saveCache();
      this.emit();
      if (this.localOnly) return;
      try {
        if (!this.online) throw new Error('offline');
        await this.request('attempts', { items: [a] }, 15000);
      } catch (e) {
        const q = ls.get(LS_QUEUE, []);
        q.push(a);
        if (!ls.set(LS_QUEUE, q)) { // 空間不夠就拿掉圖片再存
          q.forEach(x => { delete x.img; delete x.img2; });
          ls.set(LS_QUEUE, q);
        }
        if (this.online) { this.online = false; this.reason = '剛剛沒存到 NAS，等一下會自動補傳'; this.emit(); }
      }
    },

    async review(aid, correct) {
      const a = this.data.attempts.find(x => x.aid === aid);
      if (a) { a.correct = correct; a.pending = false; a.reviewed = Date.now() / 1000; }
      this.saveCache(); this.emit();
      if (this.online) { try { await this.request('review', { aid, correct }); } catch (e) { } }
    },

    async remove(aids) {
      const set = new Set(aids);
      this.data.attempts = this.data.attempts.filter(a => !set.has(a.aid));
      ls.set(LS_QUEUE, ls.get(LS_QUEUE, []).filter(a => !set.has(a.aid)));
      this.saveCache(); this.emit();
      if (this.localOnly) return true;
      if (!this.online) return false;
      try { await this.request('delete', { aids }, 15000); return true; } catch (e) { return false; }
    },

    async saveTemplates(t) {
      this.data.templates = t;
      window.HandRec.setPersonal(t);
      this.saveCache();
      if (this.online) { try { await this.request('templates', { templates: t }); } catch (e) { } }
    },

    pendingCount() { return ls.get(LS_QUEUE, []).length; },

    // 每題最新狀態
    latestByQ() {
      const m = {};
      for (const a of this.data.attempts) {
        const cur = m[a.qid];
        if (!cur) m[a.qid] = { last: a, count: 1, everRight: !!a.correct };
        else { cur.count++; if (a.ts >= cur.last.ts) cur.last = a; cur.everRight = cur.everRight || !!a.correct; }
      }
      return m;
    },
  };

  // 恢復網路時自動補傳
  window.addEventListener('online', () => { if (!Store.localOnly) Store.sync(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden && !Store.online && !Store.localOnly) Store.sync(); });
  window.Store = Store;
})();
