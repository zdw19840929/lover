'use strict';
// The capability stays in the URL fragment. No fetch, analytics, cookies or browser storage.
const editions = {
  en: ['A little space for us.', 'Open Lover to request to join. You can start sharing once the creator approves.', 'Open in Lover', "Requires Lover and an iCloud account. If you haven't installed Lover yet, install it and open this invitation again.", 'This invitation is invalid. Ask the creator for a new link.', 'Privacy policy'],
  ja: ['大切な人と、ひとつの空間。', 'Loverで参加を申請します。作成者が承認すると、日常を共有できます。', 'Loverで開く', 'LoverとiCloudアカウントが必要です。未インストールの場合は、インストール後にこの招待をもう一度開いてください。', '招待が無効です。作成者に新しいリンクを送ってもらってください。', 'プライバシーポリシー'],
  'zh-Hans': ['留一个位置，和你一起。', '打开 Lover 申请加入，创建者同意后就能一起分享日常。', '在 Lover 中打开', '需要安装 Lover 并登录 iCloud。尚未安装时，请安装后重新打开此邀请。', '邀请链接无效，请向创建者索取新邀请。', '隐私政策'],
  'zh-Hant': ['留一個位置，和你一起。', '開啟 Lover 申請加入，建立者同意後就能一起分享日常。', '在 Lover 中開啟', '需要安裝 Lover 並登入 iCloud。尚未安裝時，請安裝後重新開啟此邀請。', '邀請連結無效，請向建立者索取新邀請。', '隱私權政策']
};
const preferred = (navigator.languages || [navigator.language || 'en'])[0];
const language = /^ja/i.test(preferred) ? 'ja' : /^zh-(TW|HK|MO|Hant)/i.test(preferred) ? 'zh-Hant' : /^zh/i.test(preferred) ? 'zh-Hans' : 'en';
const copy = editions[language];
document.documentElement.lang = language;
['title','description','open-app','help','invalid','privacy'].forEach((id, index) => { document.getElementById(id).textContent = copy[index]; });
document.getElementById('privacy').href = `/lover/${language}/privacy/`;
try {
  const payload = location.hash.slice(1);
  if (!/^[A-Za-z0-9_-]{1,1600}$/.test(payload) || location.search) throw new Error('Invalid capability');
  const base = payload.replace(/-/g, '+').replace(/_/g, '/');
  const raw = Uint8Array.from(atob(base + '='.repeat((4 - base.length % 4) % 4)), c => c.charCodeAt(0));
  const value = JSON.parse(new TextDecoder().decode(raw));
  if (value.version !== 1 || value.container !== 'iCloud.com.lover.prototype' ||
      !/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/.test(value.id) ||
      typeof value.owner !== 'string' || !/^[A-Za-z0-9_-]{1,255}$/.test(value.owner) || value.owner === '__defaultOwner__' ||
      atob(value.ownerKey).length !== 32 || atob(value.secret).length !== 32) throw new Error('Invalid capability');
  const open = document.getElementById('open-app');
  open.href = `lover://invite/v1#${payload}`;
  open.hidden = false;
} catch {
  document.getElementById('description').hidden = true;
  document.getElementById('help').hidden = true;
  document.getElementById('invalid').hidden = false;
}
